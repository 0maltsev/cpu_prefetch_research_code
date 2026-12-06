"""D384 byte-exact cold accelerators over the immutable original S180 package.

Only a newly pinned implementation profile uses these hooks. Historical archive
headers/profiles are not changed, and this component grants no measurement.
"""
import ast
import base64
import hashlib
import os
from pathlib import Path
import re
import subprocess

import stage17_s180_archive_bundle_profile_v1 as original

archive = original.archive
base = original.base
PROFILE_PATH = original.PROFILE_PATH
MANIFEST_PATH = original.MANIFEST_PATH
SCHEMA = 'cpu-prefetch-stage17-s180-archive-package/2'
BASELINE_MANIFEST = dict(path=MANIFEST_PATH, size_bytes=5941,
    sha256='5ac1524cc557d57d4d7216949812c875be8c8e5b3e7b976d7b9f4a33f688973c')
ADDED = frozenset(('stage17_archive_inverse_native_v1', 'stage17_archive_inverse_image_v1',
    'stage17_archive_canonical_fast_v1', 'stage17_archive_metadata_fast_v1',
    'stage17_archive_metadata_fast_v2', 'stage17_archive_inventory_native_v1',
    'stage17_archive_inventory_image_v1'))
PATCH = (b'\n\n# D252: cold byte-exact native inverse; all verifier checks stay above.\n'
    b'from stage17_archive_inverse_native_v1 import inverse_columns as inverse_columns\n'
    b'from stage17_archive_canonical_fast_v1 import canonical as canonical\n')
CUSTODY_PATCH = (b'\n\n# D252: private cold metadata class; every quota observation remains live.\n'
    b'from stage17_archive_metadata_fast_v1 import make_store_class as _d252_make_store_class\n'
    b'ProgramStore = _d252_make_store_class(base=ProgramStore)\n'
    b'\n\n# D253: full fresh native inventory and bounded metadata reads.\n'
    b'from stage17_archive_inventory_native_v1 import make_store_class as _d253_inventory_store\n'
    b'ProgramStore = _d253_inventory_store(base=ProgramStore)\n')
IMAGES = dict(stage17_archive_inverse_image_v1=(15384,
    '3aff20a92b35eadb698cdb0bb28707d903952edbd2649f24f84edceacd8225d3'),
    stage17_archive_inventory_image_v1=(25104,
    '3187d8a5d86deecb440af4468f80e31149e7a4fa0c8c23f4a3decc3cf46d2071'))
require = original.require


def image_binding(raw, expected):
    require(type(raw) is bytes and 0 < len(raw) <= 2*1024**2, 'finite generated image source required')
    tree = ast.parse(raw)
    require(len(tree.body) == 4 and isinstance(tree.body[0], ast.Expr)
        and isinstance(tree.body[0].value, ast.Constant), 'generated image grammar')
    values = {}
    for node, name in zip(tree.body[1:], ('IMAGE_SIZE_BYTES', 'IMAGE_SHA256', 'IMAGE_B85'), strict=True):
        require(isinstance(node, ast.Assign) and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name) and node.targets[0].id == name,
            'generated image assignments')
        values[name] = ast.literal_eval(node.value)
    require(type(values['IMAGE_B85']) is bytes, 'generated image payload type')
    image = base64.b85decode(values['IMAGE_B85'])
    require(image[:4] == b'\x7fELF' and (len(image), hashlib.sha256(image).hexdigest()) == expected
        and (values['IMAGE_SIZE_BYTES'], values['IMAGE_SHA256']) == expected,
        'exact previously qualified native image differs')
    return dict(size_bytes=len(image), sha256=expected[1])


def verify_delta(*, baseline_root, bundle_root, runtime_root):
    """No changed original body, dependency, option, image or omitted S180 charge."""
    old = original.verify_profile(bundle_root=baseline_root, runtime_root=runtime_root)
    new = original.verify_profile(bundle_root=bundle_root, runtime_root=runtime_root)
    for key in ('encoder', 'python', 'zstd_library', 'options'):
        require(new[key] == old[key], 'cold codec dependency/options changed: ' + key)
    old_names = {r['module'] for r in old['source_closure']}
    new_names = {r['module'] for r in new['source_closure']}
    require(new_names == old_names | ADDED and not old_names & ADDED,
            'exact seven-member cold support addition required')
    for name in sorted(old_names):
        before = base.regular(baseline_root, 'tools/' + name + '.py').read_bytes()
        after = base.regular(bundle_root, 'tools/' + name + '.py').read_bytes()
        suffix = PATCH if name == 'stage17_formal_archive_v1' else (
            CUSTODY_PATCH if name == 'stage17_formal_archive_custody_v1' else b'')
        require(after == before + suffix, 'original cold source body differs: ' + name)
    return {name: image_binding(base.regular(bundle_root, 'tools/' + name + '.py').read_bytes(), expected)
            for name, expected in IMAGES.items()}


def verify_package(*, bundle_root, runtime_root, expected_manifest):
    root = base.explicit_root(bundle_root)
    require(base.binding(root, MANIFEST_PATH) == expected_manifest, 'externally pinned manifest differs')
    doc = archive.parse_json(base.regular(root, MANIFEST_PATH).read_bytes())
    require(doc['schema_version'] == SCHEMA and doc['source_dirty'] is False
        and re.fullmatch('[0-9a-f]{40}', doc['source_revision']), 'clean D384 package identity required')
    baseline = base.explicit_root(doc['baseline_bundle_root'])
    old = original.verify_package(bundle_root=baseline, runtime_root=runtime_root,
                                  expected_manifest=BASELINE_MANIFEST)
    require(set(doc) == set(old) | {'baseline_bundle_root', 'baseline_manifest', 'native_images'},
            'exact D384 manifest field set required')
    require(doc['baseline_manifest'] == BASELINE_MANIFEST, 'original component provenance differs')
    for key in ('blueprint_sha256', 'approval_sha256', 'runtime_python', 'scope',
                'native_worker_included', 'stand_qualification_performed', 'operational_window_started',
                'execution_authority', 'phase18_authority'):
        require(doc[key] == old[key], 'original component scope differs: ' + key)
    paths = sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and p.name != MANIFEST_PATH)
    require(not any(p.is_symlink() for p in root.rglob('*')), 'symlink package member')
    require(set(paths) == {row['path'] for row in old['files']}
        | {'tools/' + name + '.py' for name in ADDED}
        | {'tools/stage17_s180_archive_bundle_profile_v2.py'}, 'unexpected component member')
    require(doc['files'] == [base.binding(root, name) for name in paths], 'exact component membership/bytes differ')
    profile = original.verify_profile(bundle_root=root, runtime_root=runtime_root)
    require(doc['archive_profile'] == base.binding(root, PROFILE_PATH)
        and doc['runtime_python'] == profile['python'], 'new profile manifest binding differs')
    require(doc['native_images'] == verify_delta(baseline_root=baseline, bundle_root=root, runtime_root=runtime_root),
            'native image provenance differs')
    return doc


def create_package(*, repository_root, baseline_root, bundle_root, runtime_root, image_sources):
    repo = base.explicit_root(repository_root)
    require(not subprocess.check_output(['git', '-C', str(repo), 'status', '--porcelain']),
            'clean source commit required')
    revision = subprocess.check_output(['git', '-C', str(repo), 'rev-parse', 'HEAD'], text=True).strip()
    baseline = base.explicit_root(baseline_root)
    old = original.verify_package(bundle_root=baseline, runtime_root=runtime_root,
                                  expected_manifest=BASELINE_MANIFEST)
    root = Path(bundle_root)
    require(not os.path.lexists(root), 'fresh exclusive component directory required')
    root.mkdir(mode=0o700)
    for row in old['files']:
        if row['path'] == PROFILE_PATH:
            continue
        original._copy_exclusive(base.regular(baseline, row['path']), root / row['path'])
    for name in sorted(ADDED):
        target = root / 'tools' / (name + '.py')
        if name in IMAGES:
            raw = Path(image_sources[name]).read_bytes()
            image_binding(raw, IMAGES[name])
        else:
            raw = subprocess.check_output(['git', '-C', str(repo), 'show', revision + ':tools/' + name + '.py'])
        with target.open('xb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        target.chmod(0o444)
    for name, patch in (('stage17_formal_archive_v1', PATCH), ('stage17_formal_archive_custody_v1', CUSTODY_PATCH)):
        path = root / 'tools' / (name + '.py')
        path.chmod(0o600)
        with path.open('ab') as stream:
            stream.write(patch); stream.flush(); os.fsync(stream.fileno())
        path.chmod(0o444)
    original._copy_exclusive(repo / 'tools/stage17_s180_archive_bundle_profile_v2.py',
                             root / 'tools/stage17_s180_archive_bundle_profile_v2.py')
    profile = original.build_profile(bundle_root=root, runtime_root=runtime_root, window_log=22)
    path = root / PROFILE_PATH; path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as stream:
        stream.write(base.canonical(profile)); stream.flush(); os.fsync(stream.fileno())
    path.chmod(0o444)
    images = verify_delta(baseline_root=baseline, bundle_root=root, runtime_root=runtime_root)
    require(not subprocess.check_output(['git', '-C', str(repo), 'status', '--porcelain']),
            'source changed during package assembly')
    paths = sorted(p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file())
    doc = {**old, 'schema_version': SCHEMA, 'source_revision': revision,
        'archive_profile': base.binding(root, PROFILE_PATH),
        'files': [base.binding(root, name) for name in paths], 'baseline_bundle_root': str(baseline),
        'baseline_manifest': BASELINE_MANIFEST, 'native_images': images}
    with (root / MANIFEST_PATH).open('xb') as stream:
        stream.write(base.canonical(doc)); stream.flush(); os.fsync(stream.fileno())
    (root / MANIFEST_PATH).chmod(0o444)
    verify_package(bundle_root=root, runtime_root=runtime_root,
                   expected_manifest=base.binding(root, MANIFEST_PATH))
    return doc


load_profile = original.load_profile
