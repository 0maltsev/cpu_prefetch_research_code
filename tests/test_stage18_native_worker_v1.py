"""Real worker/publication/checkpoint with test-only native-envelope link wrapping."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import copy
from jsonschema import Draft202012Validator
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import stage17_formal_service_capture_validation_v1 as raw
import stage18_join_reconstruction_v1 as join


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--native', type=Path, required=True)
    args = parser.parse_args()
    image = args.native.resolve(strict=True)
    deadline = time.monotonic_ns() + 60 * 10**9
    with tempfile.TemporaryDirectory(prefix='stage18-d428-software-worker-') as temp:
        target = Path(temp) / 'originals'
        env = os.environ.copy()
        env['CPU_PREFETCH_STAGE18_SOFTWARE_WORKER_DIR'] = str(target)
        result = subprocess.run([str(image), '--gtest_filter=Stage18Worker.RealWorkerLinksOwnedSourcesPublicationAndFinalCheckpoint'],
            env=env, capture_output=True, timeout=45)
        if result.returncode:
            raise ValueError((result.stdout + result.stderr).decode(errors='replace'))
        files = sorted(target.iterdir())
        assert len(files) == 7 and all(p.is_file() and not p.is_symlink() for p in files)
        checkpoint = json.loads((target / 's18-e0-checkpoint.json').read_bytes())
        control = json.loads((target / 's18-e0-control.json').read_bytes())
        validator = Draft202012Validator(json.loads((ROOT / 'config/schemas/stage18-pilot-capture-checkpoint-v1.schema.json').read_bytes()))
        validator.check_schema(validator.schema)
        validator.validate(checkpoint)
        mutants = []
        for key, value in [('execution_authority', True), ('archive_custody_verified', True), ('primary_effective_gate', 'PASS'),
                           ('declaration_sha256', 'bad'), ('callback_invocations', 2), ('native_returned', False)]:
            mutant = copy.deepcopy(checkpoint); mutant[key] = value; mutants.append(mutant)
        mutant = copy.deepcopy(checkpoint); mutant['native_result_after_private_cleanup']['stop'] = 12; mutants.append(mutant)
        mutant = copy.deepcopy(checkpoint); mutant['verified_capture_artifacts'][1] = mutant['verified_capture_artifacts'][0]; mutants.append(mutant)
        assert all(next(validator.iter_errors(mutant), None) is not None for mutant in mutants)
        assert checkpoint['schema_version'] == 'cpu-prefetch-stage18-pilot-capture-checkpoint/1'
        assert checkpoint['declaration_sha256'] == control['declaration_sha256'] and checkpoint['prospective_capture'] == control['prospective_capture']
        assert checkpoint['execution_ordinal'] == control['execution_ordinal']
        assert checkpoint['native_complete'] is checkpoint['native_returned'] is checkpoint['callback_succeeded'] is True
        assert checkpoint['callback_invocations'] == 1 and checkpoint['publication_write_attempts'] == 6
        assert checkpoint['native_exception'] is checkpoint['unconfirmed_capture_write_may_exist'] is False
        assert control['native_result_before_publication_returns']['core_mapping']['cleanup_attempted'] is False
        assert checkpoint['native_result_after_private_cleanup']['core_mapping']['cleanup_attempted'] is True
        assert checkpoint['primary_effective_gate'] is None
        for k in ('execution_authority', 'phase18_authority', 'inferential_validity_established', 'archive_custody_verified'):
            assert checkpoint[k] is False
        original_names = set()
        for b in checkpoint['verified_capture_artifacts']:
            body = (target / b['file_name']).read_bytes()
            assert len(body) == b['size_bytes'] and hashlib.sha256(body).hexdigest() == b['sha256']
            original_names.add(b['file_name'])
        assert len(original_names) == 6 and original_names | {'s18-e0-checkpoint.json'} == {p.name for p in files}
        phases = []
        prospective = control['prospective_capture']
        ids = dict(warmup=dict(run_id=prospective['warmup_run_id']), measurement=dict(run_id=prospective['run_id']))
        for i, p in enumerate(control['phases']):
            bindings = raw._primary_bindings(p, ids, dict(phase_capacity=[dict(producer_primary_rows=4, consumer_primary_rows=4)] * 2), i, 'STAGE18')
            blobs = {role: (target / b['path']).read_bytes() for role, b in bindings.items()}
            run = ids['warmup' if i == 0 else 'measurement']['run_id']
            joined = b''.join(join.reconstruct([blobs['producer']], [blobs['consumer']], run_id=run,
                offered_count=4, accepted_count=4, deadline_ns=deadline))
            phases.append(dict(rows=4, joined_size_bytes=len(joined), joined_sha256=hashlib.sha256(joined).hexdigest()))
        artifacts = [dict(file_name=p.name, size_bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files]
    print(json.dumps(dict(data_kind='TEST_LINKED_WORKER_AND_ORIGINAL_CHECKPOINT_ONLY', native_image_sha256=hashlib.sha256(image.read_bytes()).hexdigest(),
        original_artifact_count=7, artifacts=artifacts, joined_phases=phases, capture_and_final_checkpoint_bindings_checked=True, checkpoint_schema_mutants_rejected=8,
        native_envelope_explicitly_link_wrapped=True, native_envelope_executed=False, cleanup_observations_constructed=True,
        accepted_research_sources_generated=False, physical_cleanup_verified=False, durable_archive_custody_verified=False,
        primary_effective_count_qualified=False, whole_process_memory_qualified=False, research_measurements=0, stand_commands=0,
        operational_window_started=False, execution_authority=False, phase18_authority=False), indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
