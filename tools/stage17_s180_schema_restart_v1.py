"""D378: one finite restart of the exact restored pre-Q15 schema failure."""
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
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d375-1')
UNIT='cpu-prefetch-s180-operator-5.service'
INVOCATION='a978cf4d933345eea8c58904ceab7ce7'
FAMILY='8b6249918f9f7aed11463e40257f6e458a21b3f1eb50912e1c21f50067ecca48'
OLD_WINDOW=dict(boot_id='4c08cd05-b362-49dd-b37f-629e9c7ad79a',
    start_monotonic_ns=2046281341298989,end_monotonic_ns=2132681341298989)
APPROVAL='docs/evidence/stage17/PILOT-D378-ACCEPTED-20261125-01/owner-acceptance.json'
APPROVAL_SHA='26c0b2c7c655769bc48730bb8acc95ae54966913052a5888d6477a21dc1b561d'
HISTORY='docs/evidence/stage17/PILOT-D378-PREPARATION-20261125-01/failed-originals.json'
HISTORY_SHA='00d7247a74fa3e303bf363aa8dced0f7ab8f015291f6e31c14fa581e2fa88706'
FILES=('controller-intent.json','controller-failure.json','pre-hardware-state.json','hardware-preparation-intent.json',
    'source-author/completion.json','source-author/failure.json','namespace/failure.json','namespace/source-binding.json',
    'clock-qualification/completion.json','isolation/restoration.json','isolation/s180-restoration.json',
    'compaction/guard/intent.json','compaction/guard/restoration.json','compaction/normal-platform.json')
FOREIGN_REPORTS=frozenset(('isolation/restoration.json','isolation/s180-restoration.json'))
OWNER=(3288718,'6bde719d1c23dff8e97a922047bcc1ceef9a303e9acf35b0ff281d85bee6738e')
FORBIDDEN=('q15-qualification','scoped-journal','pilot-authorization.json','admission-complete.json','controller-handoff.json','analysis')
FAILED_METADATA_NS=0
REMAINING_CAPS_NS=71281*10**9
DAY_NS=86400*10**9
_WINDOW_CREATED=False


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 schema restart: '+message)


def _frozen(relative,digest):
    raw=compaction._root_file(Path(__file__).resolve().parents[1]/relative,65536)
    require(hashlib.sha256(raw).hexdigest()==digest,'accepted/historical metadata changed')
    return json.loads(raw)


def approval():
    value=_frozen(APPROVAL,APPROVAL_SHA)
    require(value['approved'] is True and value['decision']=='D378' and value['additional_invocations']==1
        and value['new_window_authorized'] is True and value['operational_cap_seconds']==86400
        and value['verification_and_sealing_cap_seconds']==14400
        and value['fresh_verification_and_qualification_authorized'] is True
        and value['source_generation_authorized'] is False and value['automatic_retry'] is False
        and value['measurement_captures']==180,'exact D378 restart scope required')
    return APPROVAL_SHA


def assess(*,documents,unit,historical_stop_post,present_stages,observed,boot_id):
    require(boot_id==OLD_WINDOW['boot_id'],'original bank/stand boot changed')
    require(documents['controller-intent.json']['window_binding']==OLD_WINDOW
        and documents['controller-failure.json']['window_binding']==OLD_WINDOW,'original failed window differs')
    failure=documents['controller-failure.json']
    require(failure['error_type']=='FileNotFoundError' and failure['failure']==
        "[Errno 2] No such file or directory: '/opt/cpu-prefetch-s180-service-5/config/schemas/stage17-q15-w-output-v3.schema.json'"
        and failure['automatic_retry'] is False and failure['stage17_complete'] is False,'different original failure')
    source=documents['source-author/completion.json'];clocks=documents['clock-qualification/completion.json']
    require(source['original_generation_passes']==1 and source['original_generation_repeated'] is False
        and source['independent_generation_verification_passes']==1 and source['plan_sha256']==FAMILY
        and clocks['clock_pairs_qualified'] is True and clocks['full_qualification'] is False
        and clocks['plan_sha256']==FAMILY,'original verified sources/clocks differ')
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
            =='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-5/stop_post.py')
    require(fixed(historical_stop_post) and re.search(r' ; code=exited ; status=0 }$',historical_stop_post),
        'durable original successful stop-post required')
    command=unit.get('ExecStopPost','')
    cleared=command.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed(command) and (cleared or re.search(r' ; code=exited ; status=0 }$',command)),
        'original supervised stop-post changed or failed')
    require(not present_stages,'old attempt progressed beyond pre-Q15 failure')
    require(archive.canonical(observed)==archive.canonical(documents['pre-hardware-state.json']['observation']),
        'current controls differ from original prestate')
    return dict(status='ELIGIBLE_D378_RESTART',approval_sha256=APPROVAL_SHA,boot_id=boot_id,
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
        path=ROOT/name;raw=compaction._read(path,65536);st=path.stat(follow_symlinks=False)
        require(st.st_uid==row['uid'] and st.st_gid==row['gid'] and st.st_nlink==1 and not st.st_mode&0o022
            and (st.st_uid==0 or (name in FOREIGN_REPORTS and st.st_uid==st.st_gid==1000 and st.st_mode&0o777==0o400)),
            'original report protection differs: '+name)
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'original failed evidence changed: '+name)
        documents[name]=json.loads(raw)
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
    for path in (Path('/sys/fs/cgroup')/UNIT,Path('/sys/fs/cgroup/cpu-prefetch-recovery-s180-5.service'),
            Path('/run/systemd/system/cpu-prefetch-recovery-s180-5.service')):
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
    require(proof['status']=='ELIGIBLE_D378_RESTART' and proof['approval_sha256']==APPROVAL_SHA
        and proof['boot_id']==compaction.environment._boot(),'actual D378 eligibility required')
    now=time.monotonic_ns()
    require(type(started_ns) is int and 0<started_ns<=now<=started_ns+120*10**9,'fresh bounded invocation start required')
    _WINDOW_CREATED=True
    return dict(boot_id=proof['boot_id'],start_monotonic_ns=started_ns,end_monotonic_ns=started_ns+DAY_NS)
