"""Dispatch only the explicit runtime09 software check through the pinned starter."""
# FROZEN SCRIPT CONTRACT. Actual clean worker/fixture manifests and the
# final clean operator archive are required and verified when invoked.
# This preparation grants no qualification or execution authority.
HANDOFF_FROZEN=True
if not HANDOFF_FROZEN:
    raise RuntimeError('Runtime09 deployment handoff is not frozen')

import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d526.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='b1d9a3504080a3cc860d025557f68e16adf90856431daab6e052e29b31509e59'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
