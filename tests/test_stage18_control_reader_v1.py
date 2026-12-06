"""Bounded disk-backed control parsing; real temporary files, no measurements."""
from contextlib import ExitStack
from dataclasses import replace
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import stage18_control_reader_v1 as reader
import stage17_discovery_validation_v3 as legacy


def sha(b):return hashlib.sha256(b).hexdigest()
def plain(value):
    if isinstance(value,dict):return {k:plain(v) for k,v in value.items()}
    if isinstance(value,(list,reader.PageValues,reader.DrainRows,legacy.PackedPages,legacy.Spool)):
        return [plain(v) for v in value]
    return value


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.limits=reader.Limits(input_bytes=4*1024**2,scratch_bytes=4*1024**2,
            page_arrays=108,drain_row_bytes=65536,deadline_ns=time.monotonic_ns()+30*10**9)

    def opened(self,data,**changes):
        return reader.open_control(io.BytesIO(data),expected_size=len(data),expected_sha256=sha(data),
            limits=replace(self.limits,**changes),scratch_parent=Path(self.temp.name))

    def test_full_tree_matches_standard_json_and_legacy_and_preserves_errors(self):
        value={'schema':'engineering-fixture','page_addresses':[0,4096,(1<<64)-1],
            'page_status':[-(1<<63),-1,0,(1<<63)-1],
            'nested':[{'page_status':[3,2,-13,3],'other':'unicode \u00e9 \U0001f600'}],
            'drain_rows':[{'clock':4,'full':True},{'clock':7,'n':None}]}
        data=json.dumps(value,separators=(',',':')).encode()
        with self.opened(data) as parsed,ExitStack() as stack:
            old=legacy.JsonReader(io.StringIO(data.decode()),stack).document()
            self.assertEqual(plain(parsed.document),value);self.assertEqual(plain(parsed.document),plain(old))
            self.assertEqual(list(parsed.document['nested'][0]['page_status']),[3,2,-13,3])
            self.assertEqual(parsed.usage['scratch_bytes'],(3+4+4)*8+sum(len(json.dumps(r,separators=(',',':')).encode())+1 for r in value['drain_rows']))
            self.assertTrue(parsed.usage['original_hash_verified']);self.assertFalse(parsed.usage['execution_authority'])
        self.assertEqual(list(Path(self.temp.name).iterdir()),[])

    def test_repeated_and_interleaved_vector_iterators_cross_block_boundaries(self):
        value={'page_addresses':list(range(20000)),'page_status':[-2]*20000}
        data=json.dumps(value,separators=(',',':')).encode()
        with self.opened(data) as result:
            a=result.document['page_addresses'];b=result.document['page_status']
            self.assertEqual(len(a),20000);self.assertEqual(list(a),value['page_addresses'])
            self.assertEqual(list(zip(a,b)),list(zip(value['page_addresses'],value['page_status'])))
            i,j=iter(a),iter(a);self.assertEqual(next(i),0);self.assertEqual(next(i),1);self.assertEqual(next(j),0)
            self.assertEqual(list(a),value['page_addresses'])

    def test_empty_vectors_nulls_and_metadata_arrays_are_not_conflated(self):
        value={'page_addresses':[],'page_status':None,'drain_rows':[],'ordinary':[1,2]}
        with self.opened(json.dumps(value).encode()) as result:
            self.assertIsInstance(result.document['page_addresses'],reader.PageValues)
            self.assertIsInstance(result.document['drain_rows'],reader.DrainRows)
            self.assertEqual(result.usage['scratch_bytes'],0);self.assertEqual(plain(result.document),value)

    def test_exact_scratch_and_array_quotas_fail_before_exceeding_them(self):
        data=b'{"page_addresses":[1,2],"page_status":[-1]}'
        with self.opened(data,scratch_bytes=24,page_arrays=2) as result:self.assertEqual(result.usage['scratch_bytes'],24)
        for changes in ({'scratch_bytes':23},{'page_arrays':1}):
            with self.subTest(changes=changes),self.assertRaises(reader.Error):
                with self.opened(data,**changes):self.fail('failed input yielded a document')
        self.assertEqual(list(Path(self.temp.name).iterdir()),[])

    def test_drain_records_share_scratch_quota_and_obey_row_extent(self):
        data=b'{"page_status":[1],"drain_rows":[{"a":4}]}'
        with self.opened(data,scratch_bytes=16,drain_row_bytes=8) as result:self.assertEqual(plain(result.document)['drain_rows'],[{'a':4}])
        for changes in ({'scratch_bytes':15},{'drain_row_bytes':7}):
            with self.assertRaises(reader.Error):
                with self.opened(data,**changes):pass

    def test_invalid_json_duplicate_keys_integer_ranges_and_trailing_data_fail(self):
        invalid=[b'{"a":1,"a":2}',b'{"page_status":[1,]}',b'{"page_addresses":[-1]}',
            b'{"page_addresses":[18446744073709551616]}',b'{"page_status":[9223372036854775808]}',
            b'{"page_status":[-9223372036854775809]}',b'{"page_status":[true]}',b'{"page_status":[1.0]}',
            b'{"page_status":[01]}',b'{"page_addresses":[1',b'{"a":NaN}',b'{"a":1.2}',b'{} {}',b'{"a":"\xff"}']
        for data in invalid:
            with self.subTest(data=data),self.assertRaises((reader.Error,UnicodeError,ValueError)):
                with self.opened(data):self.fail('invalid evidence yielded')
        self.assertEqual(list(Path(self.temp.name).iterdir()),[])

    def test_input_size_hash_deadline_and_limit_types_fail_closed(self):
        data=b'{"page_status":[7]}'
        for changes in ({'expected_size':len(data)-1},{'expected_size':len(data)+1},{'expected_sha256':'0'*64}):
            args=dict(expected_size=len(data),expected_sha256=sha(data));args.update(changes)
            with self.assertRaises(reader.Error):
                with reader.open_control(io.BytesIO(data),limits=self.limits,scratch_parent=Path(self.temp.name),**args):pass
        for field in ('input_bytes','scratch_bytes','page_arrays','drain_row_bytes','deadline_ns','resident_nodes'):
            for bad in (True,-1,1.5):
                with self.subTest(field=field,bad=bad),self.assertRaises(reader.Error):replace(self.limits,**{field:bad})
        for changes in ({'input_bytes':len(data)-1},{'deadline_ns':1}):
            with self.assertRaises(reader.Error):
                with self.opened(data,**changes):pass

    def test_explicit_resident_quota_covers_complete_environment_arrays_without_clipping(self):
        value={'environment_samples':[{'raw_bytes':list(range(32))}]}
        data=json.dumps(value,separators=(',',':')).encode()
        with self.assertRaisesRegex(reader.Error,'resident metadata node'):
            with self.opened(data,resident_nodes=16):self.fail('partial control yielded')
        self.assertEqual(list(Path(self.temp.name).iterdir()),[])
        with self.opened(data,resident_nodes=64) as parsed:
            self.assertEqual(parsed.document,value)
            self.assertTrue(parsed.usage['original_hash_verified'])
        self.assertEqual(self.limits.resident_nodes,10_000_000)
        with self.assertRaises(reader.Error):replace(self.limits,resident_nodes=0)

    def test_spooled_page_values_keep_the_separate_scratch_quota(self):
        value={'page_addresses':list(range(2000)),'page_status':[-2]*2000}
        data=json.dumps(value,separators=(',',':')).encode()
        with self.opened(data,resident_nodes=8,scratch_bytes=32000) as parsed:
            self.assertEqual(plain(parsed.document),value)
            self.assertEqual(parsed.usage['scratch_bytes'],32000)
        with self.assertRaisesRegex(reader.Error,'scratch payload quota'):
            with self.opened(data,resident_nodes=64,scratch_bytes=31999):self.fail('scratch quota bypassed')

    def test_vectors_expire_with_context_and_scratch_corruption_is_detected(self):
        data=b'{"page_addresses":[1,2,3]}'
        with self.opened(data) as result:
            vector=result.document['page_addresses'];self.assertEqual(list(vector),[1,2,3])
            # Fault injection against the real unlinked scratch file.
            os.pwrite(vector._store.file.fileno(),b'\x09',vector._offset)
            with self.assertRaises(reader.Error):list(vector)
            # Simulate corruption invisible to the stamp guard: the complete
            # iterator must independently reject the changed content hash.
            vector._store.sealed=reader.stamp(vector._store.file)
            with self.assertRaisesRegex(reader.Error,'content hash'):list(vector)
        with self.assertRaises(reader.Error):list(vector)
        self.assertEqual(list(Path(self.temp.name).iterdir()),[])

    def test_truncated_reads_chunk_boundaries_and_caller_stream_ownership(self):
        class Short(io.BytesIO):
            def read(self,n=-1):return super().read(min(n,7))
        value={'page_addresses':[(1<<64)-1]*10,'page_status':[-(1<<63)]*10,'text':'x'*1000}
        data=json.dumps(value).encode();source=Short(data)
        with reader.open_control(source,expected_size=len(data),expected_sha256=sha(data),limits=self.limits,scratch_parent=Path(self.temp.name)) as result:
            self.assertEqual(plain(result.document),value)
        self.assertFalse(source.closed)


if __name__=='__main__':unittest.main()
