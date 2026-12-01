"""Read-only planning arithmetic, bindings and unaccepted cap proposal."""
from fractions import Fraction
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
r=json.loads((HERE/'planning-point.json').read_bytes())
for row in r['source_evidence']:
 b=(ROOT/row['path']).read_bytes();assert len(b)==row['size_bytes'] and hashlib.sha256(b).hexdigest()==row['sha256']
m=json.loads((ROOT/'config/stage18/proposals/d402-qhcb8-v1.json').read_bytes());s=json.loads((ROOT/m['base_selected_science']['path']).read_bytes())
expected=sum((m['complete_blocks']*Fraction(s['load_reference']['offered_rates'][c['load_level']]['numerator'],s['load_reference']['offered_rates'][c['load_level']]['denominator'])*Fraction(m['warmup']['duration_ns']+c['measurement_horizon_ns'],10**9) for c in m['contexts']),Fraction(0))
assert r['expected_source_events']==dict(numerator=expected.numerator,denominator=expected.denominator)
assert r['expected_capture_offered_events']==dict(numerator=(expected*10).numerator,denominator=(expected*10).denominator)
assert sum(r['components'].values())==r['serial_point_total_ns'] and r['serial_point_total_days']>17
p=json.loads((ROOT/'config/stage18/proposals/d461-operational-cap-30d-v1.json').read_bytes())
assert p['state']=='PROPOSED_REQUIRES_OWNER_ACCEPTANCE' and p['previous_operational_cap_seconds']==m['prospective_operational_cap_seconds']==604800
assert p['proposed_operational_cap_seconds']==30*86400
for k in ['implementation_authority','source_generation_authority','measurement_authority','operational_window_start_authority','execution_authority','phase18_authority']:assert p[k] is False
b=(HERE/'planning-point.json').read_bytes();assert p['planning_evidence']['sha256']==hashlib.sha256(b).hexdigest()
assert r['total_runtime_estimate_qualified'] is False and r['execution_authority'] is False
print(json.dumps(dict(status='PASSED',point_days=r['serial_point_total_days'],qualified_total_estimate=False,execution_authority=False),sort_keys=True))
