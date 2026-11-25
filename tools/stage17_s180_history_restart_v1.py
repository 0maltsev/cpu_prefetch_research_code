"""D375's one approved restart after the verified pre-source history failure.

Authenticate preserved originals and current controls; never recreate old live
owners. Preflight does not create a window or retained-source owner.
"""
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
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d372-1')
UNIT='cpu-prefetch-s180-operator-4.service'
INVOCATION='c886cbaa7e32478f85179ca41c2a5d74'
OLD_WINDOW=dict(boot_id='4c08cd05-b362-49dd-b37f-629e9c7ad79a',
    start_monotonic_ns=2018653500189290,end_monotonic_ns=2105053500189290)
APPROVAL='docs/evidence/stage17/PILOT-D375-ACCEPTED-20261125-01/owner-acceptance.json'
APPROVAL_SHA='f5ece6d42bbee8e38e9a1e872ec645ceeeea6fb2c48eef737633ebe8828a0259'
HISTORY='docs/evidence/stage17/PILOT-D375-PREPARATION-20261125-01/d375-restart-inspection.json'
HISTORY_SHA='60d04db83ff2d473b140ae80aa373039abd84cc50bf9b71244e926620ecb1d19'
FILES=('controller-intent.json','controller-failure.json','pre-hardware-state.json','pre-hardware-abort.json',
    'namespace/intent.json','namespace/failure.json')
FORBIDDEN=('namespace/reuse-intent.json','namespace/ready.json','namespace/source-binding.json','source-author',
    'hardware-preparation-intent.json','isolation','compaction','clock-qualification','q15-qualification',
    'scoped-journal','pilot-authorization.json','admission-complete.json','controller-handoff.json','analysis')
FAILED_METADATA_NS=0
REMAINING_CAPS_NS=71281*10**9
DAY_NS=86400*10**9
_WINDOW_CREATED=False


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 history restart: '+message)


def _frozen(relative,digest):
    raw=compaction._root_file(Path(__file__).resolve().parents[1]/relative,65536)
    require(hashlib.sha256(raw).hexdigest()==digest,'accepted/historical metadata changed')
    return json.loads(raw)


def approval():
    value=_frozen(APPROVAL,APPROVAL_SHA)
    require(value['approved'] is True and value['decision']=='D375' and value['additional_invocations']==1
        and value['new_window_authorized'] is True and value['operational_cap_seconds']==86400
        and value['verification_and_sealing_cap_seconds']==14400
        and value['fresh_verification_and_qualification_authorized'] is True
        and value['source_generation_authorized'] is False and value['automatic_retry'] is False
        and value['measurement_captures']==180,'exact D375 restart scope required')
    return APPROVAL_SHA


def assess(*,documents,unit,historical_stop_post,present_stages,observed,boot_id):
    require(boot_id==OLD_WINDOW['boot_id'],'original bank/stand boot changed')
    require(documents['controller-intent.json']['window_binding']==OLD_WINDOW
        and documents['controller-failure.json']['window_binding']==OLD_WINDOW,'original failed window differs')
    failure=documents['controller-failure.json'];abort=documents['pre-hardware-abort.json']
    require(failure['failure']=='S180 namespaces: stand history contains a collision, missing evidence or audit failure'
        and failure['error_type']=='NamespaceError' and failure['automatic_retry'] is False
        and failure['stage17_complete'] is False,'different original failure is not eligible')
    require(abort['status']=='PRE_HARDWARE_ABORT_VERIFIED' and abort['hardware_writes']==0
        and abort['original_owner_gone'] is True and abort['stage17_complete'] is False,
        'original pre-hardware abort is not verified')
    require(documents['namespace/failure.json']['status']=='FAILED_NO_RETRY','original namespace failure changed')
    for key,value in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',
            Result='exit-code',NeedDaemonReload='no',InvocationID=INVOCATION).items():
        require(unit.get(key)==value,'original invocation is not stopped/unchanged: '+key)
    def fixed(value):
        return (value.count('argv[]=')==1 and value.split('argv[]=',1)[1].split(' ;',1)[0]
            =='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-4/stop_post.py')
    require(fixed(historical_stop_post) and re.search(r' ; code=exited ; status=0 }$',historical_stop_post),
        'durable original successful stop-post required')
    command=unit.get('ExecStopPost','')
    cleared=command.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed(command) and (cleared or re.search(r' ; code=exited ; status=0 }$',command)),
        'original supervised stop-post changed or failed')
    require(not present_stages,'old attempt progressed beyond failed history audit')
    require(archive.canonical(observed)==archive.canonical(abort['unchanged_original_state']),
        'current controls differ from original verified abort')
    return dict(status='ELIGIBLE_D375_RESTART',approval_sha256=APPROVAL_SHA,boot_id=boot_id,
        previous_window_binding=dict(OLD_WINDOW),failed_metadata_charge_ns=0,remaining_metadata_ns=600*10**9,
        remaining_declared_caps_ns=REMAINING_CAPS_NS,old_failure_preserved=True,old_live_owners_reconstructed=False,
        old_pre_hardware_abort_verified=True,operational_window_started=False,fresh_source_verification_required=True,
        stop_post_status_cleared_by_reload=cleared,execution_authority=False,phase18_authority=False)


def verify_previous(*,hardware_prestate,deadline_ns):
    approval();require(os.getresuid()==(0,0,0),'full-root qualified caller required')
    require(time.monotonic_ns()<deadline_ns,'finite inspection deadline expired')
    historical=_frozen(HISTORY,HISTORY_SHA);bindings=historical['files']
    require(set(bindings)==set(FILES),'exact failed evidence inventory required')
    documents={}
    for name,row in bindings.items():
        raw=compaction._root_file(ROOT/name,65536)
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],
            'original failed evidence changed: '+name)
        documents[name]=archive.parse_json(raw)
    prestate=documents['pre-hardware-state.json'];raw=compaction._root_file(ROOT/'pre-hardware-state.json',65536)
    require(hashlib.sha256(raw).hexdigest()==documents['pre-hardware-abort.json']['original_pre_hardware_sha256'],
        'original abort/prestate binding differs')
    unit=dict(row.split('=',1) for row in compaction._systemctl('show',UNIT,
        '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',
        deadline=deadline_ns).splitlines())
    for path in (Path('/sys/fs/cgroup')/UNIT,Path('/sys/fs/cgroup/cpu-prefetch-recovery-s180-4.service'),
            Path('/run/systemd/system/cpu-prefetch-recovery-s180-4.service')):
        require(not os.path.lexists(path),'old owner/recovery cgroup or unit remains')
    try:live=compaction._ticks(prestate['owner_pid'])==int(prestate['owner_start_ticks'])
    except FileNotFoundError:live=False
    require(not live,'original owner is still live')
    observed=compaction._pre_hardware_observation(hardware_prestate,deadline_ns)
    proof=assess(documents=documents,unit=unit,historical_stop_post=historical['unit']['ExecStopPost'],
        present_stages=[n for n in FORBIDDEN if os.path.lexists(ROOT/n)],observed=observed,
        boot_id=compaction.environment._boot())
    # Exact bank metadata/extents only; actual retained ownership and accepted
    # generator verification begin once inside the new controller window.
    for name,(size,digest) in retained.ORIGINALS.items():
        raw=compaction._root_file(retained.ROOT/name,1024**2)
        require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original bank prerequisite changed')
    bank=archive.parse_json(compaction._root_file(retained.ROOT/'source-author/bank.json',1024**2));paths=set()
    for row in bank['sources']:
        for kind in ('binary','envelope','derivation'):
            ref=row['record'][kind];path=Path(ref['path'])
            require(path.parent==retained.ROOT/'namespace/sources' and path not in paths,'original bank path differs')
            retained._epoch(path);require(path.stat().st_size==ref['size_bytes'],'original bank extent changed');paths.add(path)
    require(len(bank['sources'])==36 and len(paths)==108 and set((retained.ROOT/'namespace/sources').iterdir())==paths,
        'original bank inventory differs')
    require(time.monotonic_ns()<deadline_ns,'restart inspection expired')
    proof.update(original_files=[dict(path=n,size_bytes=bindings[n]['size_bytes'],sha256=bindings[n]['sha256']) for n in FILES],
        original_bank_metadata_verified=True,source_payload_bytes_read=0,source_provenance_verified=False)
    return proof


def new_window(*,proof,started_ns):
    global _WINDOW_CREATED
    require(not _WINDOW_CREATED,'one new window already consumed')
    require(proof['status']=='ELIGIBLE_D375_RESTART' and proof['approval_sha256']==APPROVAL_SHA
        and proof['boot_id']==compaction.environment._boot(),'actual D375 eligibility required')
    now=time.monotonic_ns()
    require(type(started_ns) is int and 0<started_ns<=now<=started_ns+120*10**9,'fresh bounded invocation start required')
    _WINDOW_CREATED=True
    return dict(boot_id=proof['boot_id'],start_monotonic_ns=started_ns,end_monotonic_ns=started_ns+DAY_NS)
