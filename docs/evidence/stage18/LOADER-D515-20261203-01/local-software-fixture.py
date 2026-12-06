import argparse
import importlib
import json
from pathlib import Path
import sys
import unittest

parser=argparse.ArgumentParser()
parser.add_argument('--repository',type=Path,required=True)
parser.add_argument('--part',choices=('clocks','q15_session'),required=True)
parser.add_argument('--clock-endpoint',type=Path,required=True)
parser.add_argument('--q15-endpoint',type=Path)
arguments=parser.parse_args()
sys.path[:0]=[str(arguments.repository/'tools'),str(arguments.repository/'tests')]
tests=importlib.import_module('test_stage18_demo_'+arguments.part+'_v1')
clock=tests.clocks if arguments.part=='clocks' else tests.session.clocks
original_python=clock.platform.PYTHON
clock.platform.PYTHON=Path(sys.executable).resolve()
if arguments.part=='clocks':
    tests.ClockTests.endpoint=arguments.clock_endpoint.resolve(strict=True)
else:
    tests.SessionTests.endpoint=arguments.q15_endpoint.resolve(strict=True)
    tests.SessionTests.clock_endpoint=arguments.clock_endpoint.resolve(strict=True)
print(json.dumps(dict(software_verification_only=True,stand_execution=False,
    interpreter_identity_fixture_mapping=dict(original=str(original_python),mapped=str(clock.platform.PYTHON)),
    python=sys.version,debug=sys.flags.dev_mode)),flush=True)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(tests))
print(json.dumps(dict(part=arguments.part,tests=result.testsRun,failures=len(result.failures),
    errors=len(result.errors),skipped=len(result.skipped),success=result.wasSuccessful())),flush=True)
raise SystemExit(not result.wasSuccessful())
