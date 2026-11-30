"""Offline D434 integrity; no clock qualification, mapping, worker or stand call."""
import hashlib
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(name):return json.loads((PACKET/name).read_bytes())


def result(name):return read(name+'-result.json')


def proof(name):
    found=[]
    for line in (PACKET/(name+'.log')).read_text().splitlines():
        match=re.fullmatch(r'\d+: (\{.*\})',line)
        if match:
            record=json.loads(match[1])
            if record.get('data_kind')=='REAL_SHARED_MAPPINGS_AND_SEALED_TWO_EVENT_SOURCES_WITH_SCRIPTED_WORKERS':found.append(record)
    assert len(found)==1,(name,len(found));return found[0]


def main():
    manifest=read('evidence-manifest.json');sources=read('source-bindings.json');docs=read('document-scope.json');v=read('verification.json')
    assert manifest['base_revision']==sources['base_revision']==v['base_revision']=='b0d8d44'
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert len(sources['preserved_files'])==161 and len(sources['deliberately_extended_existing_components'])==4
    assert sources['immutable_scientific_sources_unchanged'] is sources['stage17_evidence_unchanged'] is sources['timing_primitive_implementation_unchanged'] is sources['d433_proposal_and_selection_unchanged'] is True
    for row in [*manifest['files'],*sources['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    for row in sources['deliberately_extended_existing_components']:
        assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['current_sha256']
    assert read('before.json')['owner_boundary_clock_records_absent_at_base'] is True
    assert result('initial-build')['exit_code']!=0 and result('second-build')['exit_code']!=0
    assert result('static-analysis')['exit_code']!=0 and result('final-static-analysis')['exit_code']==0
    for variant in ('normal','sanitizer'):
        name='final-'+variant+'-tests';assert result(name)['exit_code']==0
        log=(PACKET/(name+'.log')).read_text();assert '[  PASSED  ] 19 tests.' in log and '100% tests passed, 0 tests failed out of 1' in log
        p=proof(name);assert p['native_cases']==19 and p['captures_in_complete_script']==1440
        assert p['raw_boundary_clock_observations_per_full_matrix']==3072 and p['raw_clock_fault_cases']==6
        for k in ('constructed_original_source_payloads_loaded','exact_native_definitions_checked','memory_placement_observations_constructed','worker_successes_scripted','real_worker_failed_checkpoint_exercised'):assert p[k] is True,k
        for k in ('accepted_generation_verified','native_capture_envelope_executed','durable_archive_custody_verified','physical_restoration_verified','whole_process_memory_qualified','operational_window_started','execution_authority','phase18_authority'):assert p[k] is False,k
        assert p['research_measurements']==p['stand_commands']==0
        image=v['native_images'][variant];assert image['sha256']==p['native_image_sha256']
        if variant=='sanitizer':assert image['asan_instrumentation_present'] is image['ubsan_instrumentation_present'] is True
        name=variant+'-tests';assert result(name)['exit_code']==0
        log=(PACKET/(name+'.log')).read_text();assert '100% tests passed, 0 tests failed out of 17' in log
        assert 'TEST_LINKED_WORKER_AND_ORIGINAL_CHECKPOINT_ONLY' in log and log.count('[  PASSED  ] 1 test.')==15
    assert result('final-repository-checks')['exit_code']==0
    assert '483 implementation Draft 2020-12 schemas' in (PACKET/'final-repository-checks.log').read_text()
    assert v['owner_cases_per_mode']==19 and v['clock_fault_cases']==6
    assert v['worker_compatibility_cases_per_mode']==10 and v['capture_compatibility_cases_per_mode']==5
    assert v['compatibility_registered_checks_per_mode']==17 and v['raw_boundary_samples_in_full_script']==3072
    assert v['new_native_source_changed'] is v['asan_ubsan_qualification_performed'] is True
    assert v['independent_agent_review_performed'] is v['physical_clock_or_capture_qualification_performed'] is False
    assert v['research_measurements']==v['stand_commands']==0 and v['operational_window_started'] is False
    assert not v['review']['unresolved_implementation_findings'] and all(c['exit_code']==0 for c in v['accepted_checks'])
    assert v['sanitizer_environment']==dict(ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    assert v['d433_selected_profile'] is None
    proposal=(ROOT/'config/stage18/proposals/d433-recovery-order-v1.json').read_bytes()
    assert hashlib.sha256(proposal).hexdigest()=='f84fa7356ae8e73dd851602b028f3e829161966e6218bc15d928a7e589052fd8'
    d433=json.loads(proposal);assert d433['selected_profile'] is None and d433['owner_approved'] is False
    assert docs['baseline_revision']=='b0d8d44' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    source=(ROOT/'tests/stage18_pilot_contexts_test.cpp').read_text();assert len(re.findall(r'^TEST_F\(ContextTest,',source,re.M))==19
    for name in ('README.md','STATUS.md','PLAN.md'):
        assert (ROOT/name).read_text().split('\n\n')[1].startswith('**STAGE18 RAW LIFETIME BOUNDARIES — D434')
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=161,extended_components=4,
        owner_cases_per_mode=19,worker_compatibility_cases_per_mode=10,capture_compatibility_cases_per_mode=5,
        raw_boundary_samples=3072,d433_selected_profile=None,research_measurements=0,stand_commands=0,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
