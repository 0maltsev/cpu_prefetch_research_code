"""Generate synthetic metadata volume only; no observations or study sources.

Run on the stand with the two retained D495 input files. Every repeated scalar
is a symbolic type-width constant, not an observed address/status/counter.
"""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

p=argparse.ArgumentParser()
p.add_argument('--software-root',type=Path,required=True)
p.add_argument('--request',type=Path,required=True)
p.add_argument('--layouts',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
a=p.parse_args()
sys.path.insert(0,str(a.software_root/'tools'))
import stage17_observation_metadata_model_v1 as model
import stage17_q16c_resource_bounds_v1 as retained


def bound(path,size,digest):
    fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
    with os.fdopen(fd,'rb') as f:
        info=os.fstat(f.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size!=size:raise ValueError('regular bounded retained input required')
        before=(info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)
        raw=f.read(size+1);after=os.fstat(f.fileno());current=path.stat(follow_symlinks=False)
        if before!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns,after.st_ctime_ns) \
                or before!=(current.st_dev,current.st_ino,current.st_size,current.st_mtime_ns,current.st_ctime_ns):
            raise ValueError('retained input epoch changed')
    if len(raw)!=size or hashlib.sha256(raw).hexdigest()!=digest:raise ValueError('retained input binding differs')
    return json.loads(raw)


request=bound(a.request,6020103,'5dafc3afdb40fbe3d59b61fd3f1191b773812050e7f421161ccfa99c9a3349da')
proof=bound(a.layouts,264627,'57e35e219f384bb3969c26b64397e84e615a4b076933217d5b8ea2cdba3e55b4')
rows=proof['report']['captures']
largest=max(rows,key=lambda r:r['expected_layout']['total_mapping_bytes'])
ordinal=largest['execution_ordinal'];layout=largest['expected_layout']
entry=request['captures'][ordinal]
assert entry['execution_ordinal']==ordinal and len(rows)==len(request['captures'])==360
full=model.control(dict(layout=layout),[0,0]);common={k:full[k] for k in retained.COMMON_KEYS}
common['regions']=model.Repeat(model.REGION,9)
regions=layout['region_bytes'];monitoring=entry['monitoring']
common['residency']=[model.residency(monitoring['during_page_count'][i] if moment==1 else size//4096)
    for _ in range(2) for moment in range(3) for i,size in enumerate(regions)]
preparations=[];samples=[]
for source in monitoring['environment_sources']:
    prep=copy.deepcopy(model.ENV_PREP)
    prep['plan']=dict(path_bytes=list(source['path'].encode()),
        **{k:source[k] for k in ('byte_capacity','chunk_bytes','max_data_reads','requested')})
    preparations.append(prep);sample=copy.deepcopy(model.ENV_SAMPLE)
    sample['raw_bytes']=model.Repeat(255,source['byte_capacity'])
    sample['reads']=model.Repeat(model.FILE_READ,source['max_data_reads']);samples.extend([sample]*6)
common.update(environment_preparations=preparations,environment_samples=samples)
# Distribute a conservative4MiB allowance across bounded tokens. It is not a
# single giant string that would test a different per-token grammar boundary.
common['fixed_metadata_allowance']=model.Repeat('A'*1024,4096)
document=dict(schema_version='cpu-prefetch-software-control-volume/1',engineering_only=True,
    value_source='SYMBOLIC TYPE-WIDTH CONSTANTS; NO OBSERVATIONS',common=common,
    scientific_measurements=0,execution_authority=False)


def chunks(value):
    if isinstance(value,model.Repeat):
        item=b''.join(chunks(value.value))
        if len(item)>1024*1024:raise ValueError('unexpected giant repeated template')
        yield b'['
        if value.count:
            yield item;unit=b','+item;batch=max(1,65536//len(unit));n=value.count-1
            while n:
                take=min(n,batch);yield unit*take;n-=take
        yield b']'
    elif type(value) is list:
        yield b'['
        for i,item in enumerate(value):
            if i:yield b','
            yield from chunks(item)
        yield b']'
    elif type(value) is dict:
        yield b'{'
        for i,key in enumerate(sorted(value,key=lambda k:k.encode('utf-16-be'))):
            if i:yield b','
            yield json.dumps(key,ensure_ascii=False,separators=(',',':')).encode();yield b':'
            yield from chunks(value[key])
        yield b'}'
    else:yield json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()


digest=hashlib.sha256();size=0
with a.output.open('xb') as f:
    os.chmod(a.output,0o600)
    for data in chunks(document):
        size+=len(data)
        if size>512*1024**2:raise ValueError('software volume cap exceeded')
        if f.write(data)!=len(data):raise OSError('short synthetic volume write')
        digest.update(data)
    f.flush();os.fsync(f.fileno())
print(json.dumps(dict(status='SYNTHETIC_VOLUME_ONLY',path=str(a.output),size_bytes=size,
    sha256=digest.hexdigest(),requested_layout_execution_ordinal=ordinal,
    native_mapping_ceiling_bytes=layout['total_mapping_bytes'],engineering_only=True,
    scientific_measurements=0,execution_authority=False),sort_keys=True))
