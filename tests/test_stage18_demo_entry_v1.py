"""D474 demo sealed entry/start tests; test-linked dispatch, no research."""
import argparse
from pathlib import Path
import sys
import unittest
import test_stage18_native_entry_v1 as full

class DemoWorkerTests(full.WorkerTests):
    demo=True

    def test_full_entry_flag_cannot_dispatch_demo(self):
        self.rejected(mode='--execute-stage18-qhcb8-v1')

    def test_unknown_mode_is_not_a_backend_override(self):
        self.rejected(mode='--execute-stage18-demo360-unsafe')

    def test_full_readiness_cannot_admit_demo(self):
        self.rejected(change=lambda r,c,d:c.update(readiness_scope='D402-QHCB8-PILOT-SCOPED-READY-v1'))

    def test_full_policy_cannot_replace_accepted_demo_custody(self):
        self.rejected(change=lambda r,c,d:r['custody'].update(storage_policy_sha256=full.POLICY))

    def test_full_family_cannot_enter_demo_mode(self):
        self.rejected(change=lambda r,c,d:r['session'].update(family_input=full.source_fixture()))

    def test_sink_reserves_every_demo_capture(self):
        self.rejected(change=lambda r,c,d:r['sink_limits'].update(maximum_files=3241))

    def test_seven_day_window_cannot_replace_four_day_window(self):
        def change(r,c,d):
            end=r['session']['window']['start_monotonic_ns']+full.CAP
            r['session']['window']['end_monotonic_ns']=end
            r['session']['scope']['window_end_monotonic_ns']=end
        self.rejected(change=change)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--peer',type=Path,required=True)
    parser.add_argument('--production',type=Path,required=True);args,rest=parser.parse_known_args()
    DemoWorkerTests.peer=args.peer.resolve(strict=True);DemoWorkerTests.production=args.production.resolve(strict=True)
    unittest.main(argv=[sys.argv[0],*rest],defaultTest='DemoWorkerTests')
