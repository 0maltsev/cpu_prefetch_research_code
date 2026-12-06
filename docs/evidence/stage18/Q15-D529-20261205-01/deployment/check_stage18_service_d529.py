"""Dispatch only the explicit runtime12 software check through the pinned starter."""
# FROZEN RUNTIME12 SCRIPT CONTRACT. Actual qualified a466 runner/fixture
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime12 deployment contract is not enabled')

import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d529.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='564c086be8e4101fb64355df576169b3ee15a24e813d6184f351c60f7e95a4b8'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
