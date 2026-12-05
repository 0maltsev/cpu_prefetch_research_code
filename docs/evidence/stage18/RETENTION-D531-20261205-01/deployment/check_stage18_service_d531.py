"""Dispatch only the explicit runtime13 software check through the pinned starter."""
# FROZEN RUNTIME13 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime13 deployment contract is not enabled')

import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d531.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='0ae513edef279fa5b7cbd55413563a1fdaa7a77b74a2add1f146d8036c4d0287'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
