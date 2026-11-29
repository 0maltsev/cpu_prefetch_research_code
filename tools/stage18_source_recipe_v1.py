"""Lossless shared-source recipes; provenance is metadata, not run admission.

Only prepared uint64 schedules/node orders are represented. Original logical
identities remain distinct; callers authenticate their expected source hashes.
No discovery, automatic deduplication, file access, release or deletion occurs.
"""
import hashlib
import itertools

import stage18_cold_archive_v1 as archive

SCHEMA = 'cpu-prefetch-stage18-source-recipe/1'
PROFILE = 'STAGE18-SHARED-IMMUTABLE-SOURCE-BYTES-v1'
FORMATS = ('SCHEDULE-DEADLINES-U64LE-v1', 'NODEORDER-U64LE-v1')
CONTEXTS = frozenset('_'.join(parts) for parts in itertools.product(
    ('NEAR', 'FAR'), ('L2', 'LLC', 'BEYOND_LLC'), ('L025', 'L050', 'L075')))


def need(value, message):
    archive.need(value, 'shared source: '+message)


def text(value, label):
    need(type(value) is str and 0 < len(value.encode('utf-8')) <= 4096,
         'bounded '+label+' required')


def identity(value):
    need(type(value) is dict and set(value) == {
        'artifact_id', 'canonical_format', 'size_bytes', 'sha256', 'run_id',
        'phase', 'context_id', 'parent_plan_sha256'}, 'identity fields')
    text(value['artifact_id'], 'artifact identity')
    need(value['canonical_format'] in FORMATS, 'source format unsupported')
    archive.uint(value['size_bytes'], 'source size');archive.sha(value['sha256'])
    need(value['size_bytes'] % 8 == 0, 'whole uint64 source bytes required')
    need(type(value['context_id']) is str and value['context_id'] in CONTEXTS,
         'registered source context required')
    archive.sha(value['parent_plan_sha256'])
    if value['canonical_format'] == FORMATS[0]:
        text(value['run_id'], 'schedule run identity')
        need(value['phase'] in ('warmup', 'measurement'), 'schedule phase required')
    else:
        need(value['run_id'] is None and value['phase'] is None, 'node-order phase identity')
    return value


def dependency(value, profile):
    need(type(value) is dict and set(value) == {
        'schema_version', 'profile', 'reconstruction_profile', 'identity',
        'payload', 'prior_validation', 'release_authority', 'phase18_authority'}
        and value['schema_version'] == SCHEMA
        and value['reconstruction_profile'] == PROFILE
        and archive.canonical(value['profile']) == archive.canonical(profile)
        and value['release_authority'] is False and value['phase18_authority'] is False,
        'recipe fields/profile differ')
    target = identity(value['identity'])
    ref = value['payload']
    need(type(ref) is dict and ref.get('kind') == 'objects', 'direct archive dependency required')
    payload = archive.check_identity(ref['identity'])
    need(payload['encoding'] == 'bytes' and payload['worker'] is None
         and all(payload[k] == target[k] for k in ('canonical_format', 'size_bytes', 'sha256')),
         'canonical source dependency differs')
    prior = value['prior_validation']
    need(type(prior) is dict and set(prior) == {'record_id', 'size_bytes', 'sha256'},
         'named prior validation binding required')
    text(prior['record_id'], 'prior validation record')
    archive.uint(prior['size_bytes'], 'prior validation size');archive.sha(prior['sha256'])
    need(prior['size_bytes'] > 0, 'nonempty prior validation record required')
    return ref


def reconstruct(value, blocks, *, deadline_ns):
    target = identity(value['identity']);digest = hashlib.sha256();size = 0
    for block in blocks:
        archive.before(deadline_ns)
        need(type(block) is bytes and 0 < len(block) <= archive.MAX_BLOCK, 'bounded source block required')
        size += len(block);need(size <= target['size_bytes'], 'source exceeds target')
        digest.update(block);yield block
    need(size == target['size_bytes'] and digest.hexdigest() == target['sha256'],
         'complete canonical source binding differs')
    archive.before(deadline_ns)
