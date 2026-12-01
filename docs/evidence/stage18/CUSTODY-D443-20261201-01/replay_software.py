"""D443 synthetic filesystem/codec proof. Never opens research data or SSH."""
import argparse
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'tests')]
from test_stage18_pilot_store_v1 import PilotStoreTests

parser=argparse.ArgumentParser()
for name in ('library','zigzag-library','reference-library','join-library','reference-join-library','zstd'):
    parser.add_argument('--'+name,type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args();args.output.mkdir(mode=0o700,parents=True,exist_ok=False)
PilotStoreTests.options=args
PilotStoreTests.setUpClass()
case=PilotStoreTests()
try:
    case.setUp()
    with case.store() as store:
        transaction=store.publish(**case.capture())
        handle=store.verify(transaction)
        snapshot=handle.snapshot();case.validate_records()
        records={}
        for kind,name in (('scope','scope.json'),('intent','intents'),('manifest','manifests'),('verification','receipts')):
            path=case.root/name if kind=='scope' else next((case.root/name).iterdir())
            records[kind]=json.loads(path.read_bytes())
        for name,value in records.items():
            (args.output/(name+'.json')).write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
        assert all(snapshot[k] is False for k in ('execution_authority','release_authority','capture_validity_verified'))
        print(json.dumps(dict(status='PASSED',constructed_software_rows_only=True,
            actual_primary_objects=4,actual_opaque_objects=1,actual_joined_reconstructions_per_sweep=2,
            sweeps=snapshot['verification']['sweeps'],record_schemas_verified=True,
            research_measurements=0,data_release_operations=0),sort_keys=True))
finally:
    case.doCleanups();PilotStoreTests.doClassCleanups()
