"""Exercise both shipped optional arm copies with a missing or populated texture."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import patch_native_player_v131 as patch

w, k = patch.w, patch.k
sections = dict(w.sections((patch.ROOT / 'game/Build/WebGL.wasm').read_bytes()))
builder = w.code_bodies(sections[10])[k.BUILDER - w.DEF_FUNCS]
# Extract the instructions after each arm lookup. Substitute a counted clone
# import for the managed ToArray call and its metadata load.
start = 0
fixtures = []
for _ in range(2):
    at = builder.index(patch.ARM_LOOKUP, start) + len(patch.ARM_LOOKUP)
    end = builder.index(patch.CLONE, at) + len(patch.CLONE) + 4
    guard = builder[at:end]
    assert guard.endswith(b'\x05\x41\x00\x0b')
    fixtures.append(b'\x01\x1e\x7f' + k.local(0) + guard.replace(patch.CLONE, b'\x10\x00') + b'\x0b')
    start = end
assert patch.ARM_LOOKUP not in builder[start:]
module = k.tail.module([
    (1, bytes.fromhex('01 60 01 7f 01 7f')),
    (2, b'\x01\x03env\x05clone\x00\x00'),
    (3, b'\x02\x00\x00'),
    (7, b'\x02\x07unarmed\x00\x01\x05donor\x00\x02'),
    (10, k.tail.code(fixtures)),
])
subprocess.run(['node', '-e', """
const assert = require('node:assert/strict');
const bytes = Buffer.from(process.argv[1], 'hex');
let calls = 0;
const imports = {env: {clone(pointer) { assert(pointer); ++calls; return pointer + 16; }}};
const {unarmed, donor} = new WebAssembly.Instance(new WebAssembly.Module(bytes), imports).exports;
for (const arm of [unarmed, donor]) {
    calls = 0;
    assert.equal(arm(0), 0);
    assert.equal(calls, 0);
    assert.equal(arm(8192), 8208);
    assert.equal(calls, 1);
    assert.equal(arm(0), 0);
    assert.equal(calls, 1);
}
""", module.hex()], check=True)
print('PASS absent and visible Body arm lookups')
