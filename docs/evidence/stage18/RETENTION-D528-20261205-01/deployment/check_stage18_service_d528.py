"""Dispatch only the explicit runtime11 software check through the pinned starter."""
# FROZEN RUNTIME11 SCRIPT CONTRACT. Qualified images, SOFTWARE peer,
# final clean operator archive and external digests are runtime inputs.
CONTRACT_FROZEN=True
DEPLOYMENT_READY=True
if not DEPLOYMENT_READY:
    raise RuntimeError('Runtime11 deployment contract is not enabled')

import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d528.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='751420ac433362cd796964ca2a4644912b173cb9b5016c5a0dea02a9308c060b'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
