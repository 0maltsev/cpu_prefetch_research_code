"""Independent reference/original native/Python oracle on SOFTWARE primary rows."""
import argparse
import base64
import ctypes
import fcntl
import hashlib
import os
from pathlib import Path
import random
import struct
import sys
import time
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'tests')]
import stage18_reference_join_v1 as reference
import stage18_join_native_v1 as native
import stage18_join_reconstruction_v1 as oracle
import test_stage18_join_reconstruction_v1 as goldens


def arguments(**changes):
    result = dict(run_id='r', offered_count=3, accepted_count=2,
                  deadline_ns=time.monotonic_ns() + 20 * 10**9)
    result.update(changes)
    return result


class ReferenceTests(goldens.ReconstructionTests):
    library = native_library = None

    @classmethod
    def setUpClass(cls):
        if cls.library is None or cls.native_library is None:
            raise unittest.SkipTest('explicit reference and native images required')
        cls.raw = cls.library.read_bytes()
        cls.encoded = base64.b85encode(cls.raw)
        cls.sha = hashlib.sha256(cls.raw).hexdigest()
        cls.owner = reference.ReferenceJoiner(cls.encoded, len(cls.raw), cls.sha)
        old = cls.native_library.read_bytes()
        cls.native_owner = native.NativeJoiner(base64.b85encode(old), len(old), hashlib.sha256(old).hexdigest())
        cls.routes = (oracle.reconstruct, cls.native_owner.reconstruct, cls.owner.reconstruct)

    @classmethod
    def tearDownClass(cls):
        cls.owner.close()
        # The unchanged NativeJoiner has no close method. Retire our test's
        # explicitly owned image only after its last comparison finishes.
        import _ctypes
        _ctypes.dlclose(cls.native_owner.library._handle)
        os.close(cls.native_owner.descriptor)

    def compare(self, producers, consumers, **changes):
        outcomes = []
        kwargs = arguments(**changes)
        for route in self.routes:
            try:
                outcomes.append((True, b''.join(route(iter(producers), iter(consumers), **kwargs))))
            except ValueError:
                outcomes.append((False, None))
        self.assertEqual(outcomes[1:], [outcomes[0], outcomes[0]])
        if not outcomes[0][0]:
            raise oracle.ReconstructionError('all three implementations rejected SOFTWARE input')
        return outcomes[0][1]

    def decode(self, producers=None, consumers=None, **changes):
        return self.compare(
            [goldens.row(goldens.P0), goldens.row(goldens.PF), goldens.row(goldens.P1)]
            if producers is None else producers,
            [goldens.row(goldens.Q0), goldens.row(goldens.Q1)] if consumers is None else consumers,
            **changes)

    def test_output_is_bounded_and_batching_does_not_change_bytes(self):
        ps, cs = [], []
        for i in range(4097):
            p, c = goldens.P0.copy(), goldens.Q0.copy()
            p[0] = p[13] = c[0] = i
            ps.append(goldens.row(p))
            cs.append(goldens.row(c))
        kwargs = arguments(offered_count=4097, accepted_count=4097)
        blocks = list(self.owner.reconstruct(ps, cs, **kwargs))
        self.assertEqual([len(block) for block in blocks], [4096 * 200, 200])
        self.assertEqual(b''.join(blocks), self.compare(ps, cs, offered_count=4097, accepted_count=4097))

    def test_empty_and_full_only_consumes_both_generator_footers(self):
        full = goldens.PF.copy()
        full[0] = 0
        # A FULL row's clocks need not satisfy the accepted-row elapsed-time
        # equations. Its accepted-only columns, however, must remain zero.
        full[4] = 0
        for route in self.routes:
            for ps, offered in (([], 0), ([goldens.row(full)], 1)):
                seen = []
                def producers():
                    yield from ps
                    seen.append('producer EOF')
                def consumers():
                    yield from ()
                    seen.append('consumer EOF')
                output = b''.join(route(producers(), consumers(),
                    **arguments(offered_count=offered, accepted_count=0)))
                self.assertEqual(output, b'')
                self.assertEqual(set(seen), {'producer EOF', 'consumer EOF'})

    def test_zero_accepted_cannot_hide_extra_rows_or_failing_footer(self):
        full = goldens.PF.copy()
        full[0] = 0
        for route in self.routes:
            kwargs = arguments(offered_count=1, accepted_count=0)
            with self.assertRaises(ValueError):
                list(route([goldens.row(full)], [goldens.row(goldens.Q0)], **kwargs))
            for failing in ('producer', 'consumer'):
                def producers():
                    yield goldens.row(full)
                    if failing == 'producer':
                        raise ValueError('SOFTWARE producer footer failure')
                def consumers():
                    yield from ()
                    if failing == 'consumer':
                        raise ValueError('SOFTWARE consumer footer failure')
                with self.assertRaises(ValueError):
                    list(route(producers(), consumers(), **kwargs))

    def test_position_merge_chunk_boundaries_and_repeating_record_indices(self):
        rng = random.Random(443)
        ps, cs = [], []
        accepted = 0
        for offered in range(17001):
            p, c = goldens.P0.copy(), goldens.Q0.copy()
            p[0], p[1] = offered, offered % 7
            if rng.randrange(4) == 0:
                p[9] = p[10] = p[13] = 0
                p[14] = 1
            else:
                p[13] = c[0] = accepted
                c[1] = p[1]
                accepted += 1
                cs.append(goldens.row(c))
            ps.append(goldens.row(p))
        def chunk(rows, count):
            return [b''.join(rows[i:i + count]) for i in range(0, len(rows), count)]
        expected = self.compare(chunk(ps, 8192), chunk(cs, 8192), offered_count=len(ps), accepted_count=accepted)
        for producer_rows, consumer_rows in ((1, 257), (137, 1), (8192, 8192)):
            self.assertEqual(self.compare(chunk(ps, producer_rows), chunk(cs, consumer_rows),
                                         offered_count=len(ps), accepted_count=accepted), expected)

    def test_all_nine_elapsed_fields_reject_underflow_without_clipping(self):
        # (later primary, later column, earlier primary, earlier column).
        equations = [('p', 4, 'p', 2), ('p', 6, 'p', 4), ('p', 12, 'p', 8),
                     ('p', 10, 'p', 2), ('c', 5, 'p', 10), ('c', 7, 'c', 3),
                     ('c', 9, 'c', 5), ('c', 9, 'c', 7), ('c', 9, 'p', 2)]
        for later, li, earlier, ei in equations:
            p, c = goldens.P0.copy(), goldens.Q0.copy()
            values = dict(p=p, c=c)
            values[later][li] = values[earlier][ei] - 1
            with self.subTest(later=later, column=li), self.assertRaises(ValueError):
                self.compare([goldens.row(p)], [goldens.row(c)], offered_count=1, accepted_count=1)

    def test_uint64_maximum_observations_and_elapsed_values_are_exact(self):
        p, c = goldens.P0.copy(), goldens.Q0.copy()
        maximum = (1 << 64) - 1
        for column in (2, 4, 6, 8, 10):
            p[column] = 0
        p[12] = maximum
        for column in (3, 5, 7, 9):
            c[column] = maximum
        out = self.compare([goldens.row(p)], [goldens.row(c)], offered_count=1, accepted_count=1)
        self.assertEqual(struct.unpack_from('<24Q', out, len(goldens.PREFIX))[-1], maximum)

    def test_long_utf8_identity_respects_both_input_and_output_caps(self):
        run = 'é' * 2048
        encoded = run.encode()
        prefix_size = (4 + len(encoded) + 7) & ~7
        prefix = struct.pack('<I', len(encoded)) + encoded + bytes(prefix_size - 4 - len(encoded))
        ps, cs = [], []
        for i in range(1025):
            p, c = goldens.P0.copy(), goldens.Q0.copy()
            p[0] = p[13] = c[0] = i
            ps.append(prefix + struct.pack('<15Q', *p))
            cs.append(prefix + struct.pack('<10Q', *c))
        kwargs = arguments(run_id=run, offered_count=1025, accepted_count=1025)
        blocks = list(self.owner.reconstruct(ps, cs, **kwargs))
        self.assertTrue(all(0 < len(block) <= reference.MAX_BLOCK for block in blocks))
        self.assertEqual(b''.join(blocks), self.compare(ps, cs, run_id=run, offered_count=1025, accepted_count=1025))

    def test_bad_blocks_padding_full_fields_and_row_limits_match_all_routes(self):
        for block in (b'', goldens.row(goldens.P0) + b'x',
                      goldens.row(goldens.P0) * 8193,
                      bytes(reference.MAX_BLOCK + 1), bytearray(goldens.row(goldens.P0))):
            with self.subTest(kind=type(block)), self.assertRaises(ValueError):
                self.compare([block], [goldens.row(goldens.Q0)], offered_count=1, accepted_count=1)
        for column in (9, 10, 13):
            full = goldens.PF.copy()
            full[column] = 1
            with self.assertRaises(ValueError):
                self.decode([goldens.row(goldens.P0), goldens.row(full), goldens.row(goldens.P1)])
        bad = bytearray(goldens.row(goldens.P0))
        bad[7] = 1
        with self.assertRaises(ValueError):
            self.compare([bytes(bad)], [goldens.row(goldens.Q0)], offered_count=1, accepted_count=1)

    def test_image_marker_binding_seals_and_failed_constructor_do_not_leak(self):
        self.assertNotEqual(reference.PROFILE, native.PROFILE)
        self.assertEqual(self.owner.image_sha256, self.sha)
        self.assertEqual(self.owner.library.cpu_prefetch_stage18_reference_join_marker_v1(), reference.MARKER)
        seals = fcntl.F_SEAL_WRITE | fcntl.F_SEAL_GROW | fcntl.F_SEAL_SHRINK | fcntl.F_SEAL_SEAL
        self.assertEqual(fcntl.fcntl(self.owner.descriptor, fcntl.F_GET_SEALS) & seals, seals)
        baseline = len(os.listdir('/proc/self/fd'))
        wrong = self.native_library.read_bytes()
        cases = [(self.encoded, len(self.raw), '0' * 64),
                 (self.encoded, len(self.raw) + 1, self.sha), (b'?', 1, self.sha),
                 (base64.b85encode(wrong), len(wrong), hashlib.sha256(wrong).hexdigest())]
        for blob, size, sha in cases:
            with self.assertRaises(ValueError):
                reference.ReferenceJoiner(blob, size, sha)
        self.assertEqual(len(os.listdir('/proc/self/fd')), baseline)

    def test_corrupted_progress_and_closed_owner_cannot_produce_a_result(self):
        def corrupt(pointer):
            pointer._obj.used_producer = 999999
            pointer._obj.used_consumer = pointer._obj.written = 999999
            return 0
        with patch.object(self.owner, '_merge', side_effect=corrupt), self.assertRaises(ValueError):
            list(self.owner.reconstruct([goldens.row(goldens.P0)], [goldens.row(goldens.Q0)],
                                       **arguments(offered_count=1, accepted_count=1)))
        owner = reference.ReferenceJoiner(self.encoded, len(self.raw), self.sha)
        descriptor = owner.descriptor
        owner.close()
        owner.close()
        with self.assertRaises(OSError):
            os.fstat(descriptor)
        with self.assertRaises(ValueError):
            list(owner.reconstruct([], [], **arguments(offered_count=0, accepted_count=0)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--native-library', type=Path, required=True)
    args, remaining = parser.parse_known_args()
    ReferenceTests.library = args.library.resolve(strict=True)
    ReferenceTests.native_library = args.native_library.resolve(strict=True)
    unittest.main(argv=[sys.argv[0], *remaining])
