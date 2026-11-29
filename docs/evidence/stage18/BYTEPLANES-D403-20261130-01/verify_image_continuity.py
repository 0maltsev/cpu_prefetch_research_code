"""Bind the actual stand image and final literal-type cleanup independently."""
import ast
import base64
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[4]
PACKET = Path(__file__).resolve().parent
b = json.loads((PACKET/'source-bindings.json').read_bytes())
tree = ast.parse((PACKET/'probe-launcher.py').read_text())
node = next(n for n in tree.body if isinstance(n,ast.Assign) and any(
    isinstance(t,ast.Name) and t.id == '_plane_image' for t in n.targets))
old = base64.b85decode(ast.literal_eval(node.value.args[0]))
new = (ROOT/'build/stage17-s180-native/dev-gcc16/libcpu_prefetch_stage18_byteplane_native.so').read_bytes()
assert hashlib.sha256(old).hexdigest() == b['byteplane_image_sha256']


def allocated(raw):
    assert raw[:6] == b'\x7fELF\x02\x01'
    shoff, = struct.unpack_from('<Q',raw,40)
    shsize,shcount,shstr = struct.unpack_from('<3H',raw,58)
    sections = [struct.unpack_from('<IIQQQQIIQQ',raw,shoff+i*shsize) for i in range(shcount)]
    names_header = sections[shstr]
    names = raw[names_header[4]:names_header[4]+names_header[5]]
    out = {}
    for row in sections:
        if not row[2]&2:
            continue
        name = names[row[0]:].split(b'\0')[0].decode()
        if name == '.note.gnu.build-id':
            continue
        data = b'' if row[1] == 8 else raw[row[4]:row[4]+row[5]]
        out[name] = dict(flags=row[2],virtual_address=row[3],size=row[5],
                         sha256=hashlib.sha256(data).hexdigest())
    return out


assert allocated(old) == allocated(new)
source = (ROOT/'tools/stage18_byteplanes_native_v1.cpp').read_bytes()
prior = (PACKET/'stand-byteplanes-native.cpp').read_bytes()
assert prior.replace(b'constexpr std::size_t limit = 4U * 1024U * 1024U;',
    b'constexpr auto limit = std::size_t{4} * 1024U * 1024U;') == source
print(json.dumps(dict(status='PASSED',stand_image_sha256=hashlib.sha256(old).hexdigest(),
    final_image_sha256=hashlib.sha256(new).hexdigest(),entire_images_identical=old == new,
    allocated_sections_except_build_id_identical=True,allocated_sections=allocated(new),
    stand_cpp_sha256=hashlib.sha256(prior).hexdigest(),final_cpp_sha256=hashlib.sha256(source).hexdigest(),
    source_change='compile-time size_t multiplication only; identical 4194304 byte bound; no operation/ABI changes',
    new_measurements=0),sort_keys=True,indent=2))
