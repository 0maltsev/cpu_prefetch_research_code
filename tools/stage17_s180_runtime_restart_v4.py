"""D386: preserve the exact stopped179-capture prefix; one separate invocation.

No old ACK, measurement credit, live owner reconstruction or capture adoption.
"""
from __future__ import annotations
import copy
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

import stage17_s180_runtime_restart_v3 as prior

compaction=prior.compaction
retained=prior.retained
archive=prior.archive
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d385-1')
UNIT='cpu-prefetch-s180-operator-11.service'
INVOCATION='5e74c3263ed9441295d0e4dd50946cb8'
FAMILY='bbaaa8b5201f27221361566929bd6e89ad792706fe2fbd94f2d92bd435df1ef6'
APPROVAL='docs/evidence/stage17/PILOT-D386-ACCEPTED-20261128-01/owner-acceptance.json'
APPROVAL_SHA='4ea8c55a83f7242b09707c1f77f0812a50fcefd989825d825dc20bf233553648'
HISTORY='docs/evidence/stage17/PILOT-D386-PREPARATION-20261128-01/failed-originals.json'
HISTORY_SHA='f4f9e58d1131cf25a92dbef678a8f03b2e592259e7f175f55db15f3c3efaf3ba'
PROGRAM_SCOPE_SHA256='4d0ddac91ec96bb7038f2903b965a2f1a785b63b108b5b05e645742ac8dcc0c2'
DAY_NS=prior.DAY_NS
FAILED_METADATA_NS=0
REMAINING_CAPS_NS=prior.REMAINING_CAPS_NS
FORBIDDEN=('controller-handoff.json','analysis','compaction/recovery-failure.json')
_WINDOW_CREATED=False


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 archived-prefix restart: '+message)


def _frozen(relative,digest):
    raw=compaction._root_file(Path(__file__).resolve().parents[1]/relative,16*1024**2)
    require(hashlib.sha256(raw).hexdigest()==digest,'accepted/historical metadata changed')
    return json.loads(raw)


def approval():
    value=_frozen(APPROVAL,APPROVAL_SHA)
    require(value['decision']=='D386' and value['approved'] is True
        and value['additional_invocations']==1 and value['new_window_authorized'] is True
        and value['measurement_captures']==180 and value['source_generation_authorized'] is False
        and value['scientific_settings_changed'] is False and value['automatic_retry'] is False
        and value['fresh_verification_and_qualification_authorized'] is True
        and value['operational_cap_seconds']==86400 and value['capture_watchdog_seconds']==260
        and value['prospective_cold_archive_seconds']==180 and value['previous_failed_deadline_extended'] is False
        and value['stage18_authority'] is False,'exact D386 engineering instruction scope required')
    return APPROVAL_SHA


def _checked(path,row,maximum=16*1024**2):
    raw=compaction._read(path,maximum);s=path.stat(follow_symlinks=False)
    require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not s.st_mode&0o022
        and s.st_uid==row.get('uid',0) and s.st_gid==row.get('gid',0),
        'retained metadata protection changed: '+str(path))
    require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],
        'retained metadata bytes changed: '+str(path))
    return raw


def verify_preserved_programme(store,*,before_new_family=True):
    """Fresh full replay is the caller's obligation; authenticate its exact tip."""
    store._check();h=_frozen(HISTORY,HISTORY_SHA);p=h['programme'];sequence=p['ledger_sequence']
    expected=sequence+(0 if before_new_family else 1)
    require(store._sequence==expected and len(store._record_bindings)==expected,
        'unknown later ledger activity')
    require(asdict(store._record_bindings[sequence-1])==p['ledger_tip'],
        'original complete ledger prefix changed')
    if not before_new_family:
        record=store.read_verified_record(store._record_bindings[-1])
        require(record['kind']=='FAMILY' and record['artifact_id'] is None
            and record['payload']['family_id']==store.family_id
            and record['previous_sha256']==p['ledger_tip']['sha256'],
            'only the one new reserved FAMILY may follow')
    old=set(p['family_ids']);extensions={k for k,v in store._families.items() if v.get('storage_extension') is not None}
    require(len(old)==8 and FAMILY in old and store.family_id not in old
        and extensions==(old if before_new_family else old|{store.family_id}),
        'eight exact originals and one fresh family required')
    require(store._families[FAMILY]==p['family_record'] and not store._capture_pending
        and all(row['kind']=='RELEASED' for row in store._states.values()),'original custody remains incomplete')
    states={key:value for key,value in store._states.items() if key.startswith(FAMILY+':')}
    require(len(states)==p['family_states_count']==179*8
        and hashlib.sha256(archive.canonical(states)).hexdigest()==p['family_states_sha256'],
        'original179 archived captures changed')
    program=store.root;working=program/'working'/FAMILY
    require({path.name for path in working.iterdir()}==set(p['working_files']),
        'original native evidence inventory changed')
    for name,row in p['working_files'].items():_checked(working/name,row)
    for name,row in p['metadata'].items():_checked(program/'metadata'/name,row)
    for row in p['archive_epochs']:
        path=Path(row['path']);require(path.parent==program/'archives','original archive namespace differs')
        s=path.stat(follow_symlinks=False)
        observed=dict(device=s.st_dev,inode=s.st_ino,size_bytes=s.st_size,mtime_ns=s.st_mtime_ns,
            ctime_ns=s.st_ctime_ns,nlink=s.st_nlink,uid=s.st_uid,gid=s.st_gid,mode=s.st_mode&0o777)
        require(stat.S_ISREG(s.st_mode) and observed=={key:row[key] for key in observed},
            'original archive identity changed')
    # The old seven-family view is extended only by this authenticated full
    # replay/tip. Its frozen old records, receipts and archive checks stay intact.
    old_view=prior.recovered_history(prior._frozen(prior.HISTORY,prior.HISTORY_SHA))
    old_view=copy.deepcopy(old_view)
    old_view['programme']['ledger_sequence']=sequence
    old_view['programme']['ledger_tip']=p['ledger_tip']
    prior.prior.verify_recovered_programme(old_view,current_family=None if before_new_family else store.family_id)
    for name,row in prior._frozen(prior.HISTORY,prior.HISTORY_SHA)['programme']['metadata'].items():
        _checked(program/'metadata'/name,row)
    return dict(old_family_ids=p['family_ids'],old_attempted_family_preserved=True,
        old_archived_captures_preserved=179,old_native_acknowledgements=178,old_family_adopted=False,
        original_reservation_preserved=True,old_directory_empty=False,old_admission_absent=False,
        old_recovered_custody_preserved=True,execution_authority=False)


def assess(history,unit,observed,boot_id):
    docs={name:row['document'] for name,row in history['files'].items() if 'document' in row}
    window=docs['controller-intent.json']['window_binding'];p=history['programme']
    require(boot_id==window['boot_id']==prior.prior.OLD_WINDOW['boot_id'],'stand boot changed')
    require(history['family']==FAMILY and docs['controller-failure.json']['window_binding']==window
        and docs['controller-failure.json']['failure']=='S180 execution: native family stopped; analysis and retries forbidden'
        and docs['controller-failure.json']['automatic_retry'] is False,'original stopped failure differs')
    source=docs['source-author/completion.json'];clocks=docs['clock-qualification/completion.json']
    require(source['plan_sha256']==clocks['plan_sha256']==FAMILY
        and source['original_generation_repeated'] is False and source['independent_generation_verification_passes']==1
        and clocks['clock_pairs_qualified'] is True,'original verification or clocks differ')
    q15=docs['q15-qualification/terminal.json'];qualified=docs['qualification-evidence/index.json']
    require(q15['status']=='Q15_RW_VERIFIED' and q15['failure'] is None and q15['automatic_retries']==0
        and qualified['status']=='DYNAMIC_QUALIFICATION_VERIFIED' and qualified['plan_sha256']==FAMILY,
        'original qualification differs')
    terminal=p['metadata'][f's180-launch-terminal-{FAMILY}.json']['document']
    require(terminal['status']=='STOPPED' and terminal['acknowledged_captures']==178
        and terminal['failure']=='original archive deadline expired before acknowledgement'
        and terminal['automatic_retries']==0 and terminal['quarantined'] is False,
        'original native archive stop differs')
    restored=docs['isolation/s180-restoration.json'];isolation=docs['isolation/restoration.json']
    require(restored['errors']==[] and restored['plan_sha256']==FAMILY
        and all(restored[key] is True for key in ('cpu_isolation_restoration_verified','maintenance_restoration_verified','compaction_restoration_verified'))
        and isolation['verified'] is True and isolation['errors']==[] and isolation['partition_absent'] is True
        and docs['compaction/guard/restoration.json']['verified'] is True,'original restoration failed')
    require(archive.canonical(observed)==archive.canonical(docs['pre-hardware-state.json']['observation']),
        'current controls differ from original prestate')
    for key,value in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',
            Result='exit-code',NeedDaemonReload='no',InvocationID=INVOCATION).items():
        require(unit.get(key)==value,'old invocation state changed: '+key)
    command='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-11/stop_post.py'
    def fixed(value):return value.count('argv[]=')==1 and value.split('argv[]=',1)[1].split(' ;',1)[0]==command
    require(fixed(history['unit']['ExecStopPost']) and re.search(r' ; code=exited ; status=0 }$',history['unit']['ExecStopPost']),
        'durable successful stop-post required')
    current=unit.get('ExecStopPost','');cleared=current.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed(current) and (cleared or re.search(r' ; code=exited ; status=0 }$',current)),
        'loaded stop-post changed or failed')
    return dict(status='ELIGIBLE_D386_RESTART',approval_sha256=APPROVAL_SHA,boot_id=boot_id,
        previous_window_binding=window,failed_metadata_charge_ns=0,remaining_metadata_ns=600*10**9,
        remaining_declared_caps_ns=REMAINING_CAPS_NS,old_failure_preserved=True,old_live_owners_reconstructed=False,
        old_restoration_verified=True,operational_window_started=False,fresh_source_verification_required=True,
        stop_post_status_cleared_by_reload=cleared,execution_authority=False,phase18_authority=False)


def _inspect_preserved_programme(program,deadline_ns):
    """The original custody reader authenticates the admitted scope bytes.

    The historical scope is research-user-owned; it is not a new root-owned
    controller report. Never change its owner or derive a new trusted digest.
    """
    import stage17_s180_archive_custody_v2 as stores
    limits=stores.base.CustodyLimits(16*1024**2,500000,500000,2*1024**2,deadline_ns)
    with stores.ProgramStore(program,scope_sha256=PROGRAM_SCOPE_SHA256,family_id='0'*64,
            ext009_resolution_sha256=None,limits=limits) as store:
        return verify_preserved_programme(store)


def verify_previous(*,hardware_prestate,deadline_ns):
    approval();require(os.getresuid()==(0,0,0) and time.monotonic_ns()<deadline_ns,'root/finite inspection required')
    history=_frozen(HISTORY,HISTORY_SHA)
    for name,row in history['files'].items():_checked(ROOT/name,row)
    _checked(ROOT/'source-author/plan.json',history['source_plan'])
    _checked(ROOT/'compaction/owner.json',history['owner'])
    require(not any(os.path.lexists(ROOT/name) for name in FORBIDDEN),'old failed family advanced unexpectedly')
    for path in (Path('/sys/fs/cgroup')/UNIT,Path('/sys/fs/cgroup/cpu-prefetch-recovery-s180-11.service'),
            Path('/run/systemd/system/cpu-prefetch-recovery-s180-11.service')):
        require(not os.path.lexists(path),'old cgroup/recovery unit remains')
    pre=history['files']['pre-hardware-state.json']['document']
    terminal=history['programme']['metadata'][f's180-launch-terminal-{FAMILY}.json']['document']
    for pid,ticks in ((pre['owner_pid'],pre['owner_start_ticks']),(terminal['native_pid'],terminal['native_start_ticks'])):
        try:live=compaction._ticks(pid)==int(ticks)
        except FileNotFoundError:live=False
        require(not live,'original owner or native worker is live')
    program=prior.prior.ADMISSION_PATH.parent.parent
    _inspect_preserved_programme(program,deadline_ns)
    unit=dict(line.split('=',1) for line in compaction._systemctl('show',UNIT,
        '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',deadline=deadline_ns).splitlines())
    proof=assess(history,unit,compaction._pre_hardware_observation(hardware_prestate,deadline_ns),compaction.environment._boot())
    for name,(size,digest) in retained.ORIGINALS.items():
        raw=compaction._root_file(retained.ROOT/name,1024**2)
        require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original bank metadata changed')
    bank=json.loads(compaction._root_file(retained.ROOT/'source-author/bank.json',1024**2));paths=set()
    for row in bank['sources']:
        for kind in ('binary','envelope','derivation'):
            ref=row['record'][kind];path=Path(ref['path'])
            require(path.parent==retained.ROOT/'namespace/sources' and path not in paths,'original source path differs')
            retained._epoch(path);require(path.stat().st_size==ref['size_bytes'],'original extent differs');paths.add(path)
    require(len(paths)==108 and len(bank['sources'])==36 and paths==set((retained.ROOT/'namespace/sources').iterdir()),
        'original bank inventory differs')
    require(time.monotonic_ns()<deadline_ns,'restart inspection expired')
    proof.update(original_bank_metadata_verified=True,source_payload_bytes_read=0,source_provenance_verified=False)
    return proof


def new_window(*,proof,started_ns):
    global _WINDOW_CREATED
    require(not _WINDOW_CREATED and proof['status']=='ELIGIBLE_D386_RESTART'
        and proof['approval_sha256']==APPROVAL_SHA and proof['boot_id']==compaction.environment._boot(),
        'actual once-only D386 eligibility required')
    now=time.monotonic_ns();require(type(started_ns) is int and 0<started_ns<=now<=started_ns+120*10**9,'fresh bounded start required')
    _WINDOW_CREATED=True
    return dict(boot_id=proof['boot_id'],start_monotonic_ns=started_ns,end_monotonic_ns=started_ns+DAY_NS)
