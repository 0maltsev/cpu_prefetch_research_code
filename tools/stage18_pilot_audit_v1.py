"""Hash-bound metadata audit for Stage18 planning, never experiment admission.

Reads existing JSON reports only. No raw inverse, quantile recomputation,
selection, covariance estimate, freeze, signer, subprocess or output mutation.
The caller pins the already verified scoped exit digest externally.
"""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import time

SCHEMA = 'cpu-prefetch-stage18-pilot-metadata-audit/1'
MAX_FILE = 4 * 1024**2
MAX_TOTAL = 64 * 1024**2
METHOD = 'D346-S180-TAIL-NUMERICS-v1'


class AuditError(ValueError):
    pass


def require(value, message):
    if not value:
        raise AuditError(message)


def _sha(value):
    require(type(value) is str and re.fullmatch('[0-9a-f]{64}', value), 'SHA256 binding required')
    return value


def _integer(value, label, positive=False):
    require(type(value) is int and value >= int(positive), label + ' must be a bounded nonnegative integer')
    require(value < 1 << 64, label + ' exceeds uint64')
    return value


def _pairs(values):
    result = {}
    for key, value in values:
        require(key not in result, 'duplicate JSON field')
        result[key] = value
    return result


class MetadataReader:
    def __init__(self, root, deadline_ns):
        self.root = Path(root)
        require(self.root.is_absolute() and self.root.resolve(strict=True) == self.root,
                'canonical absolute evidence root required')
        self.deadline_ns = deadline_ns
        self.bytes = 0
        self.bindings = []

    def read(self, relative, *, digest, size=None):
        require(time.monotonic_ns() < self.deadline_ns, 'metadata audit deadline expired')
        path = self.root / relative
        require(path.is_relative_to(self.root) and '..' not in Path(relative).parts,
                'metadata path escapes evidence root')
        require(not any(p.is_symlink() for p in (path, *path.parents)), 'symlink metadata path')
        _sha(digest)
        descriptor = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            before = os.fstat(descriptor)
            require(stat.S_ISREG(before.st_mode) and before.st_nlink == 1 and not before.st_mode & 0o022,
                    'unprotected/nonregular metadata')
            require(0 < before.st_size <= MAX_FILE and self.bytes + before.st_size <= MAX_TOTAL,
                    'metadata byte bound')
            with os.fdopen(os.dup(descriptor), 'rb') as stream:
                raw = stream.read(before.st_size + 1)
            stamp = lambda s: (s.st_dev, s.st_ino, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
            require(stamp(before) == stamp(os.fstat(descriptor)) == stamp(path.stat(follow_symlinks=False)),
                    'metadata changed during read')
            require(len(raw) == before.st_size and (size is None or len(raw) == size)
                    and hashlib.sha256(raw).hexdigest() == digest, 'metadata binding differs: ' + relative)
        finally:
            os.close(descriptor)
        self.bytes += len(raw)
        self.bindings.append(dict(path=relative, size_bytes=len(raw), sha256=digest))
        require(time.monotonic_ns() < self.deadline_ns, 'metadata audit deadline expired')
        return json.loads(raw, object_pairs_hook=_pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(AuditError('nonfinite JSON')))

    def reference(self, relative, reference, *, expected_name):
        require(reference['file_name'] == expected_name, 'unexpected metadata filename')
        return self.read(relative, digest=reference['sha256'],
                         size=_integer(reference['size_bytes'], 'metadata size', True))


def _fraction(value):
    require(type(value) is dict and set(value) == {'numerator_decimal', 'denominator_decimal'},
            'exact effective-count fraction required')
    for field in value.values():
        require(type(field) is str and len(field) <= 1024 and re.fullmatch('[1-9][0-9]*', field),
                'positive canonical fraction required')
    return Fraction(int(value['numerator_decimal']), int(value['denominator_decimal']))


def audit(root, *, expected_exit_sha256, deadline_ns):
    reader = MetadataReader(root, deadline_ns)
    exit_doc = reader.read('scoped-stage17-exit.json', digest=expected_exit_sha256)
    require(exit_doc['status'] == 'SCOPED_STAGE17_OPERATIONALLY_COMPLETE'
            and exit_doc['scope'] == 'D310-S180-DESCRIPTIVE-PILOT'
            and exit_doc['phase18_authority'] is False and exit_doc['inferential_freeze_established'] is False,
            'exact descriptive scoped exit required; never promote an inference claim')
    family = _sha(exit_doc['plan_sha256'])
    handoff_ref = exit_doc['controller_handoff']
    require(handoff_ref['path'] == str(reader.root / 'controller-handoff.json'), 'foreign handoff path')
    handoff = reader.read('controller-handoff.json', digest=handoff_ref['sha256'], size=handoff_ref['size_bytes'])
    require(handoff['plan_sha256'] == family and handoff['family_validation'] == exit_doc['family_validation'],
            'handoff/family lineage differs')
    plan_ref = handoff['source_plan']
    require(plan_ref['path'] == str(reader.root / 'source-author/plan.json') and plan_ref['sha256'] == family,
            'original plan binding differs')
    plan = reader.read('source-author/plan.json', digest=family, size=plan_ref['size_bytes'])
    report = reader.reference('analysis/family-validation.json', exit_doc['family_validation'],
                              expected_name='family-validation.json')
    consistency = report['family_data_consistency']
    require(report['plan_sha256'] == family and consistency['status'] == 'PASSED'
            and consistency['captures_verified'] == 180 and report['archive_originals_inversely_verified'] == 1440,
            'complete validated descriptive family required')
    sources = consistency['source_bindings']
    captures = sorted(plan['blueprint']['captures'], key=lambda row: row['execution_ordinal'])
    require(len(sources) == len(captures) == 180 and [s['execution_ordinal'] for s in sources] == list(range(180))
            and [r['execution_ordinal'] for r in captures] == list(range(180))
            and {r['cell_ordinal'] for r in captures} == set(range(180)), 'exact ordered180-capture family required')
    rows = []
    for ordinal, (source, capture) in enumerate(zip(sources, captures, strict=True)):
        prefix = f'analysis/captures/capture-{ordinal}/'
        publication = reader.read(prefix + 'complete.json', digest=source['publication_sha256'])
        validation = reader.reference(prefix + 'capture-validation.json', publication['capture_validation'],
                                      expected_name='capture-validation.json')
        require(publication['capture_validation']['sha256'] == source['capture_report_sha256'],
                'family/capture validation binding differs')
        numeric = reader.reference(prefix + 'tail-numerics.json', publication['tail_numerics'],
                                   expected_name='tail-numerics.json')
        require(validation['plan_sha256'] == family and validation['execution_ordinal'] == ordinal
                and validation['cell_ordinal'] == capture['cell_ordinal'] and validation['run_id'] == capture['run_id']
                and validation['tail_numerics'] == numeric and numeric['method_id'] == METHOD,
                'capture/numerical lineage differs')
        phases = validation['phases']
        require(len(phases) == 2 and [p['phase'] for p in phases] == ['WARMUP', 'MEASUREMENT'],
                'both original phases required')
        require([p['run_id'] for p in phases] == [capture['warmup_run_id'], capture['run_id']],
                'original phase run identities differ')
        counts = []
        for phase in phases:
            offered = _integer(phase['offered_count'], 'offered count')
            accepted = _integer(phase['accepted_count'], 'accepted count')
            full = _integer(phase['full_count'], 'FULL count')
            require(offered == accepted + full, 'offered/accepted/FULL reconciliation differs')
            counts.append(dict(offered=offered, accepted=accepted, full=full))
        tail = numeric['primary_tail'];accepted = counts[1]['accepted']
        require(numeric['raw_accepted_count'] == tail['raw_count'] == accepted, 'effective/raw count differs')
        gate = tail['primary_200000_gate']
        require(gate in ('PASS', 'FAIL', 'UNRESOLVED'), 'unknown effective-count gate')
        effective = None if tail['effective_count'] is None else _fraction(tail['effective_count'])
        if effective is None:
            require(gate == 'UNRESOLVED', 'undefined effective count must stay unresolved')
        else:
            require(effective <= accepted and gate == ('PASS' if effective >= 200000 else 'FAIL'),
                    'effective count/gate contradicts approved rule')
        duration = _integer(capture['measurement_ns'], 'prospective pilot duration', True)
        projection = None if effective is None else max(duration, -(-(duration * 200000 * effective.denominator) // effective.numerator))
        rows.append(dict(execution_ordinal=ordinal, cell_ordinal=capture['cell_ordinal'],
                         measurement_ns=duration, warmup=counts[0], measurement=counts[1],
                         primary_status=tail['status'], ips_status=tail['ips_status'], ips_reason=tail['ips_reason'],
                         primary_gate=gate, effective_count=tail['effective_count'],
                         correlation_horizon_events=tail['correlation_horizon_events'],
                         secondary_p9999_reported=numeric['secondary_p9999_reported'],
                         conditional_linear_primary_duration_ns=projection))
    failures = [r['execution_ordinal'] for r in rows if r['measurement']['full']]
    warmup_failures = [r['execution_ordinal'] for r in rows if r['warmup']['full']]
    nonpass = [r['execution_ordinal'] for r in rows if r['primary_gate'] != 'PASS']
    secondary = [r['execution_ordinal'] for r in rows if not r['secondary_p9999_reported']]
    for actual, key in ((failures, 'measurement_zero_loss_failed_ordinals'),
                        (warmup_failures, 'warmup_zero_loss_failed_ordinals'),
                        (nonpass, 'primary_effective_count_not_passed_ordinals'),
                        (secondary, 'secondary_quantile_withheld_ordinals')):
        require(actual == consistency[key], 'aggregate/per-capture gate mismatch: ' + key)
    totals = {phase: {field: sum(row[phase][field] for row in rows) for field in ('offered', 'accepted', 'full')}
              for phase in ('warmup', 'measurement')}
    require(totals == consistency['phase_count_totals'], 'family/phase count totals differ')
    projections = [r['conditional_linear_primary_duration_ns'] for r in rows]
    unresolved = [r['execution_ordinal'] for r in rows if r['conditional_linear_primary_duration_ns'] is None]
    return dict(schema_version=SCHEMA, state='BLOCKED_SCIENTIFIC_AND_AUTHORITY_FREEZES',
                source_exit_sha256=expected_exit_sha256, plan_sha256=family,
                source_bindings=reader.bindings, metadata_bytes_read=reader.bytes, raw_payload_bytes_read=0,
                captures=180, gate_counts=dict(Counter(r['primary_gate'] for r in rows)),
                measurement_zero_loss_failed_ordinals=failures, warmup_zero_loss_failed_ordinals=warmup_failures,
                secondary_quantile_withheld_ordinals=secondary, phase_count_totals=totals,
                conditional_linear_projection=dict(assumes_unchanged_effective_rate=True,
                    not_a_horizon_freeze=True, not_a_validated_duration_prediction=True,
                    all_cases_included=True, unresolved_ordinals=unresolved,
                    maximum_defined_duration_ns=max((p for p in projections if p is not None), default=None)),
                protocol_count_floor=dict(blocks_per_platform=20, captures_per_platform=3600,
                    is_final_repetition_count=False, covariance_estimated=False),
                prerequisites_not_established_by_this_audit=['APPLICATION_DELTA_STAR', 'REPEATED_BLOCK_COVARIANCE',
                    'STABILITY_AND_MEASUREMENT_HORIZON', 'WARMUP_AND_RECOVERY_FREEZE',
                    'FINAL_REPETITIONS_ROLES_SEEDS_AND_BUDGET', 'INDEPENDENT_TRUST_AND_ACCESS_CHRONOLOGY'],
                per_capture=rows, signature_verification_performed_by_this_audit=False,
                scientific_freeze_established=False, execution_authority=False, phase18_authority=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--expected-exit-sha256', required=True)
    args = parser.parse_args()
    result = audit(args.root, expected_exit_sha256=_sha(args.expected_exit_sha256),
                   deadline_ns=time.monotonic_ns() + 120 * 10**9)
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
