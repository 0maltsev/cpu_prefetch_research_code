"""Fixed source-phase SOFTWARE tests; no scientific bank or execution admission.

Root-stand cases use actual author/replay processes and sealed source pairs.
Only the parent's expectation mapper supplies 1 event/s for positive cases;
the frozen declaration, names, seeds, horizons and accepted replay stay real.
"""
from contextlib import ExitStack
import copy
from dataclasses import replace
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'tests')]
import stage18_demo_operator_v1 as operator
from test_stage18_demo_input_v1 import fixture as demo_fixture

campaign = operator.campaign
owned = operator.owned
pool = operator.pool
NS = 10**9
EXPECTED = owned.provenance._expected


def declaration():
    arguments = demo_fixture()
    for row in arguments['source_limits']:
        row['maximum_offered_count'] = 128
        row['origin_ticks'] = 101 if row['phase'] == 'warmup' else 307
    return operator.inputs.build(**arguments, deadline_ns=time.monotonic_ns()+60*NS)


def software_expected(document):
    rows = EXPECTED(document)
    for row in rows:
        row['nominal_offered_rate'] = dict(numerator_events=1, denominator_ticks=10**12)
    return rows


class JobsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.document = declaration()

    def test_all72_jobs_preserve_coordinates_seeds_relative_horizons_and_reduced_rates(self):
        with patch.object(pool, 'execute') as execute:
            expected, jobs = operator._jobs(self.document, time.monotonic_ns()+60*NS)
        execute.assert_not_called()
        self.assertEqual(len(expected), 72)
        self.assertEqual([j['source_ordinal'] for j in jobs], list(range(72)))
        seeds = {row['block_id']: row['seed_hex'] for row in self.document['block_inputs']}
        derivations = set()
        for row, job, schedule in zip(expected, jobs, self.document['schedules'], strict=True):
            spec = job['spec']
            self.assertEqual(job['maximum_count'], 128)
            self.assertEqual((row['block_id'], row['context_id'], row['phase']),
                             tuple(schedule[k] for k in ('block_id', 'context_id', 'phase')))
            self.assertEqual(spec['master_seed_hex'], seeds[row['block_id']])
            for key in ('namespace_id', 'parent_namespace_id', 'seed_id', 'origin_ticks'):
                self.assertEqual(spec[key], schedule[key])
            self.assertGreater(spec['origin_ticks'], 0)
            duration = (5 if row['phase'] == 'warmup' else 1)*10**12
            self.assertEqual(spec['horizon_ticks'], duration)
            self.assertEqual(schedule['horizon_ticks'], spec['origin_ticks']+duration)
            rate = schedule['nominal_rate_events_per_second']
            reduced = Fraction(rate['numerator'], rate['denominator']*10**12)
            self.assertEqual((spec['numerator_events'], spec['denominator_ticks']),
                             (reduced.numerator, reduced.denominator))
            self.assertEqual(spec['schedule_id'], schedule['artifact_id'])
            self.assertEqual(spec['artifact_id'], schedule['artifact_id'])
            self.assertEqual(spec['schedule_kind'], 'WARMUP' if row['phase'] == 'warmup' else 'PILOT')
            self.assertEqual(spec['artifact_uri'], f"source-{row['source_ordinal']:03d}.u64be")
            derivations.add(spec['derivation_record_id'])
        self.assertEqual(len(derivations), 72)
        self.assertEqual(len({(e['block_id'], e['context_id'], e['phase']) for e in expected}), 72)

    def test_software_mapper_changes_only_rates_and_does_not_change_frozen_declaration(self):
        original = copy.deepcopy(self.document)
        with patch.object(owned.provenance, '_expected', side_effect=software_expected):
            expected, jobs = operator._jobs(self.document, time.monotonic_ns()+60*NS)
        for actual, scientific in zip(expected, EXPECTED(self.document), strict=True):
            self.assertEqual({k: v for k, v in actual.items() if k != 'nominal_offered_rate'},
                             {k: v for k, v in scientific.items() if k != 'nominal_offered_rate'})
        self.assertEqual({(j['spec']['numerator_events'], j['spec']['denominator_ticks']) for j in jobs},
                         {(1, 10**12)})
        self.assertEqual(self.document, original)


class SourceFixture:
    @classmethod
    def setUpClass(cls):
        cls.document = declaration()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='demo-operator-SOFTWARE-')
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.directory.chmod(0o700)
        actual_info = campaign._ancestor_info

        def ancestor_info(path):
            info = actual_info(path)
            # Only managed ancestor UID mapping is modeled. Actual modes,
            # private parents and all created files keep their real checks.
            if str(path) in ('/', '/tmp', '/home') and info.st_uid == 65534:
                return SimpleNamespace(st_uid=0, st_mode=info.st_mode)
            return info

        ancestors = patch.object(campaign, '_ancestor_info', side_effect=ancestor_info)
        ancestors.start()
        self.addCleanup(ancestors.stop)
        bindings = dict(zip(campaign.BINDINGS, ('a'*64, 'b'*64, 'c'*64, 'd'*64, 'e'*64)))
        bindings['declaration_sha256'] = hashlib.sha256(operator.archive.canonical(self.document)).hexdigest()
        allowances = {stage: 30*NS for stage in campaign.STAGES}
        allowances.update(preflight=60*NS, source_author=120*NS, source_verify=120*NS)
        budget = campaign.prepare(bindings=bindings, allowances_ns=allowances)
        self.window = campaign.Window(root=self.directory/'window', budget=budget)
        self.addCleanup(self.window.close)
        cpus = tuple(sorted(os.sched_getaffinity(0))[:2])
        self.author = operator.parallel.Resources(cpus, self.limits('source_author'))
        self.verification = operator.parallel.Resources(cpus, self.limits('source_verify'))
        self.source_limits = operator.SourceLimits(8*72*128, 16*1024**2, 2048, 4096, 30*NS, 16)
        self.namespace_sha = hashlib.sha256(b'SOFTWARE-independent-qualified-namespace-grant').hexdigest()

    def limits(self, stage):
        return pool.Limits(512*1024**2, 30, 128, 512*1024**2, 5*NS, self.window.deadline(stage))

    def phase(self, **changes):
        arguments = dict(window=self.window, declaration=self.document, author_resources=self.author,
                         verification_resources=self.verification, source_limits=self.source_limits,
                         namespace_admission_sha256=self.namespace_sha)
        arguments.update(changes)
        phase = operator._SourcePhase(operator._TOKEN, **arguments)
        self.addCleanup(phase.close)
        return phase

    def read(self, phase, name):
        return json.loads((phase.root/name).read_bytes())

    def assert_no_retry(self, phase, execute):
        count = execute.call_count
        with self.assertRaisesRegex(operator.Error, 'consumed'):
            with phase.open():
                self.fail('a consumed phase yielded another owner')
        self.assertEqual(execute.call_count, count)


class PreflightTests(SourceFixture, unittest.TestCase):
    def test_cleared_record_cache_cannot_adopt_changed_input_or_mint_publication(self):
        phase = self.phase()
        original_inventory = operator._RECORDS[phase]
        phase._records.clear()
        path = phase.root/'author-jobs.json'
        jobs = json.loads(path.read_bytes())
        jobs[0]['maximum_count'] += 1
        path.chmod(0o600)
        path.write_bytes(operator.archive.canonical(jobs))
        path.chmod(0o400)
        with patch.object(pool, 'execute') as execute:
            with self.assertRaisesRegex(operator.Error, 'publication inventory changed'):
                phase._save('adopted.json', dict(software=True), stage='preflight')
            self.assertFalse((phase.root/'adopted.json').exists())
            with self.assertRaisesRegex(operator.Error, 'publication inventory changed'):
                with phase.open():
                    self.fail('cleared custody cache admitted changed author jobs')
            execute.assert_not_called()
        self.assertEqual(operator._RECORDS[phase], original_inventory)
        self.assertFalse(phase.bank.exists())
        self.assertTrue(phase.closed)

    def test_foreign_thread_cannot_consume_poison_or_close_original_phase(self):
        phase = self.phase()
        original_fd = phase._fd
        errors = []

        def foreign():
            try:
                with phase.open():
                    errors.append(AssertionError('foreign thread obtained source owner'))
            except BaseException as error:
                errors.append(error)
            try:
                phase.close()
            except BaseException as error:
                errors.append(error)

        with patch.object(pool, 'execute') as execute:
            thread = threading.Thread(target=foreign)
            thread.start()
            thread.join(3)
            self.assertFalse(thread.is_alive())
            execute.assert_not_called()
        self.assertEqual(len(errors), 2)
        for error in errors:
            self.assertIsInstance(error, operator.Error)
            self.assertIn('PID/thread', str(error))
        self.assertFalse(phase.used)
        self.assertFalse(phase.failed)
        self.assertFalse(phase.closed)
        self.assertEqual(phase._fd, original_fd)
        self.assertEqual(os.fstat(original_fd).st_ino, phase.root.stat().st_ino)
        self.assertFalse(phase.bank.exists())
        phase._check('preflight')

    def test_publication_write_and_close_faults_preserve_first_error_and_cleanup_note(self):
        phase = self.phase()
        original_inventory = operator._RECORDS[phase]
        primary = OSError('SOFTWARE first publication write failure')
        write_actual, close_actual = operator.os.write, operator.os.close
        writers, close_faults = [], []

        def write_then_fail(fd, data):
            writers.append(fd)
            write_actual(fd, data[:1])
            raise primary

        def close_then_fail(fd):
            close_actual(fd)
            if fd in writers:
                close_faults.append(fd)
                raise OSError('SOFTWARE secondary publication close failure')

        with patch.object(operator.os, 'write', side_effect=write_then_fail), \
             patch.object(operator.os, 'close', side_effect=close_then_fail), \
             patch.object(pool, 'execute') as execute:
            with self.assertRaises(OSError) as raised:
                phase._save('fault.json', dict(software=True), stage='preflight')
            execute.assert_not_called()
        self.assertIs(raised.exception, primary)
        self.assertEqual(len(writers), 1)
        self.assertEqual(close_faults, writers)
        self.assertTrue(any('SOFTWARE secondary publication close failure' in note
                            for note in primary.__notes__))
        self.assertEqual((phase.root/'fault.json').read_bytes(), b'{')
        self.assertNotIn('fault.json', phase._records)
        self.assertEqual(operator._RECORDS[phase], original_inventory)
        self.assertFalse(phase.bank.exists())

    def test_shifted_author_and_verification_cutoffs_reject_before_source_root(self):
        for field, resources in (('author_resources', self.author),
                                 ('verification_resources', self.verification)):
            shifted = replace(resources, limits=replace(resources.limits,
                                                       deadline_ns=resources.limits.deadline_ns+1))
            with self.subTest(field=field), patch.object(pool, 'execute') as execute:
                with self.assertRaisesRegex(operator.Error, 'original cumulative cutoff'):
                    self.phase(**{field: shifted})
                execute.assert_not_called()
                self.assertFalse((self.window.root/'sources').exists())

    def test_whole_bank_pair_and_vector_bounds_reject_before_source_root(self):
        for field, value in (('maximum_source_bytes', 8*72*128-1),
                             ('maximum_sealed_pair_bytes', 2047), ('maximum_vector_bytes', 3071)):
            with self.subTest(field=field), patch.object(pool, 'execute') as execute:
                with self.assertRaisesRegex(operator.Error, 'ceiling'):
                    self.phase(source_limits=replace(self.source_limits, **{field: value}))
                execute.assert_not_called()
                self.assertFalse((self.window.root/'sources').exists())

    def test_mutated_frozen_declaration_is_rejected_before_author(self):
        phase = self.phase()
        phase.declaration['platform_id'] += '-changed'
        with patch.object(pool, 'execute') as execute:
            with self.assertRaisesRegex(operator.Error, 'frozen source preparation changed'):
                with phase.open():
                    self.fail('mutated declaration yielded an owner')
            execute.assert_not_called()
        self.assertFalse(phase.bank.exists())
        self.assertTrue(phase.closed)

    def test_changed_durable_jobs_are_rejected_before_author(self):
        phase = self.phase()
        path = phase.root/'author-jobs.json'
        jobs = json.loads(path.read_bytes())
        jobs[0]['maximum_count'] += 1
        path.chmod(0o600)
        path.write_bytes(operator.archive.canonical(jobs))
        path.chmod(0o400)
        with patch.object(pool, 'execute') as execute:
            with self.assertRaisesRegex(operator.Error, 'record changed'):
                with phase.open():
                    self.fail('changed durable jobs yielded an owner')
            execute.assert_not_called()
        self.assertFalse(phase.bank.exists())

    def test_lifetime_is_original_cumulative_window_and_cannot_be_shifted(self):
        phase = self.phase()
        snapshot = self.window.snapshot()
        self.assertEqual(phase._until, snapshot['campaign_deadline_monotonic_ns'])
        self.assertEqual(phase._until, min(snapshot['end_monotonic_ns'], snapshot['target_monotonic_ns']))
        self.assertLessEqual(self.window.deadline('external_exit_publication'), phase._until)
        self.assertEqual(phase._author_end, snapshot['started_monotonic_ns']+180*NS)
        self.assertEqual(phase._verify_end, snapshot['started_monotonic_ns']+300*NS)
        phase._until += 1
        with patch.object(pool, 'execute') as execute:
            with self.assertRaisesRegex(operator.Error, 'frozen source preparation changed'):
                with phase.open():
                    self.fail('shifted lifetime yielded an owner')
            execute.assert_not_called()

    def test_saved_window_and_wrong_token_cannot_construct_actual_phase(self):
        with self.assertRaisesRegex(operator.Error, 'actual original campaign Window'):
            self.phase(window=self.window.snapshot())
        with self.assertRaisesRegex(operator.Error, 'no public issuer'):
            operator._SourcePhase(object(), window=self.window, declaration=self.document,
                                  author_resources=self.author, verification_resources=self.verification,
                                  source_limits=self.source_limits, namespace_admission_sha256=self.namespace_sha)
        self.assertFalse((self.window.root/'sources').exists())


class RootStandIntegrationTests(SourceFixture, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            model = pool.supervisor.ProcfsIdentityModel()
            model.verify_stable()
        except (OSError, pool.supervisor.SupervisorError) as error:
            if os.geteuid() == 0:
                raise
            raise unittest.SkipTest('ProcfsIdentityModel inaccessible; actual integration requires root stand') from error
        if os.geteuid() != 0:
            raise unittest.SkipTest('actual source-phase process integration requires root stand')
        if len(os.sched_getaffinity(0)) < 2:
            raise unittest.SkipTest('two available CPUs required for actual parallel source replay')
        super().setUpClass()

    def assert_cleanup(self, observation):
        self.assertTrue(observation['actual_workers_reaped'])
        audit = observation['observed_cleanup']
        self.assertEqual(audit['returncode'], 0)
        self.assertTrue(audit['leader_reaped'])
        self.assertTrue(audit['process_group_gone'])
        self.assertFalse(audit['descendants_detected_after_leader_exit'])

    def test_retained_bank_is_copied_and_replayed_without_an_author(self):
        import stat
        import stage18_demo_retained_sources_v1 as retained
        original_fstat=os.fstat
        class AncestorStat:
            def __init__(self,value):self.value=value
            def __getattr__(self,name):return 0 if name=='st_uid' else getattr(self.value,name)
        def mapped_fstat(descriptor):
            value=original_fstat(descriptor)
            if stat.S_ISDIR(value.st_mode) and value.st_uid==65534:return AncestorStat(value)
            return value
        with patch.object(owned.provenance,'_expected',side_effect=software_expected):
            phase=self.phase()
            with phase.open():pass
            author_hash=hashlib.sha256((phase.root/'author-complete.json').read_bytes()).hexdigest()
            with patch.object(os,'fstat',side_effect=mapped_fstat):
                bank=retained.RetainedBank(phase.root,self.document,author_hash,time.monotonic_ns()+60*NS)
                budget=campaign.prepare(bindings=dict(self.window.snapshot()['budget']['bindings']),
                    allowances_ns=dict(self.window.snapshot()['budget']['allowances_ns']))
                replacement=campaign.Window(root=self.directory/'replacement',budget=budget)
                self.addCleanup(replacement.close)
                source=operator._SourcePhase(operator._TOKEN,window=replacement,declaration=self.document,
                    author_resources=operator.parallel.Resources(self.author.cpus,self.limits_for(replacement,'source_author')),
                    verification_resources=operator.parallel.Resources(self.author.cpus,self.limits_for(replacement,'source_verify')),
                    source_limits=self.source_limits,namespace_admission_sha256=self.namespace_sha,retained_bank=bank)
                self.addCleanup(source.close)
                execute=pool.execute
                def no_author(operation,*arguments,**options):
                    self.assertNotEqual(operation,'AUTHOR_SCHEDULES')
                    return execute(operation,*arguments,**options)
                with patch.object(pool,'execute',side_effect=no_author):
                    with source.open() as owner:
                        self.assertEqual(owner.proof()['source_count'],72)
                        self.assertFalse(self.read(source,'author-complete.json')['source_generation_performed_here'])
                        self.assertEqual(len(list(source.bank.iterdir())),216)
                        for path in source.bank.iterdir():self.assertEqual(path.read_bytes(),(phase.bank/path.name).read_bytes())
                bank.check(time.monotonic_ns()+60*NS)

    def limits_for(self,window,stage):
        return pool.Limits(512*1024**2,30,128,512*1024**2,5*NS,window.deadline(stage))

    def test_all72_actual_authors_single_parallel_replay_same_owner_pairs_and_close(self):
        with patch.object(owned.provenance, '_expected', side_effect=software_expected), \
             patch.object(pool, 'execute', wraps=pool.execute) as execute, \
             patch.object(owned, 'verified_bank', wraps=owned.verified_bank) as factory, \
             patch.object(owned.provenance, 'verify_source_bank', side_effect=AssertionError('serial replay forbidden')):
            phase = self.phase()
            self.assertEqual(self.read(phase, 'declaration.json'), self.document)
            self.assertEqual(self.read(phase, 'author-jobs.json'), phase._jobs)
            preparation = self.read(phase, 'preparation.json')
            self.assertEqual(preparation['namespace_admission_sha256'], self.namespace_sha)
            self.assertEqual(preparation['source_count'], 72)
            with phase.open() as owner:
                self.assertIs(type(owner), owned._Owner)
                self.assertIs(phase._owner, owner)
                self.assertEqual(len(list(phase.bank.iterdir())), 216)
                authored = self.read(phase, 'author-complete.json')
                verified = self.read(phase, 'verified-bank.json')
                self.assert_cleanup(authored['actual_process_observation'])
                self.assert_cleanup(verified['actual_verification_process_observation'])
                self.assertEqual(len(authored['authored']), 72)
                self.assertEqual(verified['proof'], owner.proof())
                self.assertEqual(verified['report'], json.loads(owner.report()))
                self.assertEqual(verified['proof']['valid_until_monotonic_ns'],
                                 self.window.snapshot()['campaign_deadline_monotonic_ns'])
                for record, expected in zip(authored['authored'], phase._expected, strict=True):
                    for field in ('source_ordinal', 'block_id', 'context_id', 'phase'):
                        self.assertEqual(record[field], expected[field])
                    for kind in ('binary', 'envelope', 'derivation'):
                        path = Path(record[kind]['path'])
                        self.assertEqual(path.parent, phase.bank)
                        self.assertEqual(path.stat().st_mode & 0o777, 0o400)
                        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), record[kind]['sha256'])
                for ordinal in range(0, 72, 2):
                    with owner.pair(ordinal, deadline_ns=time.monotonic_ns()+20*NS) as pair:
                        self.assertIs(pair._owner, owner)
                        request, fds = pair.native_input(deadline_ns=pair.deadline_ns)
                        self.assertEqual([row['source_ordinal'] for row in request['sources']], [ordinal, ordinal+1])
                        for row, fd in zip(request['sources'], fds, strict=True):
                            payload = Path(authored['authored'][row['source_ordinal']]['binary']['path']).read_bytes()
                            self.assertEqual(os.pread(fd, len(payload)+1, 0), payload)
                    for fd in fds:
                        with self.assertRaises(OSError):
                            os.fstat(fd)
                copied = json.loads(owner.report())
                with self.assertRaisesRegex(owned.Error, 'only whole-bank verification'):
                    owned._Owner(object(), self.document, copied, {}, ())
                until = owner.proof()['valid_until_monotonic_ns']
                with patch.object(owned.time, 'monotonic_ns', return_value=until):
                    with self.assertRaises(ValueError):
                        owner.proof()
            self.assertEqual([call.args[0] for call in execute.call_args_list],
                             ['AUTHOR_SCHEDULES', 'VERIFY_SCHEDULES'])
            factory.assert_called_once()
            self.assertIs(factory.call_args.kwargs['verification_resources'], self.verification)
            self.assert_no_retry(phase, execute)
        self.assertTrue(phase.closed)
        self.assertFalse(phase.failed)
        self.assertTrue(owner._closed)
        self.assertFalse(owner._held)
        self.assertIsNone(owner._active)
        with self.assertRaises(owned.Error):
            owner.proof()
        closed = self.read(phase, 'bank-closed.json')
        self.assertTrue(closed['actual_source_owner_closed'])
        self.assertEqual(closed['source_bank_report_sha256'], verified['proof']['source_bank_report_sha256'])
        self.assertFalse((phase.root/'failure.json').exists())

    def test_unpatched_scientific_rate_count_failure_keeps_prefix_and_never_retries(self):
        phase = self.phase()
        with patch.object(pool, 'execute', wraps=pool.execute) as execute:
            with self.assertRaises(pool.Error) as raised:
                with phase.open():
                    self.fail('scientific rates unexpectedly fitted SOFTWARE caps')
            self.assertEqual([call.args[0] for call in execute.call_args_list], ['AUTHOR_SCHEDULES'])
            self.assert_no_retry(phase, execute)
        self.assertTrue(raised.exception.audit['leader_reaped'])
        self.assertTrue(raised.exception.audit['process_group_gone'])
        self.assertTrue(list(phase.bank.glob('*.u64be')))
        self.assertFalse((phase.root/'author-complete.json').exists())
        self.assertFalse((phase.root/'verified-bank.json').exists())
        self.assertIn('count', str(raised.exception).lower())
        self.assertEqual(self.read(phase, 'failure.json')['failure'], str(raised.exception)[:4096])
        self.assertTrue(phase.failed)
        self.assertTrue(phase.closed)

    def test_actual_verifier_failure_keeps_all216_original_files(self):
        execute_actual = pool.execute
        before = {}
        audits = []

        def fail_replay(operation, jobs, **kwargs):
            if operation == 'VERIFY_SCHEDULES':
                before.update({p.name: p.read_bytes() for p in phase.bank.iterdir()})
                jobs = copy.deepcopy(jobs)
                jobs[0]['expected']['master_seed_hex'] = 'f'*64
            try:
                return execute_actual(operation, jobs, **kwargs)
            except pool.Error as error:
                audits.append(error.audit)
                raise

        with patch.object(owned.provenance, '_expected', side_effect=software_expected):
            phase = self.phase()
            with patch.object(pool, 'execute', side_effect=fail_replay) as execute:
                with self.assertRaises(owned.Error):
                    with phase.open():
                        self.fail('failed accepted replay yielded an owner')
                self.assertEqual([call.args[0] for call in execute.call_args_list],
                                 ['AUTHOR_SCHEDULES', 'VERIFY_SCHEDULES'])
                self.assert_no_retry(phase, execute)
        self.assertEqual(len(before), 216)
        self.assertEqual(len(audits), 1)
        self.assertTrue(audits[0]['leader_reaped'])
        self.assertTrue(audits[0]['process_group_gone'])
        self.assertEqual(before, {p.name: p.read_bytes() for p in phase.bank.iterdir()})
        self.assertTrue((phase.root/'author-complete.json').exists())
        self.assertTrue((phase.root/'failure.json').exists())
        self.assertFalse((phase.root/'verified-bank.json').exists())
        self.assertIsNone(phase._owner)

    def test_late_original_epoch_change_is_retained_and_cannot_publish_closed_success(self):
        with patch.object(owned.provenance, '_expected', side_effect=software_expected):
            phase = self.phase()
            with self.assertRaisesRegex(owned.Error, 'original source changed') as raised:
                with phase.open() as owner:
                    record = self.read(phase, 'author-complete.json')['authored'][0]['binary']
                    path = Path(record['path'])
                    original = path.read_bytes()
                    before = path.stat()
                    # Preserve the actual accepted bytes and protected mode;
                    # only the original's epoch changes late in downstream work.
                    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns+1))
                    changed = operator.campaign._stamp(path.stat())
                    self.assertNotEqual(changed, operator.campaign._stamp(before))
            self.assertTrue(owner._closed)
            self.assertFalse(owner._held)
            self.assertIsNone(owner._active)
            self.assertTrue(phase.closed)
            self.assertTrue(phase.failed)
            self.assertEqual(len(list(phase.bank.iterdir())), 216)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(operator.campaign._stamp(path.stat()), changed)
            self.assertEqual(self.read(phase, 'failure.json')['failure'], str(raised.exception))
            self.assertTrue((phase.root/'verified-bank.json').exists())
            self.assertFalse((phase.root/'bank-closed.json').exists())

    def test_body_failure_stays_primary_when_actual_owner_close_also_reports_failure(self):
        primary = RuntimeError('SOFTWARE downstream first failure')
        close_actual = owned._Owner._close

        def close_then_fail(owner):
            close_actual(owner)
            raise OSError('SOFTWARE source cleanup failure after actual close')

        with patch.object(owned.provenance, '_expected', side_effect=software_expected), ExitStack() as patches:
            phase = self.phase()
            with self.assertRaises(RuntimeError) as raised:
                with phase.open() as owner:
                    # Keep the fault installed while the outer source phase
                    # unwinds; actual accepted verification already completed.
                    patches.enter_context(patch.object(owned._Owner, '_close', close_then_fail))
                    raise primary
        self.assertIs(raised.exception, primary)
        self.assertTrue(any('SOFTWARE source cleanup failure' in note for note in primary.__notes__))
        self.assertTrue(owner._closed)
        self.assertFalse(owner._held)
        self.assertIsNone(owner._active)
        self.assertTrue(phase.closed)
        self.assertEqual(self.read(phase, 'failure.json')['failure'], str(primary))
        self.assertFalse((phase.root/'bank-closed.json').exists())


if __name__ == '__main__':
    unittest.main()
