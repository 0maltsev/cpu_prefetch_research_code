"""One prospective D532 selection. Run from repository root with qualified Python."""
import hashlib
import hmac
import itertools
import json
import os
from pathlib import Path
import resource
import signal
import struct
import time

import stage18_demo_input_v1 as inputs
import stage18_demo_operator_v1 as operator
import stage18_pilot_arena_v1 as arena

ROOT = Path('config/stage18/candidates')
PRIOR = ROOT / 'demo360-20261202-01'
OUT = ROOT / 'demo360-d532-20261205'
RECEIPTS = Path(__file__).resolve().parent
LIMIT = 64 * 1024**2
canonical = inputs.prior.archive.canonical
sha = lambda data: hashlib.sha256(data).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def publish(path, data):
    if sum(f.stat().st_size for d in (RECEIPTS, OUT) for f in d.iterdir() if f.is_file()) + len(data) > LIMIT:
        raise ValueError('prospective metadata budget exceeded')
    with path.open('xb') as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def seed_pair(key, index):
    return [dict(block_id=block, seed_hex=hmac.digest(
        key, b'STAGE18-D532-BLOCK-SEED-v1\0' + struct.pack('>IB', index, b), 'sha256').hex())
        for b, block in enumerate(inputs.BLOCK_IDS)]


def namespaces(d):
    return set(d['randomization']['namespaces'] + [s['namespace_id'] for s in d['schedules']] +
               [c[k] for c in d['shared_contexts'] for k in ('arena_namespace', 'node_order_namespace')])


def aliases(d, key):
    return {row[key] for row in d['run_id_encoding']['aliases']}


def inspect_context(d, context, g, deadline):
    i = context['shared_context_ordinal']
    members = [r for r in d['captures'] if r['shared_context_ordinal'] == i]
    treatments = itertools.product(('H0', 'H1'), ('R0', 'R1', 'R2', 'L0', 'L1'), ('L025', 'L050', 'L075'))
    require(len(members) == 30 and {(r['requested_hardware_state'], r['package'], r['load_level']) for r in members}
            == set(treatments), 'context treatment product differs')
    for r in members:
        require(all(r[k] == context[k] for k in ('block_id', 'placement', 'working_set_class', 'arena_namespace',
                                                   'node_order_namespace')), 'paired context aliases differ')
    seed = d['block_inputs'][i // 6]
    require(seed['block_id'] == context['block_id'], 'unpaired block seed')
    n = g['capacity'] + 1
    nodes = arena._shuffle(n, seed['seed_hex'], context['node_order_namespace'], 'node-order', deadline)
    pattern = arena._pattern(nodes, g['cache_line_bytes'], g['base_page_bytes'], deadline)
    frame = arena.common.field
    def initial(domain):
        return hashlib.sha256(frame(domain) + frame(struct.pack('>Q', n)))
    ordered = initial(b'cpu-prefetch/ordered-index-sha256/v1')
    deltas = initial(b'cpu-prefetch/address-delta-sha256/v1')
    raw = hashlib.sha256()
    seen = bytearray(n)
    for j, v in enumerate(nodes):
        if j % 4096 == 0:
            arena.before(deadline)
        require(0 <= v < n and not seen[v], 'node stream is not a permutation')
        seen[v] = 1
        ordered.update(frame(struct.pack('>Q', v)))
        deltas.update(frame(struct.pack('>q', (nodes[(j+1) % n] - v) * g['cache_line_bytes'])))
        raw.update(struct.pack('<Q', v))
    require(len(nodes) == n and all(seen), 'incomplete permutation')
    return dict(shared_context_ordinal=i, block_id=seed['block_id'], geometry=g,
                node_order_namespace=context['node_order_namespace'], pattern=pattern,
                node_order_sha256=raw.hexdigest(), ordered_index_sha256=ordered.hexdigest(),
                address_delta_sha256=deltas.hexdigest(), paired_execution_ordinals=[r['execution_ordinal'] for r in members],
                passed=max(pattern['adjacent_line_transition_count'], pattern['modal_nonzero_delta_count']) * 100 <= n)


def main():
    start = time.monotonic_ns()
    deadline = start + 7200 * 10**9
    signal.alarm(7200)
    resource.setrlimit(resource.RLIMIT_AS, (1024**3, 1024**3))
    old_bytes = (PRIOR / 'declaration.json').read_bytes()
    require(sha(old_bytes) == '60ab5fd45823df29ff18baa288642585287ea1aea2ed98398098a450b993df97', 'old declaration differs')
    old = json.loads(old_bytes)
    plan_bytes = (ROOT / 'demo360-restart13-20261205/service-plan.json').read_bytes()
    require(sha(plan_bytes) == 'd14b8e70a1df693f9ba53023961f2baace36598d1bd32850257bc89d36275ebb', 'geometry plan differs')
    OUT.mkdir(exist_ok=True)
    publish(RECEIPTS / 'selection-start.json', canonical(dict(amendment='869a131c', utc_start_ns=time.time_ns())))
    key = os.getrandom(32)
    require(len(key) == 32, 'short entropy draw')
    publish(OUT / 'entropy.json', canonical(dict(method='D532-HMAC-SHA256', master_key_hex=key.hex(),
                                                  source='one Linux getrandom(32) call')))
    for index in range(8):
        seeds = seed_pair(key, index)
        candidate = inputs.build(declaration_id='DEMO360-D532-20261205-01', platform_id=old['platform_id'],
                                 build_id='DEMO-D532-01', block_inputs=seeds,
                                 source_limits=old['source_limits'], deadline_ns=deadline)
        require(len(namespaces(candidate)) == 101 and namespaces(candidate).isdisjoint(namespaces(old)), 'namespace collision')
        for k in ('run_id', 'full_run_id'):
            require(len(aliases(candidate, k)) == 720 and aliases(candidate, k).isdisjoint(aliases(old, k)), 'run ID collision')
        geometries, _ = operator.compile_requests(candidate, declared_prestate=json.loads(plan_bytes)['declared_prestate'],
                                                   deadline_ns=deadline)
        rows = []
        for c, req in zip(candidate['shared_contexts'], geometries, strict=True):
            require(c['shared_context_ordinal'] == req['shared_context_ordinal'], 'geometry ordinal differs')
            rows.append(inspect_context(candidate, c, req['requested_geometry'], deadline))
        require(sorted(j for row in rows for j in row['paired_execution_ordinals']) == list(range(360)), 'incomplete coverage')
        passed = all(row['passed'] for row in rows)
        data = canonical(candidate)
        publish(RECEIPTS / f'candidate-{index}.json', canonical(dict(index=index, block_inputs=seeds,
                declaration_sha256=sha(data), contexts=rows, passed=passed, elapsed_ns=time.monotonic_ns()-start)))
        print('Candidate', index, 'passed' if passed else 'rejected', flush=True)
        if passed:
            publish(OUT / 'declaration.json', data)
            return
    raise ValueError('D532 candidate stream exhausted')


if __name__ == '__main__':
    main()
