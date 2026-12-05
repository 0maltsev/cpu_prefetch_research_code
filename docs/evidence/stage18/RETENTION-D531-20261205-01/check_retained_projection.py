"""Read the failed ordinal's bound control and checkpoint with installed parsers."""
import hashlib
import json
from pathlib import Path
import tempfile
import time

import stage18_session_archive_v1 as live
import stage18_demo_retained_compaction_v1 as compaction
import stage18_demo_operator_v1 as operator

root = Path('/var/lib/cpu-prefetch-stage18/stage18-demo-12/native')
base = Path('/opt/cpu-prefetch-stage18-demo-12/source')
plan = json.loads((base / 'config/stage18/candidates/demo360-restart12-20261205/service-plan.json').read_bytes())
checkpoint = root / 's18-e0-checkpoint.json'
deadline = time.monotonic_ns() + 400 * 10**9
cap = plan['analysis']['maximum_metadata_bytes']
limits = live.reader.Limits(**plan['reader_limits'], deadline_ns=deadline)
declaration = json.loads((base / 'config/stage18/candidates/demo360-20261202-01/declaration.json').read_bytes())
with tempfile.TemporaryDirectory(prefix='d531-reader-') as scratch:
    encoded = checkpoint.read_bytes()
    with checkpoint.open('rb') as stream, live.reader.open_control(stream,
            expected_size=len(encoded), expected_sha256=hashlib.sha256(encoded).hexdigest(),
            limits=live.reader.Limits(cap, 0, 0, limits.drain_row_bytes, deadline),
            scratch_parent=Path(scratch)) as parsed:
        saved = live.checkpoint._snapshot(parsed.document, cap, plan['analysis']['maximum_metadata_nodes'], deadline)
        errors = list(live.checkpoint._original_validator(declaration).iter_errors(saved))
        if errors:
            raise ValueError([e.json_path for e in errors[:10]])
    ref, = (r for r in saved['verified_capture_artifacts'] if r['role'] == 'STAGE18_CAPTURE_CONTROL')
    assert ref['file_name'] == 's18-e0-control.json'
    with (root / ref['file_name']).open('rb') as stream, live.reader.open_control(stream,
            expected_size=ref['size_bytes'], expected_sha256=ref['sha256'],
            limits=limits, scratch_parent=Path(scratch)) as parsed:
        projection = live.checkpoint._snapshot({k: parsed.document[k] for k in live.CONTROL_FIELDS},
                                               cap, plan['analysis']['maximum_metadata_nodes'], deadline)
        final_limits = plan['final_limits']
        obs_fields = {k: parsed.document[k] for k in live.controls.OBS_FIELDS}
        try:
            live.controls._snapshot(obs_fields, cap, plan['analysis']['maximum_metadata_nodes'], deadline)
        except live.controls.Error as error:
            assert 'metadata byte budget exceeded' in str(error)
        else:
            raise AssertionError('Expected runtime12 full-control quota failure')
        full_control, pages = live.controls._snapshot(obs_fields, final_limits['maximum_metadata_bytes'],
                                                     final_limits['maximum_metadata_nodes'], deadline)
        assert len(pages) == 108 and full_control['execution_ordinal'] == 0
        observation = compaction.verify_original(parsed.document)
        assert projection['prospective_capture'] == saved['prospective_capture']
        capture = declaration['captures'][0]
        contexts, requests = operator.compile_requests(declaration, declared_prestate=plan['declared_prestate'],
                                                        deadline_ns=deadline)
        geometry = {k: contexts[capture['shared_context_ordinal']]['requested_geometry'][k]
                    for k in ('capacity', 'cache_line_bytes', 'base_page_bytes')}
        assert geometry == {k: projection['requested_geometry'][k] for k in geometry}
        n = geometry['capacity']
        replay = live.arena.compile_context(declaration, shared_context_ordinal=capture['shared_context_ordinal'],
                                            geometry=geometry, maximum_record_count=plan['analysis']['maximum_record_count'],
                                            maximum_replay_payload_bytes=32*n+12, maximum_record_bytes=n*geometry['cache_line_bytes'],
                                            deadline_ns=deadline, valid_until_ns=deadline)
        shared = projection['shared_data']
        regions = projection['regions']
        for i, mapping in enumerate(shared['mappings']):
            g = projection['requested_geometry']
            mapping_plan = dict(bytes=regions[7+i]['bytes'], verified_base_page_bytes=g['base_page_bytes'],
                                owner_cpu=g['producer_cpu'], requested_node=g['shared_node'])
            live.controls.legacy._uncleaned(mapping)
            region, _ = live.controls.legacy.common.validate_mapping(mapping, mapping_plan, readonly=i==0)
            assert region == regions[7+i]
        live.arena._metadata(replay, projection['arena'], shared, regions[7:])
        bank = json.loads((root.parent / 'sources/verified-bank.json').read_bytes())['report']
        rows = [bank['sources'][w['source_ordinal']] for w in capture['native_phase_windows']]
        bounds = [dict(p, producer_attempt_limit=max(1,row['offered_count']))
                  for p,row in zip(requests[0]['phases'], rows, strict=True)]
        caps = [{r+'_primary_rows':max(1,row['offered_count']) for r in ('producer','consumer')} for row in rows]
        pub = live.arena.publication
        before = pub.lifecycle._projection(projection['native_result_before_publication_returns'], deadline)
        final = pub.lifecycle._projection(saved['native_result_after_private_cleanup'], deadline)
        pubs = projection['phases']
        initial = requests[0]['resources']['initial_consumer_state']
        observations, _, _ = pub._prepare(capture, before, pubs, caps, bounds, rows, plan['capacity_policy'], initial)
        pub.lifecycle._session(before, final, capture, bounds, observations, rows, initial)
        print(json.dumps(dict(checkpoint_bytes=len(encoded), control_bytes=ref['size_bytes'],
            checkpoint_sha256=hashlib.sha256(encoded).hexdigest(), control_sha256=ref['sha256'],
            metadata_bytes=cap, original_schema_checked=True, projection_checked=True,
            reader=parsed.usage, final_control_snapshot_bytes_limit=final_limits['maximum_metadata_bytes'],
            final_control_snapshot_nodes_limit=final_limits['maximum_metadata_nodes'], final_control_page_arrays=len(pages),
            former_final_control_quota_rejected=True, shared_mapping_checked=True, native_lifecycle_checked=True, compaction=observation,
            research_captures_accepted=0), indent=2))
