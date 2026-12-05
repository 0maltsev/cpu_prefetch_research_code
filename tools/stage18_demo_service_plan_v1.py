"""Prospective engineering admission for the fixed 360-capture demo.

This module binds the accepted demo clock policy. Requested limits are not observations;
the actual service must read back sufficient resources before creating a Window.
An operational ceiling is not a statistical guarantee of successful completion.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import resource
import stat
import time

NS=10**9
GIB=1024**3
CAP_NS=345600*NS
# Qualified native worker's complete entry ceiling, reserved outside session output.
NATIVE_ENTRY_BYTES=65536
SCHEMA='cpu-prefetch-stage18-demo-service-plan/3'
FIELDS=frozenset('clock_policy clock_policy_sha256 schema_version allowances_ns source_pool source_limits declared_prestate native_budgets sink_limits store_limits reader_limits workspace_limits retention_limits final_limits finalization analysis runtime startup_ns capacity_policy raw_maximum_array_bytes measured_budget_sha256 process_limits identity isolation authorization'.split())
STAGES=tuple('preflight source_author source_verify exact_layout platform_prepare clock_near clock_far q15 collection child_platform_cleanup collection_sealing finalization external_exit_publication'.split())
GROUPS={
    'source_pool':'cpus worker_address_space_bytes worker_cpu_seconds descriptor_limit broker_address_space_bytes cleanup_reserve_ns',
    'source_limits':'maximum_source_bytes maximum_metadata_bytes maximum_sealed_pair_bytes maximum_vector_bytes maximum_pair_loading_ns descriptor_reserve',
    'sink_limits':'maximum_artifact_bytes total_bytes maximum_files reserve_bytes',
    'store_limits':'quota_bytes reserve_bytes max_object_bytes max_original_bytes max_files max_metadata_bytes max_metadata_nodes',
    'reader_limits':'input_bytes scratch_bytes page_arrays drain_row_bytes resident_nodes',
    'workspace_limits':'maximum_candidate_bytes maximum_metadata_bytes maximum_metadata_nodes metadata_quota_bytes reserve_bytes maximum_fd_entries maximum_maps_bytes',
    'retention_limits':'maximum_metadata_bytes maximum_metadata_nodes metadata_quota_bytes reserve_bytes',
    'final_limits':'maximum_control_bytes maximum_metadata_bytes maximum_metadata_nodes metadata_quota_bytes maximum_metadata_files reserve_bytes maximum_fd_entries maximum_maps_bytes',
    'finalization':'per_capture_ns setup_ns finish_ns maximum_frame_bytes maximum_total_frame_bytes',
    'analysis':'maximum_checkpoint_bytes maximum_original_bytes maximum_metadata_bytes maximum_metadata_nodes maximum_record_count maximum_schedule_payload_bytes',
    'runtime':'plot_control_ns native_exit_ns external_exit_ns',
    'process_limits':'address_space_bytes locked_memory_bytes descriptor_limit service_memory_bytes memory_available_bytes filesystem_free_bytes filesystem_free_inodes',
    'identity':'session_id family_id namespace_id',
    'isolation':'remaining_work_ns cleanup_ns',
    'authorization':'issued_at_epoch_seconds expires_at_epoch_seconds',
}


class Error(ValueError):pass


def need(condition,message):
    if not condition:raise Error('Stage18 service plan: '+message)


def uint(value,label):
    need(type(value) is int and 0<value<1<<63,'positive bounded '+label+' required')
    return value


def keys(value,expected,label):
    need(type(value) is dict and set(value)==set(expected),'exact '+label+' fields required')


def validate(value):
    keys(value,FIELDS,'plan');plan_document=copy.deepcopy(value)
    import stage18_demo_clock_policy_v3 as clock_policy
    clock_policy.verify_binding(plan_document['clock_policy'],plan_document['clock_policy_sha256'])
    need(plan_document['schema_version']==SCHEMA and plan_document['capacity_policy']=='TIGHT_EXACT_COUNTS_V1','fixed demo method required')
    need(type(plan_document['measured_budget_sha256']) is str and re.fullmatch('[0-9a-f]{64}',plan_document['measured_budget_sha256']),
         'bound measured-component budget required')
    keys(plan_document['allowances_ns'],STAGES,'complete cumulative budget')
    for label,fields in GROUPS.items():keys(plan_document[label],fields.split(),label)
    for group in ('allowances_ns',*GROUPS):
        for label,item in plan_document[group].items():
            if group=='identity':need(type(item) is str and 0<len(item.encode())<=256,'bounded identity required')
            elif label!='cpus':uint(item,group+'.'+label)
    for label in ('startup_ns','raw_maximum_array_bytes'):uint(plan_document[label],label)
    need(sum(plan_document['allowances_ns'].values())<=CAP_NS,'complete budget exceeds four-day cap')
    need(plan_document['allowances_ns']['preflight']<=600*NS,'bounded original preflight required')
    cpus=plan_document['source_pool']['cpus']
    need(type(cpus) is list and 1<=len(cpus)<=16 and len(set(cpus))==len(cpus)
         and all(type(cpu) is int and 0<=cpu<=4095 for cpu in cpus),'bounded distinct source CPUs required')
    need(plan_document['declared_prestate']==[{'cpu':cpu,'value':0} for cpu in (0,1,8)],'prospective H0 words required; not observations')
    import stage18_demo_operator_v1 as operator
    import stage18_demo_joined_workspace_v1 as workspace
    import stage18_archive_final_capture_v1 as final
    import stage18_control_reader_v1 as reader
    import stage18_pilot_store_v1 as store
    deadline=time.monotonic_ns()+CAP_NS
    operator.SourceLimits(**plan_document['source_limits']).check()
    pool=dict(plan_document['source_pool']);pool.pop('cpus');operator.pool.Limits(**pool,deadline_ns=deadline).check()
    workspace.Limits(**plan_document['workspace_limits'],deadline_ns=deadline).check()
    final.Limits(**plan_document['final_limits'],deadline_ns=deadline).check()
    reader.Limits(**plan_document['reader_limits'],deadline_ns=deadline)
    store.Limits(**plan_document['store_limits'],deadline_ns=deadline).check()
    from jsonschema import Draft202012Validator
    schema=json.loads((Path(__file__).resolve().parents[1]/'config/schemas/stage18-demo-native-worker-entry-v1.schema.json').read_bytes())
    for label,definition in (('native_budgets','budgets'),('sink_limits','sink_limits')):
        part=dict(schema);part.pop('oneOf',None);part['$ref']='#/$defs/'+definition
        data=plan_document[label] if label=='native_budgets' else dict(plan_document[label],deadline_monotonic_ns=deadline)
        need(next(Draft202012Validator(part).iter_errors(data),None) is None,'strict '+label+' schema differs')
    native_budgets=plan_document['native_budgets'];runtime_limits=plan_document['runtime'];allowances=plan_document['allowances_ns'];finalization_limits=plan_document['finalization']
    analysis=plan_document['analysis'];retention=plan_document['retention_limits']
    need(native_budgets['checkpoint_bytes']==analysis['maximum_checkpoint_bytes'],
         'native and analysis checkpoint caps differ')
    need(analysis['maximum_checkpoint_bytes']<=min(analysis['maximum_metadata_bytes'],analysis['maximum_original_bytes']),
         'checkpoint exceeds analysis metadata or original byte budget')
    need(analysis['maximum_metadata_bytes']<=retention['maximum_metadata_bytes']
         and analysis['maximum_metadata_nodes']<=retention['maximum_metadata_nodes'],
         'retention cannot cover analysis metadata')
    need(native_budgets['worker_output_bytes']>=native_budgets['publication']['total_output_bytes']+native_budgets['checkpoint_bytes'],
         'native publication plus checkpoint reserve omitted')
    runtime=native_budgets['setup_ns']+4*(60*NS+runtime_limits['plot_control_ns'])+runtime_limits['native_exit_ns']+360*sum(
        native_budgets[key] for key in ('source_loading_ns','worker_ns','checkpoint_ns','feedback_ns'))
    need(allowances['collection']>=plan_document['startup_ns']+runtime,'collection omits original startup or complete native work')
    need(native_budgets['worker_ns']>=66*NS and runtime_limits['native_exit_ns']>=native_budgets['finalization_ns'],'warmup/measurement/drain or native exit omitted')
    need(allowances['finalization']>=finalization_limits['setup_ns']+360*finalization_limits['per_capture_ns']+finalization_limits['finish_ns'],'complete finalization omitted')
    need(allowances['external_exit_publication']>=runtime_limits['external_exit_ns'],'external controller exit omitted')
    need(allowances['child_platform_cleanup']+allowances['collection_sealing']>=280*NS,'mandatory restoration reserve omitted')
    need(plan_document['source_limits']['maximum_pair_loading_ns']>=max(finalization_limits['per_capture_ns'],sum(
        native_budgets[key] for key in ('worker_ns','checkpoint_ns','feedback_ns'))),
         'source-pair lifetime shorter than admitted analysis')
    need(finalization_limits['maximum_total_frame_bytes']>=360*finalization_limits['maximum_frame_bytes']
         and finalization_limits['maximum_frame_bytes']<=plan_document['final_limits']['maximum_metadata_bytes'],'complete final frames omitted')
    record=native_budgets['attempt_bytes']+native_budgets['capture_record_bytes']+native_budgets['worker_output_bytes']+native_budgets['feedback_receipt_bytes']
    need(native_budgets['total_output_bytes']>=360*record+native_budgets['ledger_bytes'],'whole native output ceiling omitted')
    need(plan_document['sink_limits']['total_bytes']>=native_budgets['total_output_bytes']+NATIVE_ENTRY_BYTES
         and plan_document['sink_limits']['maximum_artifact_bytes']>=max(native_budgets['worker_output_bytes'],native_budgets['ledger_bytes']),
         'bounded native sink cannot hold admitted output')
    need(plan_document['store_limits']['quota_bytes']==5_000_000_000_000,'approved stand archive quota differs')
    need(plan_document['reader_limits']['input_bytes']>=native_budgets['publication']['encoded_control_bytes']
         and plan_document['final_limits']['maximum_control_bytes']>=native_budgets['publication']['encoded_control_bytes'],
         'control reconstruction ceiling omitted')
    need(plan_document['reader_limits']['page_arrays']>=108 and plan_document['reader_limits']['resident_nodes']>=32_000_000,
         'measured complete control reader resources omitted')
    need(plan_document['retention_limits']['metadata_quota_bytes']>=360*(plan_document['retention_limits']['maximum_metadata_bytes']+8192)+1024**2,
         'whole-family append-only feedback quota omitted')
    need(plan_document['raw_maximum_array_bytes']<=256*GIB,'native packed-copy allowance exceeds implementation bound')
    resources=plan_document['process_limits']
    need(resources['address_space_bytes']>=32*GIB and resources['locked_memory_bytes']>=8*GIB
         and resources['descriptor_limit']>=max(plan_document['workspace_limits']['maximum_fd_entries'],plan_document['final_limits']['maximum_fd_entries']),
         'native/control mappings or descriptor resources omitted')
    need(resources['service_memory_bytes']>=128*GIB
         and resources['memory_available_bytes']>=resources['service_memory_bytes']+48*GIB,
         'whole concurrent working-set and recovery/OS allowance omitted')
    need(resources['filesystem_free_bytes']>=5_000_000_000_000+(512+256+16)*GIB,'archive/workspace/scratch/reserve omitted')
    need(resources['filesystem_free_inodes']>=plan_document['store_limits']['max_files']+plan_document['sink_limits']['maximum_files'],
         'whole filesystem inode requirement omitted')
    need(plan_document['authorization']['issued_at_epoch_seconds']<plan_document['authorization']['expires_at_epoch_seconds'],
         'fixed original authorization interval required')
    return plan_document


def _bound_file(path,maximum,deadline):
    need(time.monotonic_ns()<deadline,'original evidence deadline expired')
    descriptor=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        before=os.fstat(descriptor)
        need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and 0<before.st_size<=maximum,
             'bounded regular evidence file required')
        chunks=[];size=0
        while True:
            need(time.monotonic_ns()<deadline,'original evidence deadline expired')
            block=os.read(descriptor,min(1024**2,maximum+1-size))
            if not block:break
            size+=len(block);need(size<=maximum,'evidence extent changed');chunks.append(block)
        after=os.fstat(descriptor)
        identity=lambda info:(info.st_dev,info.st_ino,info.st_mode,info.st_uid,info.st_gid,info.st_nlink,
                              info.st_size,info.st_mtime_ns,info.st_ctime_ns)
        need(identity(before)==identity(after)==identity(path.stat(follow_symlinks=False)) and size==before.st_size,
             'original evidence changed while reading')
        return b''.join(chunks)
    finally:os.close(descriptor)


def verify_evidence(value,root,deadline):
    plan_document=validate(value);root=Path(root)
    file=root/'config/stage18/candidates/demo360-restart13-20261205/measured-budget.json'
    raw=_bound_file(file,8*1024**2,deadline)
    need(hashlib.sha256(raw).hexdigest()==plan_document['measured_budget_sha256'],'measured budget bytes differ')
    evidence=json.loads(raw)
    need(evidence['schema_version']=='cpu-prefetch-stage18-demo-measured-component-allocation/1'
         and evidence['state']=='PROSPECTIVE_ENGINEERING_ALLOCATION_NOT_LAUNCH_ADMISSION',
         'engineering allocation record required, not saved execution authority')
    parameters={key:item for key,item in plan_document.items() if key!='measured_budget_sha256'}
    encoded=json.dumps(parameters,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
    need(evidence['plan_parameters_sha256']==hashlib.sha256(encoded).hexdigest(),'complete plan allocation differs')
    need(evidence['allowances_ns']==plan_document['allowances_ns'] and evidence['total_window_allocation_ns']==sum(plan_document['allowances_ns'].values())
         and evidence['total_service_allocation_ns']==evidence['total_window_allocation_ns']+1200*NS<=CAP_NS,
         'complete service allocation omits bounded authentication/preflight or exceeds cap')
    need(evidence['completion_time_guaranteed'] is False and evidence['scientific_measurements_authorized'] is False
         and evidence['compression_credit'] is False and evidence['measured_whole_lifecycle'] is False,
         'component proxies cannot establish stronger claims')
    files=evidence['files'];need(type(files) is list and 1<=len(files)<=64,'bounded measured input closure required')
    seen=set()
    for row in files:
        keys(row,('path','size_bytes','sha256'),'measured input')
        relative=Path(row['path']);need(not relative.is_absolute() and relative.as_posix()==row['path']
            and '..' not in relative.parts and row['path'].startswith('docs/evidence/stage18/')
            and row['path'] not in seen,'unique repository evidence locator required')
        seen.add(row['path']);data=_bound_file(root/relative,16*1024**2,deadline)
        need(len(data)==row['size_bytes'] and hashlib.sha256(data).hexdigest()==row['sha256'],
             'measured component bytes differ: '+row['path'])
    return evidence


def _read_uint(path):
    raw=path.read_bytes();need(0<len(raw)<=4096,'bounded resource readback required')
    text=raw.decode('ascii').strip();need(text.isdecimal(),'numeric actual resource required')
    return int(text)


def _limit(resource_id,minimum,label):
    soft,hard=resource.getrlimit(resource_id)
    need((soft==resource.RLIM_INFINITY or soft>=minimum)
         and (hard==resource.RLIM_INFINITY or hard>=minimum),'insufficient actual '+label)
    return dict(soft=soft,hard=hard)


def _cgroup_memory(required):
    raw=Path('/proc/self/cgroup').read_bytes();need(len(raw)<=65536,'bounded actual cgroup identity required')
    lines=raw.decode('ascii').splitlines()
    need(len(lines)==1 and lines[0].startswith('0::/'),'unified actual service cgroup required')
    relative=lines[0][3:];parts=Path(relative).parts
    need('..' not in parts and '.' not in parts,'canonical actual cgroup identity required')
    root=Path('/sys/fs/cgroup');current=root/relative.lstrip('/')
    need(current!=root and current.resolve(strict=True)==current,'non-root actual service cgroup required')
    observations=[]
    for path in (current,*current.parents):
        if not path.is_relative_to(root):break
        file=path/'memory.max'
        if path==root and not file.exists():continue
        raw=file.read_bytes();need(len(raw)<=4096,'bounded actual cgroup memory readback required')
        text=raw.decode('ascii').strip()
        need(text=='max' or text.isdecimal(),'actual cgroup memory limit differs')
        limit=None if text=='max' else int(text)
        if path==current:need(limit==required,'actual service memory ceiling differs from requested value')
        else:need(limit is None or limit>=required,'ancestor cgroup memory ceiling is insufficient')
        observations.append(dict(path=str(path),memory_max_bytes=limit))
    return observations


def observe_resources(value):
    plan_document=validate(value);requested=plan_document['process_limits']
    need(os.getresuid()==(0,0,0),'actual full root service required')
    affinity=os.sched_getaffinity(0);cpus=plan_document['source_pool']['cpus'];cores=[]
    for cpu in cpus:
        need(cpu in affinity,'requested source CPU is not in actual affinity')
        root=Path('/sys/devices/system/cpu')/('cpu'+str(cpu))/'topology'
        cores.append((_read_uint(root/'physical_package_id'),_read_uint(root/'core_id')))
    need(len(set(cores))==len(cores),'source pool must use distinct actual physical cores')
    page=os.sysconf('SC_PAGE_SIZE');need(page==4096,'actual base-page geometry differs')
    raw=Path('/proc/meminfo').read_bytes();need(len(raw)<=65536,'bounded actual memory readback required')
    memory={}
    for row in raw.decode('ascii').splitlines():
        parts=row.split()
        if parts[0] in ('MemTotal:','MemAvailable:'):
            need(len(parts)==3 and parts[1].isdecimal() and parts[2]=='kB','actual memory unit differs')
            memory[parts[0][:-1]]=int(parts[1])*1024
    need(set(memory)=={'MemTotal','MemAvailable'} and memory['MemAvailable']>=requested['memory_available_bytes'],
         'insufficient actual available physical memory')
    limits=dict(address_space=_limit(resource.RLIMIT_AS,requested['address_space_bytes'],'address space'),
        locked_memory=_limit(resource.RLIMIT_MEMLOCK,requested['locked_memory_bytes'],'locked memory'),
        descriptors=_limit(resource.RLIMIT_NOFILE,requested['descriptor_limit'],'descriptors'))
    cgroups=_cgroup_memory(requested['service_memory_bytes'])
    root=Path('/var/lib/cpu-prefetch-stage18');filesystem=os.statvfs(root)
    free=filesystem.f_bavail*filesystem.f_frsize
    need(free>=requested['filesystem_free_bytes'] and filesystem.f_favail>=requested['filesystem_free_inodes'],
         'insufficient actual filesystem space or inodes')
    return dict(observed_monotonic_ns=time.monotonic_ns(),page_bytes=page,source_cpus=cpus,
        physical_cores=[list(core) for core in cores],memory_bytes=memory,rlimits=limits,cgroup_memory=cgroups,
        filesystem=dict(available_bytes=free,available_inodes=filesystem.f_favail),
        requested_limits=copy.deepcopy(requested),performance_claim=False)
