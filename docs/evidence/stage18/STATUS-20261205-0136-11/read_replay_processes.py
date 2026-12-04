"""Read bounded process/source metadata for the exact active runtime11."""
import datetime
import json
import os
from pathlib import Path
import subprocess

result=subprocess.run(['systemctl','show','cpu-prefetch-stage18-demo-operator-11.service',
    '--property=ActiveState,MainPID,InvocationID'],capture_output=True,text=True,check=True,timeout=20)
fields=dict(line.split('=',1) for line in result.stdout.splitlines())
assert fields['ActiveState']=='active' and fields['InvocationID']=='61ef33ece33f48899d8cc17b22374b17'
assert fields['MainPID']=='640963'
frequency=os.sysconf('SC_CLK_TCK');pending=[640963];seen=set();rows=[]
while pending:
    pid=pending.pop()
    if pid in seen:continue
    seen.add(pid);assert len(seen)<=32
    path=Path('/proc')/str(pid)
    raw=(path/'stat').read_text();values=raw[raw.rindex(')')+2:].split()
    children=[int(n) for n in (path/'task'/str(pid)/'children').read_text().split()]
    after=(path/'stat').read_text();later=after[after.rindex(')')+2:].split()
    assert values[19]==later[19], 'PID identity changed during observation'
    rows.append(dict(pid=pid,state=values[0],parent=int(values[1]),
        start_ticks=int(values[19]),cpu_seconds=(int(values[11])+int(values[12]))/frequency,children=children))
    pending.extend(children)
root=Path('/var/lib/cpu-prefetch-stage18/stage18-demo-11/sources')
print(json.dumps(dict(observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    invocation=fields['InvocationID'],processes=rows,source_entries=sorted(p.name for p in root.iterdir()),
    bank_file_count=len(list((root/'bank').iterdir()))),sort_keys=True,indent=2))
