"""Offline D446 report/source consistency. No replay, SSH or raw-data access."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
def read(name):return json.loads((HERE/name).read_bytes())
def sha(raw):return hashlib.sha256(raw).hexdigest()
v=read('verification.json');m=read('package-manifest.json');r=read('complete.json');p=read('parent-completion.json')
for row in v['files']:
 path=ROOT/row['path'];assert path.resolve().is_relative_to(ROOT)
 raw=path.read_bytes();assert len(raw)==row['size_bytes'] and sha(raw)==row['sha256'],row['path']
for row in m['source_files']:
 raw=(ROOT/row['path']).read_bytes();assert len(raw)==row['size_bytes'] and sha(raw)==row['sha256'],row['path']
for row in m['files']:
 if row['path']=='source.tar.gz':assert row['sha256']==m['source_closure_sha256'];continue
 path=HERE/row['path'] if not row['path'].startswith('images/') else ROOT/v['local_images'][row['path']]
 raw=path.read_bytes();assert len(raw)==row['size_bytes'] and sha(raw)==row['sha256'],row['path']
assert r['source_revision']==m['source_revision']==v['qualified_source_revision']
assert r['package_manifest_sha256']==sha((HERE/'package-manifest.json').read_bytes())
assert p['completion']['sha256']==sha((HERE/'complete.json').read_bytes()) and p['completion']['size_bytes']==(HERE/'complete.json').stat().st_size
assert r['status']=='VERIFIED_BYTES_ONLY' and p['status']=='PASSED_RETAINED_BYTE_TIMING_ONLY'
assert p['observed_wait_returncode']==0 and p['worker_reaped'] is True and p['timed_out'] is False
assert r['exact_original_decodes_by_backend']=={'native':8,'reference':8}
assert r['original_archives_fully_reconstructed']==8 and len(r['originals'])==8 and len(r['joined'])==2
assert r['original_canonical_bytes']==790649218 and r['joined_canonical_bytes_per_sweep']==600710880
assert sum(x['size_bytes'] for x in r['originals'])==r['original_canonical_bytes']
assert sum(x['size_bytes'] for x in r['joined'])==r['joined_canonical_bytes_per_sweep']
assert r['old_original_epochs_unchanged'] is r['legacy_le_schedules_retained_as_original_bytes'] is True
assert r['requested_cpu']==2 and r['observed_cpus']==[2] and r['boot_id']==read('stand-preflight.json')['boot_id']
assert p['elapsed_ns']<720000000000 and r['cpu_seconds']<600 and r['peak_rss_kib']*1024<1024**3
for key in ('pre_units','post_units'):
 assert all('MainPID=0' in rows and any(s in rows for s in ('ActiveState=inactive','ActiveState=failed')) for rows in p[key].values())
for key in ('original_be_dependencies_timed','scientific_validation_performed','full_d444_lifecycle_timed','whole_campaign_eta_qualified','source_generation_performed','historical_data_changed','raw_copied_to_pc','release_authority','execution_authority','phase18_authority'):assert r[key] is False,key
assert r['new_research_measurements']==0 and v['changed_document_link_failures']==[] and v['readiness_state']=='BLOCKED'
assert v['independent_review_required'] is v['execution_authority'] is False
print(json.dumps(dict(status='PASSED',supervised_seconds=p['elapsed_ns']/1e9,archive_phase_seconds=(r['publication_ns']+r['verification_ns'])/1e9,originals=8,decodes_per_backend=8,whole_campaign_eta_qualified=False),sort_keys=True))
