"""Offline D431 packet integrity; never open hardware, fork or run measurements."""
import hashlib
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent


def read(name):return json.loads((PACKET/name).read_bytes())


def result(name):return read(name+'-result.json')


def proof(name,kind):
    found=[]
    for line in (PACKET/(name+'.log')).read_text().splitlines():
        match=re.fullmatch(r'\d+: (\{.*\})',line)
        if match:
            record=json.loads(match[1])
            if record.get('data_kind')==kind:found.append(record)
    assert len(found)==1,(name,len(found))
    return found[0]


def main():
    manifest=read('evidence-manifest.json');sources=read('source-bindings.json');docs=read('document-scope.json');v=read('verification.json')
    assert manifest['base_revision']==sources['base_revision']==v['base_revision']=='4d4004c'
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert len(sources['preserved_files'])==143 and not sources['existing_production_components_modified']
    assert sources['immutable_scientific_sources_unchanged'] is sources['stage17_evidence_unchanged'] is True
    for row in [*manifest['files'],*sources['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
    assert read('before.json')['hardware_adapter_absent_at_base'] is True
    assert result('initial-build')['exit_code']!=0
    assert result('h0-gap-reproduction')['exit_code']==1
    gap=(PACKET/'h0-gap-reproduction.log').read_text()
    assert 'Actual: true' in gap and 'Expected: false' in gap and '[  FAILED  ] HardwareTest.DisabledH0BaselineRejectsBeforeHardwareIO' in gap
    assert result('sanitizer-tests')['exit_code']!=0
    assert 'timed out after 90 seconds' in (PACKET/'sanitizer-tests.log').read_text()
    assert result('static-analysis')['exit_code']!=0 and result('final-static-analysis')['exit_code']==0
    for variant in ('normal','sanitizer'):
        name='final-'+variant+'19-tests';assert result(name)['exit_code']==0
        log=(PACKET/(name+'.log')).read_text();assert '[  PASSED  ] 19 tests.' in log and '100% tests passed, 0 tests failed out of 1' in log
        p=proof(name,'FIXED_LINUX_HARDWARE_ADAPTER_WITH_LINK_WRAPPED_CPUID_AND_MSR_IO')
        assert p['native_cases']==19 and p['native_definitions_bound']==1440 and p['plots_in_complete_script']==16
        assert p['syscalls_link_wrapped'] is p['hardware_observations_constructed'] is p['exact_native_definitions_checked'] is True
        for k in ('accepted_generation_verified','original_source_payloads_loaded','native_capture_envelope_executed','durable_archive_custody_verified','physical_restoration_verified','whole_process_memory_qualified','operational_window_started','execution_authority','phase18_authority'):assert p[k] is False,k
        assert p['research_measurements']==p['stand_commands']==0
        image=v['native_images'][variant];assert image['sha256']==p['native_image_sha256']
        if variant=='sanitizer':assert image['asan_instrumentation_present'] is image['ubsan_instrumentation_present'] is True
        name='reviewed-'+variant+'-tests';assert result(name)['exit_code']==0
        p=proof(name,'SCRIPTED_NATIVE_SESSION_CONTROL_FLOW_ONLY');assert p['native_cases']==17
        assert p['research_measurements']==p['stand_commands']==0 and p['execution_authority'] is False
        name='platform-'+variant;assert result(name)['exit_code']==0
        assert '100% tests passed, 0 tests failed out of 5' in (PACKET/(name+'.log')).read_text()
    assert result('final-repository-checks')['exit_code']==0
    assert '483 implementation Draft 2020-12 schemas' in (PACKET/'final-repository-checks.log').read_text()
    assert v['adapter_cases_per_mode']==19 and v['controller_cases_per_mode']==17 and v['platform_cases_per_mode']==5
    assert v['new_native_source_changed'] is v['asan_ubsan_qualification_performed'] is True
    assert v['independent_agent_review_performed'] is v['physical_hardware_qualification_performed'] is False
    assert v['research_measurements']==v['stand_commands']==0 and v['operational_window_started'] is False
    assert not v['review']['unresolved_implementation_findings']
    assert all(c['exit_code']==0 for c in v['accepted_checks'])
    assert v['sanitizer_environment']==dict(ASAN_OPTIONS='detect_leaks=0:halt_on_error=1',UBSAN_OPTIONS='halt_on_error=1:print_stacktrace=1')
    assert docs['baseline_revision']=='4d4004c' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    source=(ROOT/'tests/stage18_pilot_hardware_test.cpp').read_text();assert len(re.findall(r'^TEST_F\(HardwareTest,',source,re.M))==19
    for name in ('README.md','STATUS.md','PLAN.md'):
        assert (ROOT/name).read_text().split('\n\n')[1].startswith('**STAGE18 FIXED HARDWARE ADAPTER — D431')
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=143,
        adapter_cases_per_mode=19,controller_cases_per_mode=17,platform_cases_per_mode=5,
        research_measurements=0,stand_commands=0,physical_hardware_qualification=False,
        operational_window_started=False,execution_authority=False),sort_keys=True))


if __name__=='__main__':main()
