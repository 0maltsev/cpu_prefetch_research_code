"""Offline D432 integrity verification; no mapping, worker or stand operation."""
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
    assert manifest['base_revision']==sources['base_revision']==v['base_revision']=='a283f25'
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert len(sources['preserved_files'])==148 and not sources['existing_production_components_modified']
    assert sources['immutable_scientific_sources_unchanged'] is sources['stage17_evidence_unchanged'] is True
    for row in [*manifest['files'],*sources['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert read('before.json')['shared_context_owner_absent_at_base'] is True
    assert result('initial-build')['exit_code']!=0 and result('static-analysis')['exit_code']!=0
    assert result('final-static-analysis')['exit_code']==0
    for variant in ('normal','sanitizer'):
        name='final-'+variant+'-tests';assert result(name)['exit_code']==0
        log=(PACKET/(name+'.log')).read_text();assert '[  PASSED  ] 13 tests.' in log and '100% tests passed, 0 tests failed out of 1' in log
        p=proof(name);assert p['native_cases']==13 and p['captures_in_complete_script']==1440 and p['plots_in_complete_script']==16
        for k in ('constructed_original_source_payloads_loaded','exact_native_definitions_checked','memory_placement_observations_constructed','worker_successes_scripted','real_worker_failed_checkpoint_exercised'):assert p[k] is True,k
        for k in ('accepted_generation_verified','native_capture_envelope_executed','durable_archive_custody_verified','physical_restoration_verified','whole_process_memory_qualified','operational_window_started','execution_authority','phase18_authority'):assert p[k] is False,k
        assert p['research_measurements']==p['stand_commands']==0
        image=v['native_images'][variant];assert image['sha256']==p['native_image_sha256']
        if variant=='sanitizer':assert image['asan_instrumentation_present'] is image['ubsan_instrumentation_present'] is True
        name=variant+'-tests';assert result(name)['exit_code']==0
        log=(PACKET/(name+'.log')).read_text();assert '100% tests passed, 0 tests failed out of 7' in log
        assert 'TEST_LINKED_WORKER_AND_ORIGINAL_CHECKPOINT_ONLY' in log
        assert log.count('[  PASSED  ] 1 test.')==5
        name='worker-native-'+variant;assert result(name)['exit_code']==0
        assert '100% tests passed, 0 tests failed out of 10' in (PACKET/(name+'.log')).read_text()
    assert result('repository-checks')['exit_code']==0
    assert '483 implementation Draft 2020-12 schemas' in (PACKET/'repository-checks.log').read_text()
    assert v['owner_cases_per_mode']==13 and v['worker_compatibility_cases_per_mode']==10 and v['capture_compatibility_cases_per_mode']==5
    assert v['compatibility_registered_checks_per_mode']==17
    assert v['new_native_source_changed'] is v['asan_ubsan_qualification_performed'] is True
    assert v['independent_agent_review_performed'] is v['physical_hardware_qualification_performed'] is False
    assert v['research_measurements']==v['stand_commands']==0 and v['operational_window_started'] is False
    assert not v['review']['unresolved_implementation_findings'] and all(c['exit_code']==0 for c in v['accepted_checks'])
    assert v['sanitizer_environment']==dict(ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    assert docs['baseline_revision']=='a283f25' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    source=(ROOT/'tests/stage18_pilot_contexts_test.cpp').read_text();assert len(re.findall(r'^TEST_F\(ContextTest,',source,re.M))==13
    for name in ('README.md','STATUS.md','PLAN.md'):
        assert (ROOT/name).read_text().split('\n\n')[1].startswith('**STAGE18 OWNED SHARED CONTEXTS — D432')
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=148,
        owner_cases_per_mode=13,worker_compatibility_cases_per_mode=10,capture_compatibility_cases_per_mode=5,
        research_measurements=0,stand_commands=0,physical_hardware_qualification=False,
        operational_window_started=False,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
