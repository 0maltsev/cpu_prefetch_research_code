"""Recompute complete-source proof aggregates; no data or run admission."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


b = read(PACKET/'source-bindings.json')
for name, digest in b['sources'].items():
    assert sha(ROOT/'tools'/(name+'.py')) == digest
for name, digest in b['input_bindings'].items():
    assert sha(ROOT/name) == digest
assert sha(ROOT/'tools/stage18_byteplanes_v1.py') == b['byteplane_python_sha256']
assert sha(ROOT/'tools/stage18_zigzag_byteplanes_native_v1.cpp') == b['zigzag_cpp_sha256']
assert sha(ROOT/'tools/stage18_zigzag_byteplanes_v1.py') == b['zigzag_python_sha256']
assert sha(PACKET/'probe-body.py') == b['probe_body_sha256']
assert sha(PACKET/'probe-launcher.py') == b['probe_launcher_sha256']
baseline_path = PACKET.parent/'BYTEPLANES-D403-20261130-01/stand-comparison.json'
assert sha(baseline_path) == b['baseline_comparison_sha256']
baseline = read(baseline_path)
old = {r['archive_name']:r for r in baseline['source_archives']}
r = read(PACKET/'stand-comparison.json')
assert r['status'] == 'PASSED' and r['elapsed_ns'] < 1200*10**9
assert r['new_research_measurements'] == 0 and r['old_files_changed'] is False
assert r['raw_payload_transferred_to_pc'] is False
assert r['new_container_publication_performed'] is False
assert r['independent_python_zigzag_forward_and_inverse_each_block'] is True
assert r['source_modules_sha256'] == b['sources']
assert r['input_bindings'] == b['input_bindings']
for field in ('implementation_sha256','native_image_sha256','zigzag_image_sha256',
              'zigzag_implementation_sha256','baseline_comparison_sha256'):
    assert r[field] == b[field]
assert r['affinity_cpu_requested'] == 2 and r['affinity_cpus_verified'] == [2]
assert sha(ROOT/'build/stage17-s180-native/dev-gcc16/libcpu_prefetch_stage18_zigzag_native.so') == b['zigzag_image_sha256']
sources = r['source_archives']
assert len(sources) == 72 and {s['archive_name'] for s in sources} == set(old)
contexts = {}
for s in sources:
    previous = old[s['archive_name']]
    for key in ('execution_ordinal','context','phase','worker','canonical_bytes',
                'canonical_sha256','original_physical'):
        assert s[key] == previous[key], (s['archive_name'],key)
    assert s['baseline'] == dict(canonical_sha256=previous['canonical_sha256'],
        canonical_bytes=previous['canonical_bytes'],levels=previous['levels'])
    assert s['full_source_hashes_verified'] is True
    assert len(s['levels']) == 1 and {x['level'] for x in s['levels']} == {3}
    cid = s['context']['context_id']
    contexts.setdefault(cid,[]).append(s)
    for cost in s['levels']:
        assert cost['reconstructed_canonical_sha256'] == s['canonical_sha256']
        assert cost['all_block_roundtrips_match'] is True
        assert cost['frames'] > 0 and cost['compression_call_ns'] > 0
        assert cost['component_accounted_container_bytes'] > cost['compressed_payload_bytes'] > 0
        assert cost['profile']['codec_id'].endswith('-ZIGZAG-BYTEPLANES8-v1')
        assert cost['profile']['zigzag_image_sha256'] == b['zigzag_image_sha256']
        assert cost['profile']['zigzag_implementation_sha256'] == b['zigzag_implementation_sha256']
assert len(contexts) == 18
for rows in contexts.values():
    assert len({x['execution_ordinal'] for x in rows}) == 1
    assert {(s['phase'],s['worker']) for s in rows} == {
        (p,w) for p in ('warmup','measurement') for w in ('producer','consumer')}
profiles = []
for level in (3,):
    costs = [next(x for x in s['levels'] if x['level'] == level) for s in sources]
    row = dict(level=level,
        component_accounted_container_bytes=sum(c['component_accounted_container_bytes'] for c in costs),
        compression_call_ns=sum(c['compression_call_ns'] for c in costs))
    assert row == next(x for x in r['aggregate'] if x['level'] == level)
    profiles.append(row)
assert sha(PACKET/'sample-launcher.py') == b['sample_launcher_sha256']
assert sha(PACKET/'sample-zigzag-reference.py') == b['sample_zigzag_python_sha256']
assert sha(PACKET/'sample-comparison.json') == b['sample_comparison_sha256']
sample = read(PACKET/'sample-comparison.json')
assert sample['status'] == 'PASSED' and sample['zigzag_python_sha256'] == b['sample_zigzag_python_sha256']
assert len(sample['sources']) == 72
sample_rows = [x for row in sample['sources'] for x in row['samples']]
assert len(sample_rows) == 216 and all(x['all_sample_bytes_roundtrip'] is True for x in sample_rows)
for row in sample['sources']:
    assert row['full_original_physical_hash_verified'] is True
    assert row['full_current_canonical_hash_recomputed'] is False
    assert row['archive_name'] in old
for u in r['post_study_units']:
    assert all(k in u.splitlines() for k in ('ActiveState=inactive','MainPID=0','Result=success','NRestarts=0'))
print(json.dumps(dict(status='PASSED' ,source_comparison_sha256=sha(PACKET/'stand-comparison.json'),
    source_bindings_sha256=sha(PACKET/'source-bindings.json'),contexts=18,source_archives=72,
    canonical_bytes=sum(s['canonical_bytes'] for s in sources),elapsed_ns=r['elapsed_ns'],
    baseline_profiles=baseline['aggregate'],candidate_profiles=profiles,
    sample_blocks=216,sample_baseline_payload_bytes=sum(x['baseline_level3_payload_bytes'] for x in sample_rows),
    sample_zigzag_payload_bytes=sum(x['zigzag_level3_payload_bytes'] for x in sample_rows),
    full_physical_and_canonical_hashes_verified=True,independent_zigzag_forward_and_inverse_each_block=True,
    durable_container_publication_qualified=False,whole_campaign_budget_qualified=False,
    new_research_measurements=0,execution_authority=False),sort_keys=True,indent=2))
