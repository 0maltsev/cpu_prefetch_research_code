"""D385: exact restored Q15-R failure permits one fresh, finite invocation."""
from __future__ import annotations
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import time

import stage17_s180_runtime_restart_v2 as prior

compaction=prior.compaction
retained=prior.retained
archive=prior.archive
ROOT=Path('/home/omaltsev/stage17-owner-evidence/local-authoring-cpuprefetchv5-32/s180-d384-1')
UNIT='cpu-prefetch-s180-operator-10.service'
INVOCATION='a9540fe87f7b47d2b5d57e56da7ea4d6'
FAMILY='0dad8f966ef90c272d49371bfc059a2bab8cf79a44b99751015f426da4067387'
APPROVAL='docs/evidence/stage17/PILOT-D385-ACCEPTED-20261127-01/owner-acceptance.json'
APPROVAL_SHA='e4bafca2029639e3c941671e046824ae5b4d803b97ea0a15f38c77f8b4163e99'
HISTORY='docs/evidence/stage17/PILOT-D385-PREPARATION-20261127-01/failed-originals.json'
HISTORY_SHA='62139078a080bb985b7965717af4155936494f5466c553debfe2be93da546c83'
DAY_NS=86400*10**9
FAILED_METADATA_NS=0
REMAINING_CAPS_NS=71281*10**9
FORBIDDEN=('admission-complete.json','controller-handoff.json','scoped-journal','pilot-authorization.json','qualification-evidence','analysis')
_WINDOW_CREATED=False


class RestartError(archive.ArchiveError):pass


def require(ok,message):
    if not ok:raise RestartError('S180 Q15 restart: '+message)


def _frozen(relative,digest):return prior._frozen(relative,digest)


def approval():
    v=_frozen(APPROVAL,APPROVAL_SHA)
    require(v['decision']=='D385' and v['approved'] is True and v['additional_invocations']==1
        and v['new_window_authorized'] is True and v['operational_cap_seconds']==86400
        and v['measurement_captures']==180 and v['source_generation_authorized'] is False
        and v['scientific_settings_changed'] is False and v['automatic_retry'] is False
        and v['fresh_verification_and_qualification_authorized'] is True
        and v['limits_relaxed'] is False and v['stage18_authority'] is False,'exact D385 scope required')
    return APPROVAL_SHA


def recovered_history(history):
    """Extend only the known recovered prefix by its exact empty D384 FAMILY."""
    original=_frozen(prior.HISTORY,prior.HISTORY_SHA)
    seventh=history['programme']['ledger_tip'];old=original['programme']
    row=seventh['document']
    require(history['family']==FAMILY and history['programme']['ledger_sequence']==old['ledger_sequence']+1
        and seventh['file_name']==f"{old['ledger_sequence']:016d}.json" and row['sequence']==old['ledger_sequence']
        and row['kind']=='FAMILY' and row['artifact_id'] is None
        and row['previous_sha256']==old['ledger_tip']['sha256'] and row['payload']['family_id']==FAMILY,
        'exact seventh FAMILY lineage required')
    value=copy.deepcopy(original)
    value['programme']['ledger_sequence']=history['programme']['ledger_sequence']
    value['programme']['ledger_tip']={k:seventh[k] for k in ('file_name','size_bytes','sha256')}
    value['programme']['ledger_records'][seventh['file_name']]={k:seventh[k] for k in ('size_bytes','sha256')}
    return value


def assess(history,unit,observed,boot_id):
    docs={k:r['document'] for k,r in history['files'].items()};q={k:r['document'] for k,r in history['qualified_files'].items()}
    window=docs['controller-intent.json']['window_binding']
    require(boot_id==window['boot_id']==prior.OLD_WINDOW['boot_id'],'stand boot changed')
    require(docs['controller-failure.json']['failure']=='worker exited or pidfd is invalid'
        and docs['controller-failure.json']['error_type']=='ArchiveError'
        and docs['controller-failure.json']['automatic_retry'] is False,'different stopped failure')
    source=docs['source-author/completion.json'];clock=docs['clock-qualification/completion.json']
    require(source['plan_sha256']==clock['plan_sha256']==FAMILY and clock['clock_pairs_qualified'] is True
        and source['original_generation_repeated'] is False and source['independent_generation_verification_passes']==1,
        'retained completion/clock proof differs')
    terminal=q['q15-qualification/terminal.json']
    require(terminal['status']=='STOPPED' and terminal['read_result'] is None and terminal['write_result'] is None
        and terminal['failure']=='worker exited or pidfd is invalid' and terminal['automatic_retries']==0
        and bytes.fromhex(terminal['console_hex']).endswith(b'runner: FAIL: Q15-R evidence publication failed\n'),
        'exact pre-read-barrier Q15 failure required')
    cleanup=terminal['cleanup']
    require(cleanup['returncode']==1 and cleanup['leader_reaped'] is True and cleanup['process_group_gone'] is True
        and not any(cleanup[k] for k in ('descendants_detected_after_leader_exit','leader_wait_timed_out','cleanup_deadline_overrun')),
        'old Q15 cleanup incomplete')
    restoration=docs['isolation/s180-restoration.json'];isolation=docs['isolation/restoration.json']
    require(restoration['errors']==[] and restoration['plan_sha256']==FAMILY
        and all(restoration[k] is True for k in ('cpu_isolation_restoration_verified','maintenance_restoration_verified','compaction_restoration_verified'))
        and isolation['verified'] is True and isolation['errors']==[] and isolation['partition_absent'] is True,
        'original restoration failed')
    require(docs['compaction/guard/restoration.json']['verified'] is True
        and docs['compaction/guard/restoration.json']['observed_value']==1,'compaction restoration failed')
    require(archive.canonical(observed)==archive.canonical(docs['pre-hardware-state.json']['observation']),
        'current controls differ from original prestate')
    for k,v in dict(MainPID='0',ControlPID='0',NRestarts='0',ActiveState='failed',SubState='failed',Result='exit-code',NeedDaemonReload='no',InvocationID=INVOCATION).items():
        require(unit.get(k)==v,'old invocation state changed: '+k)
    command='/usr/bin/python3.14 -B /run/cpu-prefetch-s180-operator-10/stop_post.py'
    def fixed(v):return v.count('argv[]=')==1 and v.split('argv[]=',1)[1].split(' ;',1)[0]==command
    require(fixed(history['unit']['ExecStopPost']) and re.search(r' ; code=exited ; status=0 }$',history['unit']['ExecStopPost']),
        'durable successful stop-post required')
    current=unit.get('ExecStopPost','');cleared=current.endswith(' ; start_time=[n/a] ; stop_time=[n/a] ; pid=0 ; code=(null) ; status=0/0 }')
    require(fixed(current) and (cleared or re.search(r' ; code=exited ; status=0 }$',current)),
        'loaded stop-post changed or failed')
    return dict(status='ELIGIBLE_D385_RESTART',approval_sha256=APPROVAL_SHA,boot_id=boot_id,
        previous_window_binding=window,failed_metadata_charge_ns=0,remaining_metadata_ns=600*10**9,
        remaining_declared_caps_ns=REMAINING_CAPS_NS,old_failure_preserved=True,old_live_owners_reconstructed=False,
        old_restoration_verified=True,operational_window_started=False,fresh_source_verification_required=True,
        stop_post_status_cleared_by_reload=cleared,execution_authority=False,phase18_authority=False)


def verify_previous(*,hardware_prestate,deadline_ns):
    approval();require(os.getresuid()==(0,0,0) and time.monotonic_ns()<deadline_ns,'root/finite inspection required')
    h=_frozen(HISTORY,HISTORY_SHA)
    def checked(path,row,maximum=262144):
        raw=compaction._read(path,maximum);st=path.stat(follow_symlinks=False)
        require(st.st_uid==row['uid'] and st.st_gid==row['gid'] and st.st_nlink==1 and not st.st_mode&0o022
            and (st.st_uid==0 or (str(path.relative_to(ROOT)) in ('isolation/restoration.json','isolation/s180-restoration.json')
                and st.st_uid==st.st_gid==1000 and st.st_mode&0o777==0o400)), 'old evidence protection changed')
        require(len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],'old evidence bytes changed: '+str(path))
    for group in ('files','qualified_files','clock_files'):
        for name,row in h[group].items():checked(ROOT/name,row)
    require({str(p.relative_to(ROOT)) for p in (ROOT/'q15-qualification').iterdir()}==set(h['qualified_files']),
        'old qualification inventory changed')
    checked(ROOT/'compaction/owner.json',dict(h['owner'],uid=0,gid=0),4*1024**2)
    checked(ROOT/'source-author/plan.json',dict(h['source_plan'],uid=0,gid=0),4*1024**2)
    require(not any(os.path.lexists(ROOT/n) for n in FORBIDDEN),'old failed family advanced unexpectedly')
    prior.verify_recovered_programme(recovered_history(h))
    program=prior.ADMISSION_PATH.parent.parent
    for name,row in h['programme']['metadata'].items():checked(program/'metadata'/name,row)
    directory=program/'working'/FAMILY;st=directory.stat(follow_symlinks=False);entry=h['programme']['ledger_tip']['document']['payload']
    require(not list(directory.iterdir()) and (st.st_dev,st.st_ino)==(entry['device'],entry['inode']), 'old seventh directory changed')
    require(not os.path.lexists(program/'metadata'/('s180-admission-'+FAMILY+'.json'))
        and not os.path.lexists(program/'metadata'/('s180-parent-attempt-'+FAMILY+'.json')), 'old family admitted or attempted')
    for pid,ticks in ((h['files']['pre-hardware-state.json']['document']['owner_pid'],h['files']['pre-hardware-state.json']['document']['owner_start_ticks']),
            (h['qualified_files']['q15-qualification/terminal.json']['document']['native_pid'],h['qualified_files']['q15-qualification/terminal.json']['document']['native_start_ticks'])):
        try:live=compaction._ticks(pid)==int(ticks)
        except FileNotFoundError:live=False
        require(not live,'original worker is live')
    for path in (Path('/sys/fs/cgroup')/UNIT,Path('/sys/fs/cgroup/cpu-prefetch-recovery-s180-10.service'),Path('/run/systemd/system/cpu-prefetch-recovery-s180-10.service')):
        require(not os.path.lexists(path),'old cgroup/recovery unit remains')
    unit=dict(line.split('=',1) for line in compaction._systemctl('show',UNIT,
        '--property=MainPID,ControlPID,NRestarts,ActiveState,SubState,Result,NeedDaemonReload,InvocationID,ExecStopPost',deadline=deadline_ns).splitlines())
    proof=assess(h,unit,compaction._pre_hardware_observation(hardware_prestate,deadline_ns),compaction.environment._boot())
    for name,(size,digest) in retained.ORIGINALS.items():
        raw=compaction._root_file(retained.ROOT/name,1024**2);require(len(raw)==size and hashlib.sha256(raw).hexdigest()==digest,'original bank metadata changed')
    bank=json.loads(compaction._root_file(retained.ROOT/'source-author/bank.json',1024**2));paths=set()
    for row in bank['sources']:
        for kind in ('binary','envelope','derivation'):
            ref=row['record'][kind];path=Path(ref['path']);require(path.parent==retained.ROOT/'namespace/sources' and path not in paths,'original source path differs')
            retained._epoch(path);require(path.stat().st_size==ref['size_bytes'],'original extent differs');paths.add(path)
    require(len(paths)==108 and len(bank['sources'])==36 and paths==set((retained.ROOT/'namespace/sources').iterdir()),'original bank inventory differs')
    require(time.monotonic_ns()<deadline_ns,'restart inspection expired')
    proof.update(original_bank_metadata_verified=True,source_payload_bytes_read=0,source_provenance_verified=False)
    return proof


def new_window(*,proof,started_ns):
    global _WINDOW_CREATED
    require(not _WINDOW_CREATED and proof['status']=='ELIGIBLE_D385_RESTART' and proof['approval_sha256']==APPROVAL_SHA
        and proof['boot_id']==compaction.environment._boot(),'actual once-only D385 eligibility required')
    now=time.monotonic_ns();require(type(started_ns) is int and 0<started_ns<=now<=started_ns+120*10**9,'fresh bounded start required')
    _WINDOW_CREATED=True
    return dict(boot_id=proof['boot_id'],start_monotonic_ns=started_ns,end_monotonic_ns=started_ns+DAY_NS)
