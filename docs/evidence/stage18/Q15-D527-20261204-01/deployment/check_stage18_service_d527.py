"""Dispatch only the explicit runtime10 software check through the pinned starter."""
# FROZEN RUNTIME10 SCRIPT CONTRACT. Actual qualified runner/fixture images,
# manifests and final clean operator archive are required at invocation.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime10 deployment contract is not enabled')

import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d527.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='348160d845fd0b4bd4b3c66b9bc0fce74c04800e77372609a57e800a22ec24ad'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
