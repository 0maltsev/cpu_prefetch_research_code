"""Frozen D463/D464 exploratory method; no runtime/measurement admission."""
import json
from pathlib import Path

import stage18_pilot_stability_v1 as bounds

ROOT=Path(__file__).resolve().parents[1]
SELECTOR='config/stage18/approved-demo-d463-d464-v2.json'
SELECTOR_SIZE=3021
SELECTOR_SHA='e207aeea5826bab47edacd5168edd5195a7a5c3fe858d28445ef0956659212e7'
CONTRACT_SHA='0838ca465808c909f6640b55731655754168d655ca1f23b53f37ce3a39ce276b'
CAP_NS=345600*10**9


def approval(deadline_ns):
    bounds._before(deadline_ns)
    selector=json.loads(bounds._bound_file(SELECTOR,SELECTOR_SIZE,SELECTOR_SHA))
    need=bounds.need
    need(selector['schema_version']=='cpu-prefetch-stage18-approved-exploratory-demo/1'
         and selector['state']=='OWNER_APPROVED_FOR_DEMO_IMPLEMENTATION_ONLY'
         and selector['approved_contract']['sha256']==CONTRACT_SHA,'exact accepted demo selector required')
    need(selector['implementation_authority'] is True and selector['software_qualification_authority'] is True
         and selector['low_or_undefined_neff_is_informational'] is True
         and selector['formal_d402_qualification_permitted'] is False,'accepted exploratory interpretation differs')
    need(all(selector[k] is False for k in ('source_generation_authority','empirical_qualification_authority','measurement_authority',
        'execution_authority','operational_window_start_authority','operational_window_reset_authority','storage_release_authority')),
        'method selector must not supply execution authority')
    documents={}
    for key in ('approved_contract','accepted_amendment','owner_acceptance','accepted_custody','deferred_full_campaign','metadata_correction','previous_demo_selector'):
        row=selector[key];documents[key]=bounds._bound_file(row['path'],row['size_bytes'],row['sha256'])
    contract=json.loads(documents['approved_contract'])
    need(contract['matrix']['packages']==['R0','R1','R2','L0','L1'],'existing scientific package universe differs')
    need((contract['complete_blocks'],contract['settings_per_block'],contract['maximum_captures'],contract['source_count'],contract['shared_context_count'],contract['whole_plots'])
         ==(2,180,360,72,12,4),'accepted demo dimensions differ')
    need((contract['warmup_seconds'],contract['measurement_seconds'],contract['recovery_seconds'],contract['operational_cap_seconds'])==(5,1,60,345600),
         'accepted fixed demo windows/cap differ')
    row=contract['fixed_loads'];science=json.loads(bounds._bound_file(row['path'],row['size_bytes'],row['sha256']))
    bounds._before(deadline_ns);return selector,contract,science
