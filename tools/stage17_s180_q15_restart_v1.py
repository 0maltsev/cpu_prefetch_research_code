"""D372's one finite restart after the diagnosed, restored Q15 failure.

Historical metadata establishes eligibility only. It never recreates sealed
source, qualification, environment or admission owners. No executable entry.
"""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

import stage17_s180_compaction_v1 as compaction
import stage17_s180_retained_bank_v1 as retained

archive=compaction.archive
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d369-1')
UNIT='cpu-prefetch-s180-operator-3.service'
INVOCATION='6b3c908f6ea440d287ebee2a44a280fd'
OLD_WINDOW=dict(boot_id='4c08cd05-b362-49dd-b37f-629e9c7ad79a',
    start_monotonic_ns=1962749428595552,end_monotonic_ns=2049149428595552)
APPROVAL='docs/evidence/stage17/PILOT-D372-ACCEPTED-20261125-01/owner-acceptance.json'
APPROVAL_SHA='ee5dd1db6088583ca539c355049594a37a9c4257242266b1ab9bbeb9e1561367'
HISTORY='docs/evidence/stage17/PILOT-D371-REPAIR-20261125-01/d372-stopped-stand-inspection.json'
HISTORY_SHA='eff8741908a78cc2f8a6978ae2a184c38465247ffd9c34c3b1f8ffb848826273'
DETAILS='docs/evidence/stage17/PILOT-D369-STOP-20261125-01/d369-failure-details-20261125.json'
DETAILS_SHA='98095387684e7c9f61da23e9babf8b72794a7727f9335690d5e44d8332735c89'
FILES=('controller-intent.json','controller-failure.json','source-author/completion.json',
    'source-author/failure.json','namespace/source-binding.json','namespace/failure.json',
    'isolation/s180-restoration.json','isolation/restoration.json','clock-qualification/completion.json',
    'q15-qualification/terminal.json','q15-qualification/q15-w-output-v3.json','compaction/guard/restoration.json')
FORBIDDEN=('admission-complete.json','controller-handoff.json','scoped-journal','pilot-authorization.json','analysis')
FAILED_METADATA_NS=0
REMAINING_CAPS_NS=71281*10**9
DAY_NS=86400*10**9
_WINDOW_CREATED=False
REPORT_UID=1000
RETAINED_REPORTS=frozenset(('isolation/s180-restoration.json','isolation/restoration.json'))


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 Q15 restart: '+message)


def _frozen(relative,digest):
    raw=compaction._root_file(Path(__file__).resolve().parents[1]/relative,65536)
    require(hashlib.sha256(raw).hexdigest()==digest,'accepted/historical metadata changed: '+relative)
    return json.loads(raw)


def _original_file(name,maximum):
    path=ROOT/name
    if name not in RETAINED_REPORTS:return compaction._root_file(path,maximum)
    # The accepted isolation core's retain() deliberately chowns only its
    # published reports to1000:1000 and makes them0400. Never rewrite them.
    def stamp(row):
        return (*archive.file_stamp(row),row.st_uid,row.st_gid,row.st_mode)
    with archive.open_regular(path) as stream:
        before=os.fstat(stream.fileno())
        require(before.st_uid==before.st_gid==REPORT_UID and before.st_nlink==1
            and stat.S_IMODE(before.st_mode)==0o400,'original retained-report protection differs')
        raw=stream.read(maximum+1)
        require(len(raw)<=maximum and stamp(before)==stamp(os.fstat(stream.fileno()))
            ==stamp(path.stat(follow_symlinks=False)),'retained report changed or exceeds bound')
    return raw


def approval():
    value=_frozen(APPROVAL,APPROVAL_SHA)
    require(value['approved'] is True and value['decision']=='D372' and value['additional_invocations']==1
        and value['new_window_authorized'] is True and value['operational_cap_seconds']==86400
        and value['verification_and_sealing_cap_seconds']==14400
        and value['fresh_verification_and_qualification_authorized'] is True
        and value['source_generation_authorized'] is False and value['automatic_retry'] is False
        and value['measurement_captures']==180,'exact D372 restart scope required')
    return APPROVAL_SHA


def assess(*,documents,unit,historical_stop_post,present_stages,observed,expected_observation,boot_id):
    require(boot_id==OLD_WINDOW['boot_id'],'original restored bank/stand boot changed')
    require(documents['controller-intent.json']['window_binding']==OLD_WINDOW
        and documents['controller-failure.json']['window_binding']==OLD_WINDOW,'original failed window differs')
    failure=documents['controller-failure.json']
    require(failure['failure']=='S180 Q15: Q15-W exact apply/restore readbacks differ'
        and failure['error_type']=='SessionError' and failure['automatic_retry'] is False
        and failure['stage17_complete'] is False,'different failure is not eligible')
    for key,value in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',
            Result='exit-code',NeedDaemonReload='no',InvocationID=INVOCATION).items():
        require(unit.get(key)==value,'original invocation is not stopped/unchanged: '+key)
    def fixed(value):
        return (value.count('argv[]=')==1 and value.split('argv[]=',1)[1].split(' ;',1)[0]
            =='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-3/stop_post.py')
    require(fixed(historical_stop_post) and re.search(r' ; code=exited ; status=0 }$',historical_stop_post),
        'durable successful original stop-post required')
    command=unit.get('ExecStopPost','')
    cleared=command.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed(command) and (cleared or re.search(r' ; code=exited ; status=0 }$',command)),
        'original supervised stop-post changed or failed')
    require(not present_stages,'old attempt progressed beyond failed qualification')
    restored=documents['isolation/s180-restoration.json']
    require(restored['errors']==[] and all(restored[k] is True for k in
        ('compaction_restoration_verified','cpu_isolation_restoration_verified','maintenance_restoration_verified')),
        'original restoration incomplete')
    terminal=documents['q15-qualification/terminal.json'];cleanup=terminal['cleanup']
    require(terminal['status']=='STOPPED' and terminal['automatic_retries']==0
        and cleanup['returncode']==0 and cleanup['leader_reaped'] is True and cleanup['process_group_gone'] is True,
        'original native/session cleanup incomplete')
    source=documents['source-author/completion.json']
    require(source['original_generation_passes']==source['independent_generation_verification_passes']==1
        and source['original_generation_repeated'] is False
        and documents['clock-qualification/completion.json']['clock_pairs_qualified'] is True,
        'original completed source/clock history differs')
    require(archive.canonical(observed)==archive.canonical(expected_observation),
        'current original controls differ from the restored prestate')
    return dict(status='ELIGIBLE_D372_RESTART',approval_sha256=APPROVAL_SHA,boot_id=boot_id,
        previous_window_binding=dict(OLD_WINDOW),failed_metadata_charge_ns=0,
        remaining_metadata_ns=600*10**9,remaining_declared_caps_ns=REMAINING_CAPS_NS,
        old_failure_preserved=True,old_live_owners_reconstructed=False,operational_window_started=False,
        historical_source_verification_passes=1,fresh_source_verification_required=True,
        stop_post_status_cleared_by_reload=cleared,execution_authority=False,phase18_authority=False)


def verify_previous(*,hardware_prestate,deadline_ns):
    approval();require(os.getresuid()==(0,0,0),'full-root qualified caller required')
    require(time.monotonic_ns()<deadline_ns,'finite inspection deadline expired')
    historical=_frozen(HISTORY,HISTORY_SHA);details=_frozen(DETAILS,DETAILS_SHA)
    bindings={str(Path(row['path']).relative_to(ROOT)):row for row in historical['original_documents']}
    require(set(bindings)==set(FILES),'exact original failed-file inventory required')
    documents={}
    for name,row in bindings.items():
        raw=_original_file(name,65536)
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],
            'original failed evidence changed: '+name)
        # The same frozen retain() writer adds one newline. Keep/authenticate
        # those original bytes; all other records remain exact JCS objects.
        documents[name]=json.loads(raw) if name in RETAINED_REPORTS else archive.parse_json(raw)
    prestate=details['documents']['pre-hardware-state.json'];raw=compaction._root_file(ROOT/'pre-hardware-state.json',65536)
    require(len(raw)==prestate['size_bytes'] and hashlib.sha256(raw).hexdigest()==prestate['sha256'],
        'original pre-hardware witness changed')
    prestate=archive.parse_json(raw)
    unit=dict(row.split('=',1) for row in compaction._systemctl('show',UNIT,
        '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',
        deadline=deadline_ns).splitlines())
    for path in (Path('/sys/fs/cgroup')/UNIT,Path('/sys/fs/cgroup/cpu-prefetch-recovery-s180-3.service'),
            Path('/run/systemd/system/cpu-prefetch-recovery-s180-3.service')):
        require(not os.path.lexists(path),'old owner/recovery cgroup or unit remains')
    for pid,ticks in ((prestate['owner_pid'],prestate['owner_start_ticks']),
            (documents['q15-qualification/terminal.json']['native_pid'],
             str(documents['q15-qualification/terminal.json']['native_start_ticks']))):
        try:live=compaction._ticks(pid)==int(ticks)
        except FileNotFoundError:live=False
        require(not live,'original owner/worker is still live')
    observed=compaction._pre_hardware_observation(hardware_prestate,deadline_ns)
    proof=assess(documents=documents,unit=unit,historical_stop_post=historical['unit']['ExecStopPost'],
        present_stages=[n for n in FORBIDDEN if os.path.lexists(ROOT/n)],observed=observed,
        expected_observation=prestate['observation'],boot_id=compaction.environment._boot())
    # Metadata/extents only: do not construct a timed retained-source owner in
    # preflight. That ownership begins strictly inside the new run window.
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
    proof.update(original_files=[dict(path=name,size_bytes=bindings[name]['size_bytes'],
        sha256=bindings[name]['sha256']) for name in FILES],original_bank_metadata_verified=True,
        source_payload_bytes_read=0,source_provenance_verified=False)
    return proof


def new_window(*,proof,started_ns):
    global _WINDOW_CREATED
    require(not _WINDOW_CREATED,'one new window already consumed')
    require(proof['status']=='ELIGIBLE_D372_RESTART' and proof['approval_sha256']==APPROVAL_SHA
        and proof['boot_id']==compaction.environment._boot(),'actual D372 eligibility required')
    now=time.monotonic_ns()
    require(type(started_ns) is int and 0<started_ns<=now<=started_ns+120*10**9,
        'fresh bounded invocation start required; no delayed/reused window')
    _WINDOW_CREATED=True
    return dict(boot_id=proof['boot_id'],start_monotonic_ns=started_ns,end_monotonic_ns=started_ns+DAY_NS)
