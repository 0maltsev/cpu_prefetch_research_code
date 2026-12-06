"""Real native demo layout/session SOFTWARE boundary; no hardware or sources."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[1];sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
import stage18_demo_input_v1 as demo
import stage18_pilot_layout_v1 as layout
import stage18_pilot_exact_v1 as exact
import test_stage18_demo_input_v1 as declared
import test_stage18_pilot_layout_v1 as requested


def deadline():return time.monotonic_ns()+90*10**9


def exact_fixture(declaration,request):
    # Metadata placeholders only; native layout parser does not verify source bytes.
    bindings=[dict(source_ordinal=i,artifact_id=r['artifact_id'],namespace_id=r['namespace_id'],canonical_sha256='a'*64,
        offered_count=8,size_bytes=64,origin_ticks=r['origin_ticks'],horizon_ticks=r['horizon_ticks'])
        for i,r in enumerate(declaration['schedules'])]
    return dict(schema_version='cpu-prefetch-stage18-exact-demo-family-input/1',capacity_policy='TIGHT_EXACT_COUNTS_V1',
        ceiling_request=request,source_bank_report_sha256='b'*64,source_bindings=bindings)


class DemoLayoutTests(unittest.TestCase):
    native=None;exact_native=None;session_native=None

    @classmethod
    def setUpClass(cls):
        cls.declaration=demo.build(**declared.fixture(),deadline_ns=deadline());cls.requests=requested.fixture(cls.declaration)
        cls.request=layout.prepare(cls.declaration,**cls.requests,deadline_ns=deadline())
        raw=cls.native.read_bytes();cls.image=layout.runtime.ImageBinding(cls.native,len(raw),hashlib.sha256(raw).hexdigest())
        cls.proof=layout.describe(cls.declaration,**cls.requests,image=cls.image,deadline_ns=deadline())
        cls.exact_request=exact_fixture(cls.declaration,cls.request)

    def native_call(self,request,native=None,env=None):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'SOFTWARE.json';path.write_bytes(layout.archive.canonical(request))
            if env is not None:
                env=dict(env,CPU_PREFETCH_STAGE18_DEMO_SOFTWARE_REQUEST=str(path))
                return subprocess.run([str(native)],capture_output=True,timeout=60,env=env)
            return subprocess.run([str(native or self.native),str(path)],capture_output=True,timeout=60)

    def test_complete_real_native_layouts_keep_demo_shape_and_no_readiness(self):
        r=self.proof['report'];self.assertEqual((len(r['contexts']),len(r['captures'])),(12,360))
        self.assertEqual(self.proof['schema_version'],layout.DEMO_PROOF);self.assertEqual(r['schema_version'],layout.DEMO_REPORT)
        self.assertEqual(r['native_request_sha256'],layout.sha(self.request))
        for key in ('execution_authority','phase18_authority','hardware_state_verified','whole_process_memory_qualified'):
            self.assertIs(r[key],False)
        for before,after in zip(self.request['captures'],r['captures'],strict=True):
            self.assertEqual(after['cell_ordinal'],before['cell_ordinal'])
            self.assertEqual(before['measurement_ns'],10**9)
            for phase,run in enumerate((before['warmup_run_id'],before['run_id'])):
                _,pw,cw,_=exact.wire.row_layout(run)
                cap=before['resources']['phase_capacity'][phase]
                self.assertEqual(after['expected_layout']['workers']['phases'][phase]['raw'],dict(producer_bytes=cap['producer_primary_rows']*pw,consumer_bytes=cap['consumer_primary_rows']*cw))

    def test_strict_schema_has_approved_two_block_shape(self):
        validator=Draft202012Validator(json.loads((ROOT/'config/schemas/stage18-demo-native-layout-request-v1.schema.json').read_bytes()))
        validator.validate(self.request)
        d=copy.deepcopy(self.request);d['captures'][0]['measurement_ns']=200*10**9
        self.assertFalse(validator.is_valid(d))
        d=copy.deepcopy(self.request);d['demo_first_hardware_state']='H2';self.assertFalse(validator.is_valid(d))

    def test_native_refuses_profile_hash_window_order_and_extent_drift(self):
        for kind in ('schema','selector','contract','window','warmup','first-state','missing-state','captures','contexts','block','source','seed'):
            d=copy.deepcopy(self.request)
            if kind=='schema':d['schema_version']=layout.REQUEST
            elif kind=='selector':d['approved_selector_sha256']='a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382a5e2cd'
            elif kind=='contract':d['approved_method_contract_sha256']='bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6'
            elif kind=='window':d['captures'][0]['measurement_ns']=200*10**9
            elif kind=='warmup':d['captures'][0]['warmup_ns']=10**9
            elif kind=='first-state':d['demo_first_hardware_state']='H1' if d['demo_first_hardware_state']=='H0' else 'H0'
            elif kind=='missing-state':del d['demo_first_hardware_state']
            elif kind=='captures':d['captures'].pop()
            elif kind=='contexts':d['contexts'].pop()
            elif kind=='block':d['captures'][180]['block_ordinal']=0
            elif kind=='source':d['captures'][0]['phases'][0]['source_ordinal']=72
            else:d['contexts'][6]['seed_hex']=d['contexts'][0]['seed_hex']
            with self.subTest(kind=kind):self.assertNotEqual(self.native_call(d).returncode,0)

    def test_reversed_first_plot_also_reaches_native_layout(self):
        args=declared.fixture();first=self.request['demo_first_hardware_state']
        for i in range(1,32):
            args['declaration_id']='SOFTWARE-DEMO-FIRST-'+str(i)
            d=demo.build(**args,deadline_ns=deadline())
            if d['whole_plots'][0]['requested_hardware_state']!=first:break
        else:self.fail('software fixtures failed to exercise both first-state values')
        p=layout.describe(d,**requested.fixture(d),image=self.image,deadline_ns=deadline())
        self.assertEqual(len(p['report']['captures']),360)

    def test_exact_native_metadata_overlay_preserves_every_count_and_empty_incompatibility(self):
        result=self.native_call(self.exact_request,self.exact_native);self.assertEqual(result.returncode,0,result.stderr)
        report=json.loads(result.stdout);self.assertEqual(report['schema_version'],'cpu-prefetch-stage18-exact-demo-family/1')
        self.assertEqual(report['native_compatible_captures'],360);self.assertIs(report['all_captures_native_compatible'],True)
        self.assertIs(report['accepted_generation_verified'],False);self.assertIs(report['execution_authority'],False)
        for name,value in [('input-',self.exact_request),('',report)]:
            Draft202012Validator(json.loads((ROOT/'config/schemas'/f'stage18-exact-demo-family-{name}v1.schema.json').read_bytes())).validate(value)
        for row in report['captures']:self.assertEqual(row['offered_counts'],[8,8])
        d=copy.deepcopy(self.exact_request);d['source_bindings'][1]['offered_count']=d['source_bindings'][1]['size_bytes']=0
        result=self.native_call(d,self.exact_native);self.assertEqual(result.returncode,0,result.stderr)
        report=json.loads(result.stdout);self.assertEqual(report['native_compatible_captures'],350)
        self.assertEqual(sum(r['status']=='INCOMPATIBLE_EMPTY_MEASUREMENT' for r in report['captures']),10)
        self.assertFalse(report['all_captures_native_compatible'])

    def test_exact_family_and_ceiling_profiles_cannot_be_mixed(self):
        for kind in ('schema','sources','ceiling'):
            d=copy.deepcopy(self.exact_request)
            if kind=='schema':d['schema_version']='cpu-prefetch-stage18-exact-pilot-family-input/1'
            elif kind=='sources':d['source_bindings'].pop()
            else:d['ceiling_request']['schema_version']=layout.REQUEST
            with self.subTest(kind=kind):self.assertNotEqual(self.native_call(d,self.exact_native).returncode,0)

    def test_native_session_gates_use_360_captures_and_keep_low_counts_informational(self):
        r=self.native_call(self.exact_request,self.session_native,dict(os.environ))
        self.assertEqual(r.returncode,0,r.stdout.decode()+r.stderr.decode());self.assertIn(b'6 tests',r.stdout)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--native',type=Path,required=True);parser.add_argument('--exact',type=Path,required=True);parser.add_argument('--session',type=Path,required=True)
    args,remaining=parser.parse_known_args();DemoLayoutTests.native=args.native.resolve();DemoLayoutTests.exact_native=args.exact.resolve();DemoLayoutTests.session_native=args.session.resolve()
    unittest.main(argv=[sys.argv[0],*remaining])
