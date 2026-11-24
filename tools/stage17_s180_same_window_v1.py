"""D369's one approved restart; reuse only fixed time, never old live owners."""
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
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d367-1')
UNIT='cpu-prefetch-s180-operator-2.service'
APPROVAL='docs/evidence/stage17/PILOT-D369-ACCEPTED-20261124-01/owner-acceptance.json'
APPROVAL_SHA='07c275aacc4274d3b83cafd6c309dc90cf860c25a85086feedf2f7bf04aa519d'
HISTORICAL_STATUS='docs/evidence/stage17/PILOT-D367-CONTINUATION-20261124-01/d367-failure-restoration.json'
HISTORICAL_STATUS_SHA='bddc8a179fa1faef89bbb92af16d5035ffdeb67b95da1ae60f26367bbc6e2623'
WINDOW=dict(boot_id='4c08cd05-b362-49dd-b37f-629e9c7ad79a',
    start_monotonic_ns=1962749428595552,end_monotonic_ns=2049149428595552)
FAILED_METADATA_NS=30*10**9
REMAINING_CAPS_NS=(71281-30)*10**9
FILES={
    'controller-intent.json':(377,'fead30b92e9e65f6d81c067eeb5f7d9c04247fc8bd5365bf566d3be082699cb5'),
    'controller-failure.json':(418,'73b98488cb8213f017dcfe19dbd9e7217a4835580e7abaff385ef3d14094f06f'),
    'pre-hardware-abort.json':(1052,'97832098810d7ef7cc8168f2d30dbfbca40ed27f993dc00b0a52933781b5654b')}
FORBIDDEN=('namespace','source-author','hardware-preparation-intent.json','isolation','compaction',
    'clock-qualification','scoped-journal','pilot-authorization.json','controller-handoff.json')


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 same window: '+message)


def approval():
    raw=(Path(__file__).resolve().parents[1]/APPROVAL).read_bytes()
    require(hashlib.sha256(raw).hexdigest()==APPROVAL_SHA,'exact accepted D369 receipt required')
    v=json.loads(raw)
    require(v['approved'] is True and v['additional_invocations']==1 and v['deadline_reset'] is False
        and v['new_window_authorized'] is False and v['window_binding']==WINDOW
        and v['failed_metadata_charge_ns']==FAILED_METADATA_NS,'D369 approval scope differs')
    return APPROVAL_SHA


def assess(*,documents,unit,historical_stop_post,present_stages,observed,boot_id,now_ns):
    """Fixed finite eligibility facts, not reconstructed admission owners."""
    require(boot_id==WINDOW['boot_id'] and WINDOW['start_monotonic_ns']<=now_ns
        and now_ns+REMAINING_CAPS_NS<WINDOW['end_monotonic_ns'],
        'unchanged boot/deadline cannot fit all remaining declared work')
    for name in ('controller-intent.json','controller-failure.json'):
        require(documents[name]['window_binding']==WINDOW,'original window differs')
    failure=documents['controller-failure.json'];abort=documents['pre-hardware-abort.json']
    require(failure['automatic_retry'] is False and failure['stage17_complete'] is False
        and failure['error_type']=='FileNotFoundError','different original failure cannot restart')
    require(abort['status']=='PRE_HARDWARE_ABORT_VERIFIED' and abort['hardware_writes']==0
        and abort['original_owner_gone'] is True and abort['stage17_complete'] is False,
        'actual verified pre-hardware abort required')
    for key,value in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',
            Result='exit-code',NeedDaemonReload='no',InvocationID='6dafa31c04b8435493d91e73041e5b95').items():
        require(unit.get(key)==value,'old fixed invocation is not stopped/unchanged: '+key)
    command=unit.get('ExecStopPost','')
    def fixed_command(value):
        return (value.count('argv[]=')==1 and value.split('argv[]=',1)[1].split(' ;',1)[0]
            =='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-2/stop_post.py')
    require(fixed_command(historical_stop_post) and re.search(r' ; code=exited ; status=0 }$',historical_stop_post),
        'durable original supervised stop-post success required')
    success=re.search(r' ; code=exited ; status=0 }$',command) is not None
    cleared=command.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed_command(command) and (success or cleared),'old supervised stop-post changed or failed')
    require(not present_stages,'old attempt progressed beyond the permitted startup failure')
    require(archive.canonical(observed)==archive.canonical(abort['unchanged_original_state']),
        'current original controls differ from the verified abort')
    return dict(window_binding=dict(WINDOW),failed_metadata_charge_ns=FAILED_METADATA_NS,
        remaining_metadata_ns=570*10**9,remaining_declared_caps_ns=REMAINING_CAPS_NS,
        remaining_window_ns=WINDOW['end_monotonic_ns']-now_ns,deadline_reset=False,
        stop_post_status_cleared_by_reload=cleared,original_stop_post_success_durably_verified=True,
        old_live_owners_reconstructed=False,old_failure_preserved=True,execution_authority=False,phase18_authority=False)


def verify_previous(*,hardware_prestate,deadline_ns):
    approval();require(os.getresuid()==(0,0,0),'full-root qualified caller required')
    require(time.monotonic_ns()<deadline_ns,'finite restart inspection deadline expired')
    documents={}
    for name,(size,digest) in FILES.items():
        raw=compaction._root_file(ROOT/name,65536)
        require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original failure/abort/intent bytes changed')
        documents[name]=archive.parse_json(raw)
    raw=compaction._root_file(Path(__file__).resolve().parents[1]/HISTORICAL_STATUS,65536)
    require(hashlib.sha256(raw).hexdigest()==HISTORICAL_STATUS_SHA,'original stop-post readback changed')
    historical=json.loads(raw)
    require(historical['pre-hardware-abort.json']['sha256']==FILES['pre-hardware-abort.json'][1],
        'historical stop-post/actual abort binding differs')
    old_properties=dict(row.split('=',1) for row in historical['unit'].splitlines())
    require(all(old_properties[k]=='0' for k in ('MainPID','ControlPID','NRestarts')),
        'original readback did not verify stopped ownership')
    unit=dict(row.split('=',1) for row in compaction._systemctl('show',UNIT,
        '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',
        deadline=deadline_ns).splitlines())
    require(not os.path.lexists(Path('/sys/fs/cgroup')/UNIT),'old invocation still has a cgroup')
    stages=[name for name in FORBIDDEN if os.path.lexists(ROOT/name)]
    observed=compaction._pre_hardware_observation(hardware_prestate,deadline_ns)
    # Metadata/extent prerequisites only. The first generator verification and
    # sealed source ownership still occur once inside the real source stage.
    for name,(size,digest) in retained.ORIGINALS.items():
        raw=compaction._root_file(retained.ROOT/name,1024**2)
        require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original bank prerequisite changed')
    bank=archive.parse_json(compaction._root_file(retained.ROOT/'source-author/bank.json',1024**2));paths=set()
    for row in bank['sources']:
        for kind in ('binary','envelope','derivation'):
            ref=row['record'][kind];p=Path(ref['path'])
            require(p.parent==retained.ROOT/'namespace/sources' and p not in paths,'original bank path differs')
            retained._epoch(p);require(p.stat().st_size==ref['size_bytes'],'original bank extent changed');paths.add(p)
    require(len(bank['sources'])==36 and len(paths)==108 and set((retained.ROOT/'namespace/sources').iterdir())==paths,
        'original bank inventory differs')
    proof=assess(documents=documents,unit=unit,historical_stop_post=old_properties['ExecStopPost'],present_stages=stages,observed=observed,
        boot_id=compaction.environment._boot(),now_ns=time.monotonic_ns())
    require(time.monotonic_ns()<deadline_ns,'restart inspection deadline expired')
    proof.update(approval_sha256=APPROVAL_SHA,original_files=[dict(path=name,size_bytes=v[0],sha256=v[1])
        for name,v in sorted(FILES.items())],original_bank_metadata_verified=True,
        source_payload_bytes_read=0,source_provenance_verified=False)
    return proof
