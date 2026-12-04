"""Read retained native control records only; no raw sample arrays or changes."""
import hashlib,json
from pathlib import Path
root=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-08')
names=('native/s18-e0-attempt.json','native/s18-e0-checkpoint.json','native/s18-e0-native-record.json','native/s18-native-session-ledger.json','native/s18-native-worker-entry.json','controller/attempt.json','controller/grant-sent.json','exit/preparation.json')
records={}
for name in names:
 p=root/name;raw=p.read_bytes();assert 0<len(raw)<512*1024
 records[name]=dict(size_bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),record=json.loads(raw))
print(json.dumps(records,sort_keys=True,indent=2))
