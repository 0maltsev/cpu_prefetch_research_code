"""Complete original-bank replay through fixed owned source processes.

The returned provenance report is byte-identical to v1 for the same originals.
Process observations stay separate. No saved result creates a live owner or
asserts namespace/seed-role freshness, actual scientific rates or admission.
"""
from dataclasses import dataclass

import stage18_pilot_sources_v1 as prior
import stage18_source_pool_v1 as pool

CORE=tuple('schedule_id schedule_kind namespace_id parent_namespace_id seed_id origin_ticks horizon_ticks offered_count master_seed_hex nominal_offered_rate source_artifact'.split())
EXTRA=tuple('binary envelope derivation schedule_sha256 derivation_record_id derivation_record_sha256 decoded_deadlines_sha256 accepted_generation_verified'.split())


class Error(ValueError):pass


def need(value,message):
    if not value:raise Error('parallel source bank: '+message)


@dataclass(frozen=True)
class Resources:
    cpus:tuple
    limits:pool.Limits


def verify_source_bank(*,declaration,records,maximum_source_bytes,maximum_metadata_bytes,deadline_ns,resources):
    """All closed-profile replays and whole-bank epochs; never source creation."""
    try:
        need(type(resources) is Resources and type(resources.limits) is pool.Limits,'actual explicit verification resource request required')
        need(resources.limits.deadline_ns==deadline_ns,'verification/pool original deadlines differ')
        resources.limits.check()
        verified=prior.inputs.verify(declaration,deadline_ns=deadline_ns)
        records=prior.layouts._metadata(dict(records=records),deadline_ns)['records'];expected=prior._expected(verified)
        indexed,binary_total,metadata_total=prior._preflight(expected,records,maximum_source_bytes,maximum_metadata_bytes)
        files=prior._Files(deadline_ns);jobs=[];bound_rows=[]
        for e in expected:
            prior.inputs.policy._before(deadline_ns);record=indexed[e['source_ordinal']]
            # Parent anchors every original BEFORE any child replay, not merely
            # the individual worker's interval. No bank descriptors are retained.
            for kind in ('binary','envelope','derivation'):
                with files.open(record[kind]):pass
            bound=dict(e,offered_count=record['offered_count'],source_artifact={k:record['binary'][k] for k in ('artifact_id','sha256')})
            bound_rows.append(bound)
            jobs.append(dict(source_ordinal=e['source_ordinal'],expected={k:bound[k] for k in CORE},
                record={k:record[k] for k in ('source_ordinal','offered_count','binary','envelope','derivation')}))
        actual=pool.execute('VERIFY_SCHEDULES',jobs,cpus=resources.cpus,limits=resources.limits)
        files.finish();prior.inputs.policy._before(deadline_ns)
        rows=actual['results'];need(len(rows)==len(expected) and [r['source_ordinal'] for r in rows]==list(range(len(expected))),'complete chronological source census required')
        reports=[];derivations=set()
        for bound,row in zip(bound_rows,rows,strict=True):
            report=row['report'];need(type(report) is dict and set(report)==set(CORE)|set(EXTRA),'exact accepted replay report required')
            need(prior.original.archive.canonical({k:report[k] for k in CORE})==prior.original.archive.canonical({k:bound[k] for k in CORE}),
                 'actual accepted replay source binding differs')
            need(report['accepted_generation_verified'] is True,'actual complete accepted replay required')
            need(report['derivation_record_id'] not in derivations,'derivation record identity reused across sources');derivations.add(report['derivation_record_id'])
            reports.append(dict(bound,**{k:report[k] for k in EXTRA}))
        result=dict(schema_version=prior.report_schema(verified),declaration_sha256=prior.layouts.sha(verified),
            approved_selector_sha256=verified['approved_selector_sha256'],approved_method_contract_sha256=verified['approved_method_contract_sha256'],
            source_count=len(expected),temporal_blocks=len(verified['block_inputs']),sources=reports,original_source_bytes=binary_total,original_metadata_bytes=metadata_total,
            accepted_generation_verified=True,original_bytes_verified=True,generation_replay_performed=True,new_source_artifacts_written=False,
            source_count_basis='EXACT_REPLAYED_ORIGINAL_COUNTS',native_layout_recalculation_required=True,
            verification_scope='POINT_IN_TIME_ORIGINALS_NOT_LIVE_SOURCE_OWNERSHIP',**{k:False for k in prior.UNQUALIFIED})
        result=prior.layouts._metadata(result,deadline_ns)
        observation={k:actual[k] for k in ('kind','pid','operation','workers','actual_workers_reaped','request_sha256','observed_cleanup','scientific_execution_authority')}
        observation.update(declaration_sha256=result['declaration_sha256'],source_bank_report_sha256=prior.layouts.sha(result),
                           deadline_monotonic_ns=deadline_ns,source_count=len(expected),verification_scope='OWNED_FIXED_PROCESS_EXECUTION_NOT_EXPERIMENT_ADMISSION')
        # Cleanup dataclasses contain tuples; normalize their exact JSON form
        # before the strict scientific-control snapshot (which permits lists).
        observation=pool.parse(pool.canonical(observation))
        observation=prior.layouts._metadata(observation,deadline_ns);files.finish();prior.inputs.policy._before(deadline_ns)
        return result,observation
    except Error:raise
    except (ValueError,TypeError,KeyError,OSError,ArithmeticError,RuntimeError) as error:
        raise Error('parallel source bank: '+str(error)) from error
