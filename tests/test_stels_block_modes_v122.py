"""Execute the player's Stels Block call with each combination of Unity's rendering flags."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import patch_native_player_v122 as patch

parts = dict(patch.w.sections((patch.ROOT / 'game/Build/WebGL.wasm').read_bytes()))
builder = patch.w.code_bodies(parts[10])[patch.k.BUILDER - patch.w.DEF_FUNCS]
# Extract the call and its condition from the shipped builder. Replace just
# the imported helper index in this fixture so JS can count its invocations.
clear_call = patch.k.op(16, 71950)
helper_args = patch.k.key(patch.k.FIREARM) + patch.k.local(25) + patch.k.local(13)
detached = bytes.fromhex('20 00 28 02 0c 28 02 18 2d 00 20')
call_at = builder.index(helper_args + clear_call)
start = builder.rindex(detached, 0, call_at)
end = call_at + len(helper_args + clear_call) + 2
assert builder[end-2:end] == bytes.fromhex('1a 0b')
body = b'\x01\x18\x7f' + builder[start:end].replace(clear_call, b'\x10\x00') + b'\x0b'
module = patch.k.tail.module([
    (1, bytes.fromhex('02 60 03 7f 7f 7f 01 7f 60 02 7f 7f 00')),
    (2, b'\x01\x03env\x05clear\x00\x00'),
    (3, b'\x01\x01'),
    (5, b'\x01\x00\x01'),
    (7, b'\x02\x05build\x00\x01\x06memory\x02\x00'),
    (10, patch.k.tail.code([body])),
])
subprocess.run(['node', '-e', """
const assert = require('node:assert/strict');
let calls = 0;
const imports = { env: { clear() { ++calls; return 1; } } };
const { exports: e } = new WebAssembly.Instance(new WebAssembly.Module(require('node:fs').readFileSync(0)), imports);
const words = new Uint32Array(e.memory.buffer), bytes = new Uint8Array(e.memory.buffer);
const builder = 128, character = 256, firearm = 384;
words[(builder + 12)/4] = character;
words[(character + 24)/4] = firearm;
for (const detached of [0, 1]) {
    bytes[firearm + 32] = detached;
    for (const merge of [0, 1]) {
        calls = 0;
        e.build(builder, merge);
        assert.equal(calls, Number(detached === 1 && merge === 0));
    }
}
"""], input=module, check=True)
