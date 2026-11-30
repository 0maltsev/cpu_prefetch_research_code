"""Offline D430 integrity checks; never execute a worker or access the stand."""
import ast
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
PACKET=Path(__file__).resolve().parent
FLAGS='native_publisher_qualified native_layout_binding_verified physical_cleanup_verified checkpoint_deadline_verified operational_exit_verified whole_process_memory_qualified complete_runtime_qualified scientific_family_qualified retry_authorized storage_release_authorized execution_authority phase18_authority native_capture_worker_exit_verified release_authority'.split()


def sha(raw):return hashlib.sha256(raw).hexdigest()


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()


def read(name):return json.loads((PACKET/name).read_bytes())


def main():
    manifest=read('evidence-manifest.json');sources=read('source-bindings.json');docs=read('document-scope.json')
    assert manifest['base_revision']==sources['base_revision']=='9f8791f'
    assert len({r['path'] for r in manifest['files']})==len(manifest['files'])
    assert len(sources['preserved_files'])==135 and sources['deliberately_extended_components']==[]
    assert sources['new_native_source_changed'] is False
    assert sources['stage17_evidence_unchanged'] is sources['immutable_scientific_sources_unchanged'] is True
    for r in [*manifest['files'],*sources['preserved_files'],*docs['preexisting_documents']]:
        p=ROOT/r['path'];assert p.resolve().is_relative_to(ROOT)
        raw=p.read_bytes();assert len(raw)==r['size_bytes'] and sha(raw)==r['sha256'],r['path']
    assert read('before.json')['custody_handoff_module_absent_at_base'] is True
    for profile in ('final-normal','final-python-debug'):
        assert read(profile+'-completion.json')['exit_code']==0
        log=(PACKET/(profile+'.log')).read_text();assert 'Ran 19 tests' in log and log.endswith('OK\n')
        p=read(profile+'-proof.json');assert p['cases']==19
        assert p['data_kind']=='CONSTRUCTED_CAPTURE_WITH_REAL_OWNED_CUSTODY_WORKERS_AND_DURABLE_RECORDS'
        assert p['native_observations_constructed'] is p['expected_rates_substituted_for_software_only'] is True
        for k in ('native_capture_executed','source_generation_in_custody_workers','operational_window_started','execution_authority','phase18_authority'):assert p[k] is False,k
        assert p['research_measurements']==p['stand_commands']==0
        for name,gate in (('successful','UNRESOLVED'),('full','FAIL')):
            a=p['proofs'][name];live=a['result'];worker=a['worker'];cold=worker['custody_report']
            assert live['measurement_estimability_gate']==cold['measurement_estimability_gate']==gate
            assert live['owned_custody_worker_exit_observed'] is True and worker['worker_exit_verified'] is False
            assert worker['submitted_custody_metadata_durably_recorded'] is True
            assert worker['custody_report_sha256']==sha(canonical(cold))
            assert len(cold['originals'])==7 and len(cold['joined'])==2 and len(worker['readbacks'])==20
            for ref in [*cold['originals'].values(),cold['validation'],*cold['joined'].values()]:
                rows=[r for r in worker['readbacks'] if r['artifact_id']==ref['identity']['artifact_id']]
                assert len(rows)==2 and {r['backend'] for r in rows}=={'native','reference'}
                assert all(r['size_bytes']==ref['identity']['size_bytes'] and r['sha256']==ref['identity']['sha256'] for r in rows)
            ready=worker['ready'];assert ready['pid']==ready['session']==ready['process_group']==live['owned_worker_pid']
            assert ready['verified_cpus']==[ready['requested_cpu']]
            assert ready['verified_address_space_bytes']==[ready['requested_address_space_bytes']]*2
            assert ready['verified_cpu_seconds']==[ready['requested_cpu_seconds']]*2
            for k in FLAGS:assert live[k] is worker[k] is False,k
        a=p['proofs']['successful'];scope=a['scope'];parent=a['parent'];live=a['result'];worker=a['worker'];inspection=a['inspection']
        assert parent['observed_child_wait_status']==parent['observed_child_exit_code']==0
        assert parent['owned_custody_worker_exit_observed'] is parent['worker_receipt_hash_verified'] is True
        assert parent['parent_worker_exit_verified'] is False
        assert inspection['recorded_handoff_consistency_verified'] is True and inspection['live_worker_exit_observed'] is False
        assert scope['nonce']==worker['nonce']==parent['nonce']
        assert scope['binding']==worker['binding']==parent['binding']
        assert scope['parent_pid']==worker['ready']['parent_pid']
        assert parent['ready']==worker['ready']
        for name,record in (('scope',scope),('worker_receipt',worker),('parent_completion',parent)):
            ref=live[name];raw=canonical(record)
            assert len(raw)==ref['size_bytes'] and sha(raw)==ref['sha256']
        assert worker['scope_sha256']==live['scope']['sha256']
        assert parent['scope']==live['scope'] and parent['worker_receipt']==live['worker_receipt']
        for k in FLAGS:assert scope[k] is parent[k] is inspection[k] is False,k
        failed=p['proofs']['nonzero_after_receipt'];assert failed['parent_completion_absent'] is failed['worker_receipt_retained'] is True
        for failed in (failed['audit'],p['proofs']['entry_exception']):
            assert failed['status']=='FAILED_NO_HANDOFF' and failed['owned_worker_unreaped'] is False
            assert failed['owned_worker_pid']>0 and failed['all_partial_evidence_must_be_retained'] is True
            for k in FLAGS:assert failed[k] is False,k
    assert read('compatibility-completion.json')['exit_code']==0
    assert '100% tests passed, 0 tests failed out of 2' in (PACKET/'compatibility.log').read_text()
    assert read('final-repository-checks-completion.json')['exit_code']==0
    assert '483 implementation Draft 2020-12 schemas' in (PACKET/'final-repository-checks.log').read_text()
    assert read('python-debug-completion.json')['exit_code']==1
    assert 'AssertionError: 9 != 10' in (PACKET/'python-debug.log').read_text()
    assert docs['baseline_revision']=='9f8791f' and docs['preexisting_missing_links']==17 and docs['global_exit_code']==1
    assert len(docs['preexisting_documents'])==8 and len(docs['changed_documents'])==6 and not docs['changed_document_link_failures']
    v=read('verification.json');assert all(c['exit_code']==0 for c in v['final_checks'])
    assert v['compatibility_case_counts']==[13,12] and v['new_cases_per_allocator']==19 and v['output_schema_mutants_rejected']==5
    assert v['python_debug_environment']==dict(PYTHONMALLOC='debug',PYTHONDEVMODE='1')
    assert v['independent_agent_review_performed'] is v['new_native_source_changed'] is v['new_native_sanitizer_claim'] is False
    assert not v['review']['unresolved_implementation_findings']
    tree=ast.parse((ROOT/'tests/test_stage18_custody_handoff_v1.py').read_bytes())
    assert sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in ast.walk(tree))==19
    for name in ('README.md','STATUS.md','PLAN.md'):
        assert (ROOT/name).read_text().split('\n\n')[1].startswith('**STAGE18 OWNED CUSTODY HANDOFF — D430')
    print(json.dumps(dict(status='PASS',bound_files=len(manifest['files']),preserved_files=135,
        new_cases_per_allocator=19,compatibility_suites=2,owned_worker_readbacks_per_capture=20,
        research_measurements=0,stand_commands=0,execution_authority=False,operational_window_started=False),sort_keys=True))


if __name__=='__main__':main()
