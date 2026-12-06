"""Dispatch only the explicit runtime06 software check through the pinned starter."""
import hashlib
from pathlib import Path
import runpy
import sys

starter=Path(__file__).with_name('start_stage18_service_d520.py')
assert hashlib.sha256(starter.read_bytes()).hexdigest()=='055773cc57b70d19c4b506b703034eac25f260d9294aeabb647c5d66af2c7af4'
assert not any(argument.startswith('--a') for argument in sys.argv[1:])
assert not sys.flags.optimize
sys.argv=[str(starter),'--action','check',*sys.argv[1:]]
runpy.run_path(str(starter),run_name='__main__')
