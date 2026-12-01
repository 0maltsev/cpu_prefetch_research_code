"""Independent materialized-generator bytes and bounded source candidate failures."""
import dataclasses
import decimal
import hashlib
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_schedule_stream_v1 as stream
import test_schedule_generator as fixtures


class StreamingTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(prefix='stage18-source-software-');self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.output=tempfile.NamedTemporaryFile('w+b',dir=self.root,delete=False);self.addCleanup(self.output.close)
        self.spec=fixtures.make_spec(schedule_id='SOFTWARE-STREAM',schedule_kind='PILOT',namespace_id='SOFTWARE-STREAM/PILOT')
        self.deadline=time.monotonic_ns()+30*10**9

    def generate(self,**changes):
        args=dict(spec=self.spec,candidate=self.output,maximum_count=20000,deadline_ns=self.deadline);args.update(changes)
        return stream.generate(**args)

    def same(self,spec):
        expected=stream.generator.generate_schedule(spec);actual=self.generate(spec=spec)
        self.output.seek(0);self.assertEqual(self.output.read(),expected.artifact_bytes)
        self.assertEqual(actual.offered_count,len(expected.deadlines));self.assertEqual(actual.artifact_size_bytes,len(expected.artifact_bytes))
        for field in ('artifact_sha256','decoded_deadlines_sha256','envelope_bytes','derivation_record_bytes','schedule_sha256','derivation_record_sha256'):
            self.assertEqual(getattr(actual,field),getattr(expected,field))
        self.assertEqual(actual.candidate_epoch,stream.stamp(os.fstat(self.output.fileno())))
        return actual

    def fresh(self):
        file=tempfile.NamedTemporaryFile('w+b',dir=self.root,delete=False);self.addCleanup(file.close);self.output=file

    def test_exact_oracle_bytes_metadata_and_hashes_for_rate_origin_and_role(self):
        for changes in ({},{'origin_ticks':10001},{'schedule_kind':'WARMUP'},{'numerator_events':3,'denominator_ticks':200}):
            with self.subTest(changes=changes):self.fresh();self.same(dataclasses.replace(self.spec,**changes))

    def test_empty_source_is_valid_with_exact_terminal_draw_and_zero_budget(self):
        spec=dataclasses.replace(self.spec,horizon_ticks=1,denominator_ticks=10**6)
        expected=stream.generator.generate_schedule(spec);self.assertEqual(expected.deadlines,())
        result=self.generate(spec=spec,maximum_count=0);self.assertEqual(result.offered_count,0)
        self.assertEqual(result.envelope_bytes,expected.envelope_bytes);self.assertEqual(self.output.read(),b'')

    def test_complete_terminal_draw_is_checked_without_an_extra_redraw(self):
        expected=stream.generator.generate_schedule(self.spec);draw=stream.generator._philox_draw;seen=[]
        def observed(key,ordinal):seen.append(ordinal);return draw(key,ordinal)
        with patch.object(stream.generator,'_philox_draw',side_effect=observed):self.generate(maximum_count=len(expected.deadlines))
        self.assertEqual(seen,list(range(len(expected.deadlines)+1)))

    def test_count_ceiling_stops_without_a_clipped_success(self):
        draw=stream.generator._philox_draw;seen=[]
        def observed(key,ordinal):seen.append(ordinal);return draw(key,ordinal)
        with patch.object(stream.generator,'_philox_draw',side_effect=observed),self.assertRaisesRegex(stream.Error,'no clipping'):
            self.generate(maximum_count=2)
        self.assertEqual(seen,[0,1,2]);self.assertTrue(Path(self.output.name).exists())

    def test_multiple_buffer_boundaries_match_oracle_without_large_io(self):
        spec=dataclasses.replace(self.spec,horizon_ticks=1000000,denominator_ticks=100)
        write=self.output.write;read=self.output.read;writes=[];reads=[]
        def write_block(data):writes.append(len(data));return write(data)
        def read_block(size=-1):reads.append(size);return read(size)
        with patch.object(self.output,'write',side_effect=write_block),patch.object(self.output,'read',side_effect=read_block):result=self.generate(spec=spec)
        self.assertGreater(result.offered_count,8192);self.assertGreater(len(writes),1)
        self.assertTrue(all(0<size<=65536 for size in writes));self.assertTrue(all(0<size<=65536 for size in reads))
        expected=stream.generator.generate_schedule(spec);self.output.seek(0);self.assertEqual(self.output.read(),expected.artifact_bytes)
        self.assertEqual(result.envelope_bytes,expected.envelope_bytes)

    def test_short_write_and_short_readback_never_return_metadata(self):
        write=self.output.write
        with patch.object(self.output,'write',side_effect=lambda data:write(data[:-1])),self.assertRaisesRegex(stream.Error,'short source candidate write'):
            self.generate()
        self.fresh()
        with patch.object(self.output,'read',return_value=b'x'),self.assertRaisesRegex(stream.Error,'partial source readback'):
            self.generate()

    def test_actual_candidate_mutation_before_readback_is_rejected(self):
        flush=self.output.flush
        def changed():
            flush();os.pwrite(self.output.fileno(),b'X',0)
        with patch.object(self.output,'flush',side_effect=changed),self.assertRaisesRegex(stream.Error,'hash differs'):
            self.generate()

    def test_same_byte_epoch_change_during_metadata_encoding_is_rejected(self):
        metadata=stream.generator._schedule_metadata
        def changed(*args):
            result=metadata(*args);byte=os.pread(self.output.fileno(),1,0);os.pwrite(self.output.fileno(),byte,0);return result
        with patch.object(stream.generator,'_schedule_metadata',side_effect=changed),self.assertRaisesRegex(stream.Error,'during metadata'):
            self.generate()

    def test_linked_nonempty_or_positioned_candidate_is_rejected(self):
        for kind in ('link','nonempty','position'):
            self.fresh()
            if kind=='link':os.link(self.output.name,self.root/'alias')
            elif kind=='nonempty':self.output.write(b'x');self.output.flush();self.output.seek(0)
            else:self.output.seek(1)
            with self.subTest(kind=kind),self.assertRaisesRegex(stream.Error,'fresh private'):self.generate()

    def test_expired_or_regressing_clock_never_finishes(self):
        with self.assertRaisesRegex(stream.Error,'deadline'):self.generate(deadline_ns=time.monotonic_ns())
        now=time.monotonic_ns()
        with patch.object(stream.time,'monotonic_ns',side_effect=[now,now-1]),self.assertRaisesRegex(stream.Error,'clock'):
            self.generate()

    def test_invalid_budget_rng_and_decimal_nonprogress_fail_closed(self):
        for value in (True,-1,stream.generator.UINT64_MAX):
            with self.subTest(value=value),self.assertRaises(stream.Error):self.generate(maximum_count=value)
        with patch.object(stream.generator,'_philox_draw',return_value=-1),self.assertRaisesRegex(stream.Error,'RNG'):self.generate()
        with patch.object(stream.generator,'_advance_cumulative',return_value=decimal.Decimal(0)),self.assertRaisesRegex(stream.Error,'no progress'):self.generate()


if __name__=='__main__':unittest.main()
