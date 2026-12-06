"""Dispatch only the explicit runtime07 software check through the pinned starter."""
import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d523.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='ec5ea350ff81925a358da75a2c580cf93b7fa40b66bc7d346a4c45666f7f31f5'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
