"""D381: one finite restart after the exact restored resource-admission deadline."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re
import time

import stage17_s180_compaction_v1 as compaction
import stage17_s180_retained_bank_v1 as retained

archive=compaction.archive
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d380-1')
UNIT='cpu-prefetch-s180-operator-7.service'
INVOCATION='76f87f17dd484e12a7a833075bc465c0'
FAMILY='5a63e96fae01f87bd7b5115e9b37fa6887e0d947bfaf715d688862eb0a63464d'
OLD_WINDOW=dict(boot_id='4c08cd05-b362-49dd-b37f-629e9c7ad79a',
    start_monotonic_ns=2082388182912380,end_monotonic_ns=2168788182912380)
APPROVAL='docs/evidence/stage17/PILOT-D381-ACCEPTED-20261126-01/owner-acceptance.json'
APPROVAL_SHA='8976af58f9f8daae12744fb31ff0f861a1d48cf2b90e5c639feeda480cc807c4'
HISTORY='docs/evidence/stage17/PILOT-D381-PREPARATION-20261126-01/failed-originals.json'
HISTORY_SHA='df3cac0dcd8b11857e02eb533ca4d02d816adc1ca3d5b3174486d721adc5a394'
FILES=('controller-intent.json','controller-failure.json','pre-hardware-state.json','hardware-preparation-intent.json',
    'source-author/completion.json','source-author/failure.json','namespace/failure.json','namespace/source-binding.json',
    'clock-qualification/completion.json','isolation/restoration.json','isolation/s180-restoration.json',
    'compaction/guard/intent.json','compaction/guard/restoration.json','compaction/normal-platform.json',
    'q15-qualification/terminal.json','q15-qualification/stage17-q15-r-result-v4.json',
    'q15-qualification/stage17-q15-w-result-v4.json','qualification-evidence/index.json','plan-admission/plan-evidence.json','plan-admission/compatibility.json',
    'plan-admission/platform.json','plan-admission/software-compatibility.json')
FOREIGN_REPORTS=frozenset(('isolation/restoration.json','isolation/s180-restoration.json'))
OWNER=(3288718,'a708f606bb5ac5017d7a22b656889a7bdfc3ec4d540ac59c812e563c811afc75')
FORBIDDEN=('qualified-plan-admission.json','resource-admission.json','scoped-journal','pilot-authorization.json','admission-complete.json','controller-handoff.json','analysis')
FAILED_METADATA_NS=0
REMAINING_CAPS_NS=71281*10**9
DAY_NS=86400*10**9
_WINDOW_CREATED=False


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 runtime restart: '+message)


def _frozen(relative,digest):
    raw=compaction._root_file(Path(__file__).resolve().parents[1]/relative,512*1024)
    require(hashlib.sha256(raw).hexdigest()==digest,'accepted/historical metadata changed')
    return json.loads(raw)


def approval():
    value=_frozen(APPROVAL,APPROVAL_SHA)
    require(value['approved'] is True and value['decision']=='D381' and value['additional_invocations']==1
        and value['new_window_authorized'] is True and value['operational_cap_seconds']==86400
        and value['verification_and_sealing_cap_seconds']==14400
        and value['fresh_verification_and_qualification_authorized'] is True
        and value['source_generation_authorized'] is False and value['automatic_retry'] is False
        and value['measurement_captures']==180,'exact D381 restart scope required')
    return APPROVAL_SHA


def assess(*,documents,unit,historical_stop_post,present_stages,observed,boot_id):
    require(boot_id==OLD_WINDOW['boot_id'],'original bank/stand boot changed')
    require(documents['controller-intent.json']['window_binding']==OLD_WINDOW
        and documents['controller-failure.json']['window_binding']==OLD_WINDOW,'original failed window differs')
    failure=documents['controller-failure.json']
    require(failure['error_type']=='ResourceError' and failure['failure']==
        'S180 resources: original resource deadline expired'
        and failure['automatic_retry'] is False and failure['stage17_complete'] is False,'different original failure')
    source=documents['source-author/completion.json'];clocks=documents['clock-qualification/completion.json']
    require(source['original_generation_passes']==1 and source['original_generation_repeated'] is False
        and source['independent_generation_verification_passes']==1 and source['plan_sha256']==FAMILY
        and clocks['clock_pairs_qualified'] is True and clocks['full_qualification'] is False
        and clocks['plan_sha256']==FAMILY,'original verified sources/clocks differ')
    terminal=documents['q15-qualification/terminal.json'];qualified=documents['qualification-evidence/index.json']
    require(terminal['status']=='Q15_RW_VERIFIED' and terminal['failure'] is None
        and terminal['automatic_retries']==0 and terminal['clock_and_q15_evidence_complete'] is True
        and terminal['plan_sha256']==FAMILY and qualified['plan_sha256']==FAMILY
        and qualified['status']=='DYNAMIC_QUALIFICATION_VERIFIED' and qualified['dynamic_qualification_verified'] is True
        and len(qualified['envelopes'])==10,'original complete Q15/export differs')
    for phase,state in (('r','Q15_R_READ_ONLY_COMPLETE'),('w','Q15_W_RESTORED_COMPLETE')):
        result=documents['q15-qualification/stage17-q15-'+phase+'-result-v4.json']
        require(result['terminal_state']==state and result['quarantined'] is False,'original native Q15 failed')
    require(documents['q15-qualification/stage17-q15-w-result-v4.json']['restoration_verified'] is True,
        'original native W restoration failed')
    plan=documents['plan-admission/plan-evidence.json'];bridge=plan['runtime_identity_bridge']
    require(plan['plan_sha256']==FAMILY and plan['scoped_ext008_semantics_verified'] is True
        and plan['full_programme_resource_admission'] is False and bridge['same_image_verified'] is True
        and bridge['qualification_runtime_binding']==qualified['measurement_runtime_binding']
        and bridge['pilot_runtime_binding']==dict(role='STAGE17_S180_NATIVE_WORKER',
            profile='STAGE17-S180-NATIVE-WORKER-v1',sha256=compaction.NATIVE_SHA,size_bytes=compaction.NATIVE_SIZE),
        'original completed plan bridge differs')
    require(documents['namespace/failure.json']['status']=='FAILED_NO_RETRY'
        and documents['source-author/failure.json']['source_reuse_consumed'] is True,'original failure latches differ')
    restoration=documents['isolation/s180-restoration.json'];isolation=documents['isolation/restoration.json']
    require(restoration['errors']==[] and restoration['plan_sha256']==FAMILY and restoration['window_binding']==OLD_WINDOW
        and all(restoration[k] is True for k in ('cpu_isolation_restoration_verified','maintenance_restoration_verified','compaction_restoration_verified'))
        and isolation['verified'] is True and isolation['errors']==[] and isolation['partition_absent'] is True,
        'original platform restoration failed')
    hardware=restoration['hardware_readbacks']
    require([r['cpu'] for r in hardware]==[8,1,0] and all(r['verified'] is True
        and r['observed_value']==r['expected_value']==0 for r in hardware),'original hardware restoration failed')
    guard=documents['compaction/guard/restoration.json'];intent=documents['compaction/guard/intent.json']
    require(guard['verified'] is True and guard['intent_sha256']==hashlib.sha256(archive.canonical(intent)).hexdigest()
        and guard['observed_value']==guard['requested_value']==1,'original compaction restoration failed')
    normal=documents['compaction/normal-platform.json']
    require(normal['owner_sha256']==OWNER[1] and normal['platform']['errors']==[] and all(normal['platform'][k] is True
        for k in ('hardware_restoration_verified','cpu_isolation_restoration_verified','maintenance_restoration_verified')),
        'original platform/owner proof differs')
    for key,value in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',
            Result='exit-code',NeedDaemonReload='no',InvocationID=INVOCATION).items():
        require(unit.get(key)==value,'original invocation is not stopped/unchanged: '+key)
    def fixed(value):
        return (value.count('argv[]=')==1 and value.split('argv[]=',1)[1].split(' ;',1)[0]
            =='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-7/stop_post.py')
    require(fixed(historical_stop_post) and re.search(r' ; code=exited ; status=0 }$',historical_stop_post),
        'durable original successful stop-post required')
    command=unit.get('ExecStopPost','')
    cleared=command.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed(command) and (cleared or re.search(r' ; code=exited ; status=0 }$',command)),
        'original supervised stop-post changed or failed')
    require(not present_stages,'old attempt progressed beyond pre-admission failure')
    require(archive.canonical(observed)==archive.canonical(documents['pre-hardware-state.json']['observation']),
        'current controls differ from original prestate')
    return dict(status='ELIGIBLE_D381_RESTART',approval_sha256=APPROVAL_SHA,boot_id=boot_id,
        previous_window_binding=dict(OLD_WINDOW),failed_metadata_charge_ns=0,remaining_metadata_ns=600*10**9,
        remaining_declared_caps_ns=REMAINING_CAPS_NS,old_failure_preserved=True,old_live_owners_reconstructed=False,
        old_restoration_verified=True,operational_window_started=False,fresh_source_verification_required=True,
        stop_post_status_cleared_by_reload=cleared,execution_authority=False,phase18_authority=False)


def verify_previous(*,hardware_prestate,deadline_ns):
    approval();require(os.getresuid()==(0,0,0),'full-root qualified caller required')
    require(time.monotonic_ns()<deadline_ns,'finite inspection deadline expired')
    historical=_frozen(HISTORY,HISTORY_SHA);bindings=historical['files']
    require(set(bindings)==set(FILES),'exact failed evidence inventory required');documents={}
    for name,row in bindings.items():
        path=ROOT/name;raw=compaction._read(path,128*1024 if name=='plan-admission/software-compatibility.json' else 65536);st=path.stat(follow_symlinks=False)
        require(st.st_uid==row['uid'] and st.st_gid==row['gid'] and st.st_nlink==1 and not st.st_mode&0o022
            and (st.st_uid==0 or (name in FOREIGN_REPORTS and st.st_uid==st.st_gid==1000 and st.st_mode&0o777==0o400)),
            'original report protection differs: '+name)
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'original failed evidence changed: '+name)
        documents[name]=json.loads(raw)
    require({str(p.relative_to(ROOT)) for p in (ROOT/'plan-admission').iterdir()}
        =={name for name in FILES if name.startswith('plan-admission/')},'original plan-support inventory changed')
    qualified_files=historical['qualified_files']
    require(set(qualified_files)=={str(p.relative_to(ROOT)) for name in ('q15-qualification','qualification-evidence')
        for p in (ROOT/name).iterdir()},'original Q15/export inventory differs')
    for name,row in qualified_files.items():
        raw=compaction._root_file(ROOT/name,65536)
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],
            'original Q15/export evidence changed: '+name)
    prestate=documents['pre-hardware-state.json']
    require(bindings['pre-hardware-state.json']['sha256']==documents['hardware-preparation-intent.json']['original_pre_hardware_sha256'],
        'original hardware intent/prestate binding differs')
    raw=compaction._root_file(ROOT/'compaction/owner.json',4*1024**2)
    require((len(raw),hashlib.sha256(raw).hexdigest())==OWNER,'original restoration owner bytes differ')
    clocks=documents['clock-qualification/completion.json'];seen=set()
    for row in clocks['pair_results']:
        path=Path(row['path']);require(path.parent in {ROOT/'clock-qualification/near',ROOT/'clock-qualification/far'}
            and path.name in {'result.json','clock-raw.json'} and path not in seen,'original clock inventory differs')
        raw=compaction._root_file(path,65536)
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'original clock evidence changed');seen.add(path)
    require(len(seen)==4,'both original clock pairs required')
    unit=dict(row.split('=',1) for row in compaction._systemctl('show',UNIT,
        '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',deadline=deadline_ns).splitlines())
    for path in (Path('/sys/fs/cgroup')/UNIT,Path('/sys/fs/cgroup/cpu-prefetch-recovery-s180-7.service'),
            Path('/run/systemd/system/cpu-prefetch-recovery-s180-7.service')):
        require(not os.path.lexists(path),'old owner/recovery cgroup or unit remains')
    try:live=compaction._ticks(prestate['owner_pid'])==int(prestate['owner_start_ticks'])
    except FileNotFoundError:live=False
    require(not live,'original owner is still live')
    proof=assess(documents=documents,unit=unit,historical_stop_post=historical['unit']['ExecStopPost'],
        present_stages=[n for n in FORBIDDEN if os.path.lexists(ROOT/n)],
        observed=compaction._pre_hardware_observation(hardware_prestate,deadline_ns),boot_id=compaction.environment._boot())
    for name,(size,digest) in retained.ORIGINALS.items():
        raw=compaction._root_file(retained.ROOT/name,1024**2)
        require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original bank prerequisite changed')
    bank=archive.parse_json(compaction._root_file(retained.ROOT/'source-author/bank.json',1024**2));paths=set()
    for row in bank['sources']:
        for kind in ('binary','envelope','derivation'):
            ref=row['record'][kind];path=Path(ref['path'])
            require(path.parent==retained.ROOT/'namespace/sources' and path not in paths,'original bank path differs')
            retained._epoch(path);require(path.stat().st_size==ref['size_bytes'],'original bank extent changed');paths.add(path)
    require(len(bank['sources'])==36 and len(paths)==108 and set((retained.ROOT/'namespace/sources').iterdir())==paths,'original bank inventory differs')
    require(time.monotonic_ns()<deadline_ns,'restart inspection expired')
    proof.update(original_bank_metadata_verified=True,source_payload_bytes_read=0,source_provenance_verified=False)
    return proof


def new_window(*,proof,started_ns):
    global _WINDOW_CREATED
    require(not _WINDOW_CREATED,'one new window already consumed')
    require(proof['status']=='ELIGIBLE_D381_RESTART' and proof['approval_sha256']==APPROVAL_SHA
        and proof['boot_id']==compaction.environment._boot(),'actual D381 eligibility required')
    now=time.monotonic_ns()
    require(type(started_ns) is int and 0<started_ns<=now<=started_ns+120*10**9,'fresh bounded invocation start required')
    _WINDOW_CREATED=True
    return dict(boot_id=proof['boot_id'],start_monotonic_ns=started_ns,end_monotonic_ns=started_ns+DAY_NS)
