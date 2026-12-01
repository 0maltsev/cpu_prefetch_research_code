"""Point-in-time D402 original-source provenance, never live ownership/admission.

Replays D411 and the unchanged accepted Philox/Decimal80 verifier. No schedule
author, namespace lease, sealed source owner, native plan or experiment is made.
"""
from fractions import Fraction
import hashlib

import stage17_s180_source_provenance_v1 as original
import stage18_pilot_input_v1 as inputs
import stage18_pilot_layout_v1 as layouts

SCHEMA='cpu-prefetch-stage18-pilot-source-provenance/1'
DEMO_SCHEMA='cpu-prefetch-stage18-demo-source-provenance/1'


def report_schema(verified):return DEMO_SCHEMA if layouts._demo(verified) else SCHEMA

RECORD_FIELDS=('source_ordinal','block_id','context_id','phase','offered_count','binary','envelope','derivation')
FILE_FIELDS=('artifact_id','path','size_bytes','sha256')
UNQUALIFIED=('campaign_plan_selected','randomization_provenance_verified','seed_role_disjointness_verified',
    'namespace_freshness_verified','source_owner_created','sealed_sources_prepared','native_sources_prepared',
    'native_layouts_recalculated','hardware_state_verified','resource_admission_performed',
    'whole_operational_eta_qualified','launch_ready','source_generation_performed','source_generation_authority',
    'measurement_authority','execution_authority','phase18_authority')


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('Stage18 source provenance: '+message)


def _expected(verified):
    blocks={b['block_id']:b for b in verified['block_inputs']}
    rows=[]
    for row in verified['schedules']:
        rate=row['nominal_rate_events_per_second']
        per_tick=Fraction(rate['numerator'],rate['denominator']*10**12)
        need(row['source_artifact_format']=='SCHEDULE-ABS-U64BE-v1','original big-endian format required')
        rows.append(dict(**{key:row[key] for key in ('source_ordinal','block_id','context_id','placement',
            'working_set_class','load_level','phase','namespace_id','parent_namespace_id','seed_id','origin_ticks','maximum_offered_count')},
            schedule_id=row['artifact_id'],binary_artifact_id=row['artifact_id'],schedule_kind=row['seed_role'],
            master_seed_hex=blocks[row['block_id']]['seed_hex'],horizon_ticks=row['duration_ticks'],
            nominal_offered_rate=dict(numerator_events=per_tick.numerator,denominator_ticks=per_tick.denominator)))
    return rows


def expected_sources(declaration,*,deadline_ns):
    """All expectations from one closed approved profile; no original-file I/O."""
    try:return _expected(inputs.verify(declaration,deadline_ns=deadline_ns))
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError) as error:
        raise Error('Stage18 source expectations: '+str(error)) from error


def _structure(raw,deadline):
    # Bound nesting before the inherited recursive JSON/schema parser. Quoted
    # braces/escapes do not alter depth; that parser checks the remaining syntax.
    depth=0;quoted=escaped=False
    for i,ch in enumerate(raw):
        if i%4096==0:inputs.policy._before(deadline)
        if quoted:
            if escaped:escaped=False
            elif ch==92:escaped=True
            elif ch==34:quoted=False
        elif ch==34:quoted=True
        elif ch in (91,123):
            depth+=1;need(depth<=32,'original metadata nesting bound')
        elif ch in (93,125):
            need(depth>0,'original metadata nesting invalid');depth-=1
    inputs.policy._before(deadline)


class _Files(original._Files):
    def document(self,binding,schema):
        need(0<binding['size_bytes']<=original.metadata.MAX_METADATA_BYTES,'bounded original metadata required')
        with self.open(binding) as stream:raw=stream.read(binding['size_bytes']+1)
        _structure(raw,self.deadline)
        result=original.metadata._metadata(raw,{k:binding[k] for k in ('artifact_id','size_bytes','sha256')},schema)
        if schema=='config/schemas/schedule-derivation-v2.schema.json':
            need(0<len(result['record_id'].encode())<=256,'derivation record identity byte bound')
        return result


def _preflight(expected,records,maximum_source_bytes,maximum_metadata_bytes):
    need(len(expected) in (72,288),'closed source profile required')
    count_sources=len(expected)
    need(type(records) is list and len(records)==count_sources,'all original source records required')
    binary_limit=inputs._u(maximum_source_bytes,'original binary byte budget',maximum=inputs.MAX_BYTES,minimum=1)
    metadata_limit=inputs._u(maximum_metadata_bytes,'original metadata byte budget',maximum=inputs.MAX_BYTES,minimum=1)
    indexed={};artifacts=set();paths=set();binary_total=metadata_total=0
    for record in records:
        layouts._fields(record,RECORD_FIELDS)
        ordinal=inputs._u(record['source_ordinal'],'source ordinal',maximum=count_sources-1)
        need(ordinal not in indexed,'duplicate source ordinal')
        e=expected[ordinal]
        need(all(record[k]==e[k] for k in ('block_id','context_id','phase')),'original source coordinates differ')
        count=inputs._u(record['offered_count'],'original offered count',maximum=e['maximum_offered_count'])
        for name in ('binary','envelope','derivation'):
            binding=record[name];layouts._fields(binding,FILE_FIELDS)
            artifact=binding['artifact_id'];path=binding['path']
            need(type(artifact) is str and 0<len(artifact.encode())<=256 and artifact not in artifacts,'source artifact identity missing/aliased')
            need(type(path) is str and 0<len(path.encode())<=4096 and path not in paths,'source path missing/aliased')
            artifacts.add(artifact);paths.add(path)
            original.archive.sha(binding['sha256'],'original source hash')
            size=inputs._u(binding['size_bytes'],'original source byte extent',maximum=inputs.MAX_BYTES)
            if name=='binary':
                need(artifact==e['binary_artifact_id'] and size==count*8,'original binary count/identity differs')
                binary_total+=size
            else:
                need(0<size<=original.metadata.MAX_METADATA_BYTES,'original metadata byte extent exceeds its bound')
                metadata_total+=size
        need(binary_total<=binary_limit and metadata_total<=metadata_limit,'whole-bank source/metadata byte budget exceeded')
        indexed[ordinal]=record
    need(set(indexed)==set(range(count_sources)),'incomplete original source ordinal set')
    return indexed,binary_total,metadata_total


def verify_source_bank(*,declaration,records,maximum_source_bytes,maximum_metadata_bytes,deadline_ns):
    """Verify supplied bytes including the terminal draw; no source generation.

    Counts are caller declarations checked against exact physical bytes and the
    accepted generator. A serialized success is point-in-time evidence only.
    """
    try:
        verified=inputs.verify(declaration,deadline_ns=deadline_ns)
        records=layouts._metadata(dict(records=records),deadline_ns)['records']
        expected=_expected(verified)
        indexed,binary_total,metadata_total=_preflight(expected,records,maximum_source_bytes,maximum_metadata_bytes)
        inputs.policy._before(deadline_ns)
        files=_Files(deadline_ns);reports=[];derivations=set()
        for e in expected:
            inputs.policy._before(deadline_ns)
            record=indexed[e['source_ordinal']]
            bound=dict(e,offered_count=record['offered_count'],source_artifact={k:record['binary'][k] for k in ('artifact_id','sha256')})
            report=original._verify_one(bound,record,files)
            need(report['derivation_record_id'] not in derivations,'derivation record identity reused across sources')
            derivations.add(report['derivation_record_id']);reports.append(report)
        files.finish();inputs.policy._before(deadline_ns)
        result=dict(schema_version=report_schema(verified),declaration_sha256=layouts.sha(verified),
            approved_selector_sha256=verified['approved_selector_sha256'],
            approved_method_contract_sha256=verified['approved_method_contract_sha256'],
            source_count=len(expected),temporal_blocks=len(verified['block_inputs']),sources=reports,original_source_bytes=binary_total,
            original_metadata_bytes=metadata_total,accepted_generation_verified=True,
            original_bytes_verified=True,generation_replay_performed=True,new_source_artifacts_written=False,
            source_count_basis='EXACT_REPLAYED_ORIGINAL_COUNTS',native_layout_recalculation_required=True,
            verification_scope='POINT_IN_TIME_ORIGINALS_NOT_LIVE_SOURCE_OWNERSHIP',
            **{key:False for key in UNQUALIFIED})
        result=layouts._metadata(result,deadline_ns);inputs.policy._before(deadline_ns)
        return result
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,original.ValidationError) as error:
        raise Error('Stage18 source provenance: '+str(error)) from error
