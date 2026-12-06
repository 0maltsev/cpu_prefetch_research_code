"""Dispatch only the explicit runtime14 software check through the pinned starter."""
# FROZEN RUNTIME14 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime14 deployment contract is not enabled')

import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d532.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='173fdb7424fd1664ac13a8442a579de45e9c13cf5ff1dc0136c76d9e9e807421'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
