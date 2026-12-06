"""Stage18 cold allocation qualification using immutable retained S180 records.

Private plans remain caller-owned; only layout/accounting reports leave this
adapter. This is not a Stage18 scientific-window parser or an execution plan.
"""
import copy
from dataclasses import dataclass
import hashlib
import stage18_native_memory_v1 as memory
import stage17_s180_plan_prepare_v1 as native

Error=memory.Error
need=memory.need
SCHEMA='cpu-prefetch-stage18-retained-layout-comparison/1'


@dataclass(frozen=True)
class Replay:
    reference_raw:bytes
    baseline_raw:bytes
    candidate_raw:bytes


def prepare(reference_raw,*,expected_size,expected_sha256):
    need(type(reference_raw) is bytes and 0<len(reference_raw)<=4*1024**2,'bounded original reference bytes required')
    need(type(expected_size) is int and len(reference_raw)==expected_size,'reference extent differs')
    native.archive.sha(expected_sha256,'reference SHA256')
    need(hashlib.sha256(reference_raw).hexdigest()==expected_sha256,'reference SHA256 differs')
    reference=native.archive.parse_json(reference_raw)
    need(reference.get('schema_version')==native.PLAN,'retained S180 collection-reference schema required')
    need(type(reference.get('captures')) is list and len(reference['captures'])==180,'complete reference matrix required')
    baseline=copy.deepcopy(reference);baseline['schema_version']=native.SIZING
    baseline['source_count_basis']='EXACT_DECLARED_COUNTS'
    for entry in baseline['captures']:
        need(type(entry.get('expected_layout')) is dict,'original expected layout required')
        del entry['expected_layout']
    native.source_groups(baseline)
    rows={r['execution_ordinal']:r for r in reference['blueprint']['captures']}
    need(set(rows)==set(range(180)),'complete reference execution order required')
    candidate=copy.deepcopy(baseline)
    for i,entry in enumerate(candidate['captures']):
        need(entry['execution_ordinal']==i,'reference order differs')
        row=rows[i]
        exact=memory.exact_capacity_candidate(resources=entry['resources'],phases=entry['phases'],
            run_ids=[row['warmup_run_id'],row['run_id']],count_basis='EXACT_DECLARED_COUNTS')
        entry['resources']=exact['resources_candidate'];entry['phases']=exact['phases_candidate']
    native.source_groups(candidate)
    return Replay(reference_raw,native.archive.canonical(baseline),native.archive.canonical(candidate))


def compare(replay,before,after):
    need(type(replay) is Replay,'prepared replay required')
    # Revalidate even manually constructed Replay values; no mutable plan aliases.
    fresh=prepare(replay.reference_raw,expected_size=len(replay.reference_raw),expected_sha256=hashlib.sha256(replay.reference_raw).hexdigest())
    need(fresh.baseline_raw==replay.baseline_raw and fresh.candidate_raw==replay.candidate_raw,'prepared replay bytes changed')
    reference=native.archive.parse_json(replay.reference_raw)
    baseline=native.archive.parse_json(replay.baseline_raw);candidate=native.archive.parse_json(replay.candidate_raw)
    for report,document in ((before,baseline),(after,candidate)):
        need(report.get('schema_version')==native.REPORT and report.get('sizing_plan_sha256')==native.sha(document),'native report/input binding differs')
        need(report.get('source_revision')==reference['source_revision'],'native source revision differs')
        native.archive.sha(report.get('binary_sha256'),'native image SHA256')
        need(all(report.get(k) is False for k in ('session_admission_performed','execution_authority','phase18_authority')),'native report grants authority')
        need(report.get('source_count_basis')=='EXACT_DECLARED_COUNTS' and report.get('geometry_status')=='REQUESTED_NOT_VERIFIED'
             and report.get('source_status')=='DECLARED_COUNTS_ONLY_ORIGINAL_BYTES_NOT_CHECKED','native scope differs')
        need(type(report.get('captures')) is list and len(report['captures'])==180 and type(report.get('contexts')) is list and len(report['contexts'])==6,'complete native layouts required')
    need(before['binary_sha256']==after['binary_sha256'] and before.get('source_dirty') is after.get('source_dirty'),'native images differ')
    need(type(before.get('source_dirty')) is bool,'native cleanliness status missing')
    need(before['contexts']==after['contexts'],'shared contexts changed')
    shared=0
    for i,context in enumerate(before['contexts']):
        need(type(context['context_ordinal']) is int and context['context_ordinal']==i,'shared context order differs')
        shared=memory.add(shared,memory.integer(context['records_bytes'],'shared records',1),memory.integer(context['queues_bytes'],'shared queues',1))
    rows={r['execution_ordinal']:r for r in reference['blueprint']['captures']};comparisons=[]
    for i,(b,a,original,changed) in enumerate(zip(before['captures'],after['captures'],reference['captures'],candidate['captures'],strict=True)):
        need(type(b['execution_ordinal']) is int and type(a['execution_ordinal']) is int and b['execution_ordinal']==a['execution_ordinal']==i,'native capture order differs')
        need(type(b['cell_ordinal']) is int and type(a['cell_ordinal']) is int and b['cell_ordinal']==a['cell_ordinal']==original['cell_ordinal']==rows[i]['cell_ordinal'],'native cell identity differs')
        old,new=b['expected_layout'],a['expected_layout']
        need(old==original['expected_layout'],'baseline does not reproduce retained native layout')
        need(len(old['region_bytes'])==len(new['region_bytes'])==9,'nine native regions required')
        page=rows[i]['requested_geometry']['base_page_bytes']
        for layout in (old,new):
            for size in [*layout['region_bytes'],layout['monitor_bytes']]:
                memory.integer(size,'whole-page mapping',1);need(size%page==0,'unaligned native mapping')
            need(layout['total_mapping_bytes']==memory.add(*layout['region_bytes'],layout['monitor_bytes'],3*page),'native total omits mappings or guards')
            need(layout['core_bytes']==layout['region_bytes'][5],'native core extent differs')
            need([layout['workers'][k] for k in ('records_bytes','producer_bytes','consumer_bytes')]==layout['region_bytes'][:3],'native worker extents differ')
        for region in (0,3,4,5,6,7,8):need(old['region_bytes'][region]==new['region_bytes'][region],'non-raw region changed')
        need(new['monitor_bytes']<=old['monitor_bytes'] and new['total_mapping_bytes']<=old['total_mapping_bytes'],'candidate mapping grew')
        need(old['workers']['schedule_offsets']==new['workers']['schedule_offsets'],'source schedule layout changed')
        old_raw=new_raw=0
        for j,phase in enumerate(changed['phases']):
            n=phase['offered_count'];cap=max(1,n)
            need(phase['producer_attempt_limit']==cap and changed['resources']['phase_capacity'][j]==dict(producer_primary_rows=cap,consumer_primary_rows=cap),'candidate row-bound pairing differs')
            _,pw,cw,_=native.archive.row_layout(rows[i]['warmup_run_id' if j==0 else 'run_id'])
            for layout,entry in ((old,original),(new,changed)):
                raw=layout['workers']['phases'][j]['raw'];limits=entry['resources']['phase_capacity'][j]
                need(raw==dict(producer_bytes=limits['producer_primary_rows']*pw,consumer_bytes=limits['consumer_primary_rows']*cw),'native raw extents do not match run identity/count')
            old_raw=memory.add(old_raw,*old['workers']['phases'][j]['raw'].values());new_raw=memory.add(new_raw,cap*(pw+cw))
        comparisons.append(dict(execution_ordinal=i,cell_ordinal=original['cell_ordinal'],placement=rows[i]['placement'],working_set_class=rows[i]['working_set_class'],load_level=rows[i]['load_level'],package=rows[i]['package'],
            offered_counts=[p['offered_count'] for p in original['phases']],baseline_layout=old,candidate_layout=new,
            raw_capacity_saving_bytes=old_raw-new_raw,mapping_saving_bytes=old['total_mapping_bytes']-new['total_mapping_bytes']))
    groups,order=native.source_groups(baseline)
    pages={row['requested_geometry']['base_page_bytes'] for row in rows.values()}
    need(len(pages)==1,'retained uniform source-page geometry required');page=pages.pop()
    source_vectors=source_pages=vector_peak=0
    for key in order:
        for phase in groups[key]:
            amount=phase['offered_count']*8
            vector_peak=max(vector_peak,memory.add(source_vectors,2*amount))
            source_vectors=memory.add(source_vectors,amount)
            source_pages=memory.add(source_pages,(amount+page-1)//page*page)
    private=lambda key:max(r[key]['total_mapping_bytes']-sum(r[key]['region_bytes'][7:]) for r in comparisons)
    return dict(schema_version=SCHEMA,status='PASSED',reference_plan_sha256=hashlib.sha256(replay.reference_raw).hexdigest(),baseline_sizing_sha256=native.sha(baseline),candidate_sizing_sha256=native.sha(candidate),
        native_binary_sha256=before['binary_sha256'],native_source_revision=before['source_revision'],native_source_dirty=before['source_dirty'],verified_layout_pairs=180,persistent_family_mapping_bytes=shared,
        historical_retained_source_vector_bytes=source_vectors,historical_source_vector_growth_peak_bytes=vector_peak,historical_sealed_source_page_bytes=source_pages,
        historical_declared_native_memory_bytes=reference['budget']['memory_bytes'],
        baseline_peak_family_mapping_bytes=shared+private('baseline_layout'),candidate_peak_family_mapping_bytes=shared+private('candidate_layout'),
        summed_raw_capacity_saving_bytes=sum(r['raw_capacity_saving_bytes'] for r in comparisons),summed_mapping_saving_bytes=sum(r['mapping_saving_bytes'] for r in comparisons),captures=comparisons,
        baseline_reproduces_all_retained_layouts=True,source_payloads_verified=False,hardware_state_verified=False,stage18_horizons_selected=False,writer_allocator_rss_certified=False,
        whole_resource_profile_qualified=False,execution_authority=False,phase18_authority=False)


def evaluate(replay,*,worker,deadline_ns):
    before=native.native_layouts(native.archive.parse_json(replay.baseline_raw),worker=worker,deadline_ns=deadline_ns)
    after=native.native_layouts(native.archive.parse_json(replay.candidate_raw),worker=worker,deadline_ns=deadline_ns)
    return compare(replay,before,after)
