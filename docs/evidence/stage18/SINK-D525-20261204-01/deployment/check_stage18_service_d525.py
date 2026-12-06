"""Dispatch only the explicit runtime08 software check through the pinned starter."""
import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d525.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='f66d57baec181046ccb21607e6aedef91707a3151356b386fe68ec03045b7698'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
