"""D384: once-only cold custody completion for the stopped D383 checkpoint.

This grants no measurement, live-owner reconstruction, native ACK or retry.
The caller authenticates the original stopped/restored service, original profile,
explicit owner instruction and a fresh finite administrative recovery deadline.
"""
from dataclasses import asdict
import hashlib

import stage17_formal_archive_v1 as archive
import stage17_formal_archive_custody_v1 as custody
import stage17_s180_archive_broker_v1 as broker
from stage17_formal_archive_jobs_v1 import build_capture_jobs

FAMILY = '8bd837444c061e43b75ccd0dfa6ba2e93fa7d222d7288f3ded58c204c6af956d'
CHECKPOINT = 'ee58852078116658aca7c6be3a2718fc8076848e99019bd6592189d5e7d0ca53'
SEQUENCE = 79889
TIP = '441346e85a636137f37a66189f50cff4fc17b2dcc5cea8defccac8524c56f809'


def require(condition, message):
    if not condition:
        raise custody.CustodyError('S180 stopped custody recovery: ' + message)


def recover(*, store, checkpoint, request, engine, confirm_stopped):
    """Continue only PUBLISHED first artifact + seven SOURCE_BOUND artifacts.

    Every original readback, durable publication, quota check, working-copy
    release and final receipt remains required. No interrupted recovery is
    automatically adopted. All mutation follows an exclusive durable intent.
    """
    require(callable(confirm_stopped), 'qualified stopped-owner verifier required')
    require(confirm_stopped() is None, 'stopped-owner verifier must raise on failure')
    require(store.family_id == FAMILY and checkpoint.sha256 == CHECKPOINT,
            'only the exact failed original checkpoint is eligible')
    require(store._sequence == SEQUENCE and store._previous == TIP,
            'original pending ledger tip changed')
    require(store._capture_pending == {(FAMILY, CHECKPOINT)}, 'different pending custody')
    require(hashlib.sha256(archive.canonical(request['plan'])).hexdigest() == FAMILY,
            'original failed plan differs')
    reservation, _ = store.inspect_reservation()
    require(reservation['family_id'] == FAMILY, 'original directory reservation differs')
    binding = store._families[FAMILY]
    store._family_identity = (binding['device'], binding['inode'])
    store._family_scope_fields()
    raw = store._read_bound(store.working / checkpoint.file_name,
                            checkpoint.binding(), store.limits.max_checkpoint_bytes)
    retained = 'checkpoint-' + CHECKPOINT + '.json'
    require(store._read_bound(store.root / 'metadata' / retained,
                             checkpoint.binding(), store.limits.max_checkpoint_bytes) == raw,
            'retained and native checkpoint differ')
    document = archive.parse_json(raw)
    require(document['execution_ordinal'] == 0 and document['native_complete'] is True,
            'only the complete first checkpoint is eligible')
    capture = broker.capture_contract(request, 0)
    sources, jobs = build_capture_jobs(store=store, action='S180', capture=capture,
        document=document, profile=engine.profile, storage=request['plan']['storage'],
        maximum_capture_bytes=request['plan']['captures'][0]['execution_budget']['max_output_bytes'],
        deadline_ns=engine.limits.final_deadline_ns, verify_quiescence=confirm_stopped)
    require(len(sources) == len(jobs) == 8, 'all eight original artifacts required')
    expected = {s.artifact_id for s in sources}
    require({k for k in store._states if k.startswith(FAMILY + ':')} == expected,
            'original artifact state inventory differs')
    for ordinal, source in enumerate(sources):
        state = store._states[source.artifact_id]
        require(state['kind'] == ('PUBLISHED' if ordinal == 0 else 'SOURCE_BOUND'),
                'original partial state changed')
        require(state['payload']['source'] == asdict(source)
                and state['payload']['checkpoint_sha256'] == CHECKPOINT,
                'original ledger source binding differs')
    def verified(document_now, sources_now):
        require(confirm_stopped() is None, 'stopped-owner verifier returned a value')
        require(archive.canonical(document_now) == raw and tuple(sources_now) == tuple(sources),
                'original checkpoint or source inventory changed')
        broker.contract.require_private_cleanup_for_codec(document_now['native_result_after_private_cleanup'])
        broker.contract.validate_checkpoint(document_now, plan_sha256=FAMILY,
            program_scope_sha256=store.scope_sha256, session_id=request['session_id'],
            ordinal=0, sources=sources_now)
    store._checkpoint = (checkpoint, retained, document)
    store._sources = {s.artifact_id: s for s in sources}
    store._verify_checkpoint = verified
    store._quiescent()
    intent_name = 's180-d384-custody-recovery-intent-' + FAMILY + '.json'
    intent = store.retain_metadata(intent_name, archive.canonical(dict(
        schema_version='cpu-prefetch-stage17-s180-stopped-custody-recovery-intent/1',
        family_id=FAMILY, checkpoint=asdict(checkpoint), original_tip=TIP,
        deadline_monotonic_ns=engine.limits.final_deadline_ns,
        original_profile_sha256=engine.profile.decoder.implementation_profile_sha256,
        native_ack_authorized=False, measurement_authority=False, automatic_retry=False)))
    store.append('RECOVERY', None, dict(operation='D384_COMPLETE_FAILED_CAPTURE_CUSTODY_ONLY',
        family_id=FAMILY, intent=asdict(intent), checkpoint_sha256=CHECKPOINT))
    for source, job in zip(sources, jobs, strict=True):
        if store._states[source.artifact_id]['kind'] == 'SOURCE_BOUND':
            stem = hashlib.sha256(source.artifact_id.encode()).hexdigest()
            stage = store.reserve_archive(source.artifact_id, staging_name=stem + '.staging',
                maximum_archive_bytes=job.encoder_limits['maximum_archive_bytes'])
            physical, result, transport = engine.encode(job, stage)
            store.retain_metadata(stem + '.encoder-result.json', result)
            store.append('CODEC_RESULT', source.artifact_id, transport)
            store.verify_and_publish(source.artifact_id, archive_name=stem + '.cpfa',
                expected_header=job.header, role=job.role, physical=physical,
                profile=engine.profile.decoder, limits=job.decoder_limits, readback=engine.readback)
            store.append('CODEC_RESULT', source.artifact_id, engine.last_transport)
        store.release_working_copy(source.artifact_id, profile=engine.profile.decoder,
            limits=job.decoder_limits, readback=engine.readback)
        store.append('CODEC_RESULT', source.artifact_id, engine.last_transport)
    artifacts = []
    for source in sources:
        state = store._states[source.artifact_id]
        require(state['kind'] == 'RELEASED', 'original artifact custody not released')
        artifacts.append(dict(logical=dict(file_name=source.expected.file_name, **asdict(source.actual)),
            expected_logical=asdict(source.expected), failure_receipt=None,
            artifact_id=source.artifact_id, released_record=asdict(store.ledger_binding(state)),
            archive_name=state['payload']['archive_name'], physical=state['payload']['physical']))
    name, receipt = store.capture_archive_receipt(checkpoint, artifacts,
        store.capture_archive_status(sources))
    receipt_binding = store.retain_custody_receipt(name, archive.canonical(receipt))
    require(not store._capture_pending and all(s['kind'] == 'RELEASED' for s in store._states.values()),
            'whole original programme remains incomplete')
    require(confirm_stopped() is None, 'stopped owner changed after recovery')
    return dict(status='FAILED_CAPTURE_CUSTODY_RECOVERED_NO_ACK_NO_RETRY',
        family_id=FAMILY, checkpoint=asdict(checkpoint), custody_receipt=asdict(receipt_binding),
        final_ledger_tip=asdict(store.ledger_binding()), codec_children=engine.child_count,
        measurement_captures_added=0, native_acknowledgements=0,
        scientific_validity='NOT_ASSESSED', execution_authority=False, phase18_authority=False)
