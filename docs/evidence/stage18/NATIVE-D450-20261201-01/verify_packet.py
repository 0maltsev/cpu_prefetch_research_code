"""D450 read-only software evidence verification; no stand or raw operations."""
import copy,hashlib,json,re
from pathlib import Path
from jsonschema import Draft202012Validator
ROOT=Path(__file__).resolve().parents[4];HERE=Path(__file__).resolve().parent
v=json.loads((HERE/'verification.json').read_bytes())
for row in v['files']:
 p=ROOT/row['path'];assert p.resolve().is_relative_to(ROOT)
 raw=p.read_bytes();assert len(raw)==row['size_bytes'] and hashlib.sha256(raw).hexdigest()==row['sha256'],row['path']
for mode,count,profile,legacy in [('normal',27,'full',1440),('asan',26,'encoded-sanitizer',0)]:
 log=(HERE/('native-'+mode+'.log')).read_text();assert '[  PASSED  ] '+str(count)+' tests.' in log
 assert '100% tests passed, 0 tests failed out of 1' in log
 summaries=[json.loads(line.split(': ',1)[1]) for line in log.splitlines() if re.match(r'^\d+: \{"actual_attempt_capture_ledger_schema_validated"',line)]
 assert len(summaries)==1
 s=summaries[0];assert s['native_cases']==count and s['verification_profile']==profile
 assert s['complete_encoded_script_captures']==1440 and s['complete_legacy_script_captures']==legacy
 assert s['artifact_sink_memory_only'] is False
 assert s['durable_disk_prefix_checked'] is s['original_writer_aliases_checked_before_ack'] is s['custody_receipts_scripted'] is True
 assert s['native_capture_executed'] is s['hardware_access_performed'] is s['execution_authority'] is False
for name in ('sink-normal.log','sink-asan.log'):
 assert '[  PASSED  ] 19 tests.' in (HERE/name).read_text()
assert '492 implementation Draft 2020-12 schemas' in (HERE/'repository-checks.log').read_text()
assert v['static_analysis_initial_other_files_passed'] is True and v['static_analysis_final_exit_code']==0
final=(HERE/'static-analysis-final.log').read_text();assert 'Suppressed 87 warnings (87 in non-user code).' in final and ': error:' not in final
validators={n:Draft202012Validator(json.loads((ROOT/('config/schemas/stage18-native-session-ledger-v'+str(n)+'.schema.json')).read_bytes())) for n in (1,2)}
for path in HERE.glob('software-packet-*.json'):
 packet=json.loads(path.read_bytes());version=2 if packet['schema_version'].endswith('ledger/2') else 1
 validators[version].validate(packet)
 if version==2:
  assert packet['requested_encoded_custody']['admission_authenticated'] is False
  assert list(validators[1].iter_errors(packet))
  mutant=copy.deepcopy(packet);mutant['requested_encoded_custody']['admission_authenticated']=True
  assert list(validators[2].iter_errors(mutant))
  assert packet['execution_authority'] is packet['native_process_exit_verified'] is False
assert len(list(HERE.glob('software-packet-*.json')))==4
stand=json.loads((HERE/'stand-status.json').read_bytes());assert stand['read_only'] and stand['active_research_services']==[]
assert v['research_measurements']==v['stand_mutations']==0 and v['execution_authority'] is False
assert v['readiness_state']=='BLOCKED' and v['changed_document_link_failures']==[]
print(json.dumps(dict(status='PASSED',normal_controller_cases=27,sanitizer_controller_cases=26,sink_cases_per_mode=19,execution_authority=False),sort_keys=True))
