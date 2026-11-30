"""Live source ownership and real native loading with tiny SOFTWARE expectations."""
import argparse
import contextlib
import copy
from dataclasses import replace
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_pilot_owned_sources_v1 as owned
from test_stage18_pilot_sources_v1 import template,generate_bank


class OwnedTests(unittest.TestCase):
    native=None

    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory(prefix='stage18-d414-software-template-')
        cls.root=Path(cls.temp.name);cls.declaration,cls.expected=template()
        cls.records=generate_bank(cls.root,cls.expected)
        raw=cls.native.read_bytes();cls.image=owned.runtime.ImageBinding(cls.native,len(raw),hashlib.sha256(raw).hexdigest())
        cls.request_validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-source-pair-native-input-v1.schema.json').read_bytes()))
        cls.report_validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-loaded-source-pair-v1.schema.json').read_bytes()))

    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()

    def setUp(self):
        temp=tempfile.TemporaryDirectory(prefix='stage18-d414-software-case-');self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)/'bank';shutil.copytree(type(self).root,self.root)
        self.records=copy.deepcopy(type(self).records)
        for row in self.records:
            for name in ('binary','envelope','derivation'):row[name]['path']=str(self.root/Path(row[name]['path']).name)

    @staticmethod
    def deadline():return time.monotonic_ns()+30*10**9

    @contextlib.contextmanager
    def bank(self,**changes):
        now=time.monotonic_ns()
        args=dict(declaration=self.declaration,records=self.records,maximum_source_bytes=1024**2,
            maximum_metadata_bytes=4*1024**2,maximum_sealed_pair_bytes=1024**2,maximum_vector_bytes=1024**2,
            maximum_pair_loading_ns=40*10**9,descriptor_reserve=4,
            verification_deadline_ns=now+90*10**9,valid_until_ns=now+240*10**9)
        args.update(changes)
        # Only the expectation mapper uses tiny SOFTWARE rates. Actual D411,
        # Philox/Decimal80 verification, sealing and native loading remain real.
        with patch.object(owned.provenance,'_expected',return_value=copy.deepcopy(self.expected)):
            with owned.verified_bank(**args) as owner:yield owner

    def test_all144_original_pairs_load_in_native_and_release_before_the_next(self):
        with self.bank() as owner:
            self.assertEqual(owner.proof()['source_count'],288)
            self.assertFalse(owner.proof()['whole_bank_sealed'])
            for ordinal in range(0,288,2):
                with owner.pair(ordinal,deadline_ns=self.deadline()) as pair:
                    request,fds=pair.native_input(deadline_ns=pair.deadline_ns)
                    os.lseek(fds[0],7,os.SEEK_SET);os.lseek(fds[1],19,os.SEEK_SET)
                    result=pair.inspect_native(image=self.image,deadline_ns=pair.deadline_ns)
                    self.request_validator.validate(request);self.report_validator.validate(result['native_report'])
                    self.assertTrue(result['live_owner_d413_provenance_verified']);self.assertFalse(result['execution_authority'])
                    self.assertEqual([r['source_ordinal'] for r in result['native_report']['sources']],[ordinal,ordinal+1])
                    self.assertEqual([r['loaded_count'] for r in result['native_report']['sources']],
                        [self.records[ordinal]['offered_count'],self.records[ordinal+1]['offered_count']])
                    self.assertEqual([os.lseek(fd,0,os.SEEK_CUR) for fd in fds],[7,19])
                for fd in fds:
                    with self.assertRaises(OSError):os.fstat(fd)
                self.assertFalse(owner.proof()['active_pair'])
            with self.assertRaises(owned.Error):pair.native_input(deadline_ns=pair.deadline_ns)
        with self.assertRaises(owned.Error):owner.proof()

    def test_capture_mapping_nested_pair_refusal_and_foreign_thread_process_or_boot(self):
        with self.bank() as owner:
            with owner.pair_for_capture(1439,deadline_ns=self.deadline()) as pair:
                request,_=pair.native_input(deadline_ns=pair.deadline_ns)
                self.assertEqual(request['sources'][0]['source_ordinal'],self.declaration['captures'][1439]['native_phase_windows'][0]['source_ordinal'])
                with self.assertRaises(owned.Error):
                    with owner.pair(0,deadline_ns=self.deadline()):pass
                self.assertTrue(owner.proof()['active_pair'])
                errors=[]
                def foreign():
                    try:owner.proof()
                    except owned.Error:errors.append(True)
                thread=threading.Thread(target=foreign);thread.start();thread.join();self.assertEqual(errors,[True])
                with patch.object(owned.os,'getpid',return_value=owner._pid+1),self.assertRaises(owned.Error):owner.proof()
                with patch.object(owned,'_boot',return_value='different-boot'),self.assertRaises(owned.Error):pair.native_input(deadline_ns=pair.deadline_ns)

    def test_all_pair_byte_budgets_and_lifetime_refuse_before_generation_verification(self):
        for limits in (dict(maximum_sealed_pair_bytes=1),dict(maximum_vector_bytes=1),dict(maximum_pair_loading_ns=0),
                       dict(descriptor_reserve=True),dict(valid_until_ns=1)):
            with patch.object(owned.provenance,'verify_source_bank',side_effect=AssertionError('no generation replay expected')),\
                 self.subTest(limits=limits),self.assertRaises(owned.Error):
                with self.bank(**limits):pass

    def test_original_change_between_verification_and_owner_creation_is_not_adopted(self):
        verify=owned.provenance.verify_source_bank
        def changed(**kwargs):
            report=verify(**kwargs);path=Path(self.records[0]['envelope']['path']);path.write_bytes(path.read_bytes()+b' ');return report
        with patch.object(owned.provenance,'verify_source_bank',side_effect=changed),self.assertRaises(owned.Error):
            with self.bank():pass

    def test_changed_original_and_expired_owner_still_release_the_pair(self):
        with self.bank() as owner:
            with owner.pair(0,deadline_ns=self.deadline()) as pair:
                _,fds=pair.native_input(deadline_ns=pair.deadline_ns)
                p=Path(self.records[-1]['derivation']['path']);p.write_bytes(p.read_bytes()+b' ')
                with self.assertRaises(owned.Error):pair.native_input(deadline_ns=pair.deadline_ns)
                owner._until=1
            for fd in fds:
                with self.assertRaises(OSError):os.fstat(fd)

    def test_partial_pin_and_caller_exception_cleanup_do_not_leak_descriptors(self):
        with self.bank() as owner:
            pin=owned.sealed._pin;held=[]
            def partial(*args,**kwargs):
                if held:raise OSError('second pin failed')
                fd=pin(*args,**kwargs);held.append(fd);return fd
            with patch.object(owned.sealed,'_pin',side_effect=partial),self.assertRaises(owned.Error):
                with owner.pair(0,deadline_ns=self.deadline()):pass
            with self.assertRaises(OSError):os.fstat(held[0])
            with self.assertRaisesRegex(RuntimeError,'caller failure'):
                with owner.pair(0,deadline_ns=self.deadline()) as pair:
                    _,fds=pair.native_input(deadline_ns=pair.deadline_ns);raise RuntimeError('caller failure')
            for fd in fds:
                with self.assertRaises(OSError):os.fstat(fd)

    def test_identity_capture_failure_after_either_pin_closes_every_new_descriptor(self):
        with self.bank() as owner:
            pin=owned.sealed._pin;identity=owned.sealed._fd_identity
            for failed_pin in (1,2):
                transferred=[]
                def observed_pin(*args,**kwargs):
                    fd=pin(*args,**kwargs);transferred.append(fd);return fd
                failed=False
                def observed_identity(fd):
                    nonlocal failed
                    if not failed and len(transferred)==failed_pin and fd==transferred[-1]:
                        failed=True;raise OSError('injected identity capture failure')
                    return identity(fd)
                with patch.object(owned.sealed,'_pin',side_effect=observed_pin),\
                     patch.object(owned.sealed,'_fd_identity',side_effect=observed_identity),\
                     self.subTest(failed_pin=failed_pin),self.assertRaises(owned.Error):
                    with owner.pair(0,deadline_ns=self.deadline()):pass
                self.assertEqual(len(transferred),failed_pin)
                for fd in transferred:
                    with self.assertRaises(OSError):os.fstat(fd)
                self.assertFalse(owner.proof()['active_pair'])

    def test_replaced_descriptor_is_not_closed_and_poisoned_owner_cannot_continue(self):
        with self.bank() as owner:
            replacement=os.open('/dev/null',os.O_RDONLY|os.O_CLOEXEC);replaced=None
            try:
                with self.assertRaises(owned.Error):
                    with owner.pair(0,deadline_ns=self.deadline()) as pair:
                        _,fds=pair.native_input(deadline_ns=pair.deadline_ns);replaced=fds[0]
                        os.dup2(replacement,replaced,inheritable=False)
                        with self.assertRaises(owned.Error):pair.native_input(deadline_ns=pair.deadline_ns)
                self.assertEqual(os.fstat(replaced).st_ino,os.fstat(replacement).st_ino)
                with self.assertRaises(owned.Error):owner.proof()
            finally:
                if replaced is not None:os.close(replaced)
                os.close(replacement)

    def test_surviving_dup_alias_poisoning_and_outer_scope_close(self):
        with self.bank() as owner:
            alias=None
            try:
                with self.assertRaisesRegex(owned.Error,'surviving descriptor alias'):
                    with owner.pair(0,deadline_ns=self.deadline()) as pair:
                        _,fds=pair.native_input(deadline_ns=pair.deadline_ns);alias=os.dup(fds[0])
                with self.assertRaises(owned.Error):
                    with owner.pair(2,deadline_ns=self.deadline()):pass
            finally:
                if alias is not None:os.close(alias)
        with self.bank() as owner:
            lease=owner.pair(0,deadline_ns=self.deadline());pair=lease.__enter__()
            _,fds=pair.native_input(deadline_ns=pair.deadline_ns)
        for fd in fds:
            with self.assertRaises(OSError):os.fstat(fd)
        lease.__exit__(None,None,None)

    def test_descriptor_limit_and_pair_deadline_fail_without_pinning(self):
        with self.bank() as owner:
            with patch.object(owned.resource,'getrlimit',return_value=(1,1)),\
                 patch.object(owned.sealed,'_pin',side_effect=AssertionError('pin forbidden')),self.assertRaises(owned.Error):
                with owner.pair(0,deadline_ns=self.deadline()):pass
            for ordinal,deadline_ns in ((1,self.deadline()),(288,self.deadline()),(0,1),(0,owner._until+1)):
                with self.subTest(ordinal=ordinal),self.assertRaises(owned.Error):
                    with owner.pair(ordinal,deadline_ns=deadline_ns):pass

    def test_native_wrong_image_and_forged_report_or_offset_mutation_refuse(self):
        with self.bank() as owner:
            with owner.pair(0,deadline_ns=self.deadline()) as pair:
                good=pair.inspect_native(image=self.image,deadline_ns=pair.deadline_ns)['native_report']
                with self.assertRaises(owned.Error):pair.inspect_native(image=replace(self.image,sha256='0'*64),deadline_ns=pair.deadline_ns)
                for key,value in (('native_request_sha256','0'*64),('execution_authority',True),('owned_deadline_vectors_created',False)):
                    report=copy.deepcopy(good);report[key]=value
                    with patch.object(owned,'_run',return_value=report),self.subTest(key=key),self.assertRaises(owned.Error):
                        pair.inspect_native(image=self.image,deadline_ns=pair.deadline_ns)
                def changed(image,raw,deadline,fds):os.lseek(fds[0],23,os.SEEK_SET);return good
                with patch.object(owned,'_run',side_effect=changed),self.assertRaisesRegex(owned.Error,'changed borrowed offsets'):
                    pair.inspect_native(image=self.image,deadline_ns=pair.deadline_ns)

    def test_native_cli_refuses_method_pairing_aliases_hash_and_nested_metadata(self):
        with self.bank() as owner:
            with owner.pair(0,deadline_ns=self.deadline()) as pair:
                request,fds=pair.native_input(deadline_ns=pair.deadline_ns)
                for change in ('method','ordinal','phase_alias','hash','extra','float'):
                    bad=copy.deepcopy(request)
                    if change=='method':bad['approved_selector_sha256']='0'*64
                    elif change=='ordinal':bad['sources'][0]['source_ordinal']=2
                    elif change=='phase_alias':bad['sources'][1]['descriptor']=bad['sources'][0]['descriptor']
                    elif change=='hash':bad['sources'][0]['canonical_sha256']='0'*64
                    elif change=='extra':bad['execution_authority']=True
                    elif change=='float':bad['sources'][0]['offered_count']=0.0
                    raw=json.dumps(bad).encode() if change=='float' else owned.archive.canonical(bad)
                    with self.subTest(change=change),self.assertRaises(owned.Error):owned._run(self.image,raw,pair.deadline_ns,fds)
                with self.assertRaises(owned.Error):owned._run(self.image,b'['*10000+b']'*10000,pair.deadline_ns,fds)

    def test_a_serialized_report_cannot_create_a_source_owner(self):
        with self.assertRaises(owned.Error):owned._Owner(object(),None,None,None,None)
        with self.bank() as owner:
            report=json.loads(owner.report());report['source_owner_created']=True
        with self.assertRaises((owned.Error,ValueError)):
            with self.bank(declaration=report):pass

    def test_console_overflow_and_timeout_reap_child_before_pair_release(self):
        popen=owned.subprocess.Popen
        with self.bank() as owner:
            with owner.pair(0,deadline_ns=self.deadline()) as pair:
                for script in ('import os;os.write(1,b"x"*4097)','import os;os.write(2,b"x"*4097)','import time;time.sleep(10)'):
                    children=[]
                    def start(*args,**kwargs):
                        child=popen([sys.executable,'-B','-c',script],stdin=owned.subprocess.DEVNULL,
                            stdout=owned.subprocess.PIPE,stderr=owned.subprocess.PIPE,pass_fds=kwargs['pass_fds'])
                        children.append(child);return child
                    with patch.object(owned.subprocess,'Popen',side_effect=start),patch.object(owned,'METADATA_LIMIT',4096),\
                         patch.object(owned,'STDERR_LIMIT',4096),self.subTest(script=script),self.assertRaises(owned.Error):
                        pair.inspect_native(image=self.image,deadline_ns=time.monotonic_ns()+3*10**9)
                    self.assertEqual(len(children),1);self.assertIsNotNone(children[0].poll())
                    self.assertTrue(children[0].stdout.closed);self.assertTrue(children[0].stderr.closed)
                    self.assertTrue(owner.proof()['active_pair'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',required=True,type=Path)
    args,rest=parser.parse_known_args();OwnedTests.native=args.native.resolve()
    unittest.main(argv=[sys.argv[0],*rest])
