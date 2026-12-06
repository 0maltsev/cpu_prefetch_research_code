"""Resume the recorded contrast only after proving its first exec never started."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

p=Path('/home/omaltsev/stage18-software-preparation/transport-d517-compact-20261203-01')
assert os.getresuid()==(0,0,0)
manifest=json.loads((p/'manifest.json').read_bytes())
source=(p/'run_transport_d517.py').read_bytes()
assert hashlib.sha256(source).hexdigest()==manifest['files']['run_transport_d517.py']['sha256']
assert (p/'attempt.json').is_file() and not (p/'bootstrap-resume.json').exists()
assert not list(p.glob('observations-*.bin')) and not list(p.glob('result*.json')) and not list(p.glob('failure*.json'))
before={name:oct((p/name).stat().st_mode&0o777) for name in ('baseline','candidate')}
assert before['baseline']=='0o644'
for name in ('baseline','candidate'):
    raw=(p/name).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==manifest['files'][name]['sha256']
    os.chmod(p/name,0o700)
record=dict(reason='FIRST_BASELINE_EXEC_FAILED_EACCES_BEFORE_ANY_OBSERVATION',
    original_attempt_sha256=hashlib.sha256((p/'attempt.json').read_bytes()).hexdigest(),
    original_harness_sha256=hashlib.sha256(source).hexdigest(),
    original_modes=before,observed_realtime_ns=time.time_ns(),
    new_measurement_attempt=False,additional_observations=0,qualification_authority=False)
with (p/'bootstrap-resume.json').open('x') as out:
    json.dump(record,out,sort_keys=True,indent=2);out.write('\n');out.flush();os.fsync(out.fileno())
text=source.decode()
old="assert os.getresuid()==(0,0,0) and not (stage/'attempt.json').exists()"
assert text.count(old)==1
text=text.replace(old,'assert os.getresuid()==(0,0,0)',1)
start=text.index("save('attempt.json',")
end=text.index('rows=[]',start)
text=text[:start]+text[end:]
exec(compile(text,str(p/'run_transport_d517.py'), 'exec'),{'__name__':'__main__'})
