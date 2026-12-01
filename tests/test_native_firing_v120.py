"""Exercise the native firing guard with the original firing logic replaced by a counter."""
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import patch_native_player_v120 as firing

# Preserve the Fire parameter/local layout and guard. The counter records
# whether execution reached the original first instruction.
prefix = bytes.fromhex('01 01 7f 41 b3 e7 ee 01')
exports = b'\x03\x0cmutts_editor\x03\x00\x04fire\x00\x00\x06memory\x02\x00'
body = firing.patch_fire(prefix, exports)[:-5] + bytes.fromhex(
    '41 00 41 00 28 02 00 41 01 6a 36 02 00 0b'
)
module = firing.k.tail.module([
    (1, bytes.fromhex('01 60 03 7f 7f 7f 00')),
    (3, b'\x01\x00'),
    (5, b'\x01\x00\x01'),
    (6, b'\x01\x7f\x01\x41\x00\x0b'),
    (7, exports),
    (10, firing.k.tail.code([body])),
])
subprocess.run(['node', '-e', """
const assert = require('node:assert/strict');
const {exports: e} = new WebAssembly.Instance(new WebAssembly.Module(require('node:fs').readFileSync(0)));
const heap = new Uint32Array(e.memory.buffer);
const editor = 64, builder = 128, controls = 256, character = 320, key = 400;
function field(object, offset, value) { heap[(object + offset) / 4] = value; }
function check(expectFire) {
    for (const power of [0, 1]) {
        heap[0] = 0;
        e.fire(controls, power, 0);
        assert.equal(heap[0], Number(expectFire));
    }
}
field(controls, 12, character);
check(true); // No editor owns this character.
e.mutts_editor.value = editor;
check(true); // No builder.
field(editor, 20, builder);
check(true); // Another character.
field(builder, 12, character);
check(false); // Null key.
field(builder, 52, key);
check(false); // Empty selection.
field(key, 8, 17);
check(true); // Equipped.
field(key, 8, 0);
check(false); // Hiding the item empties the builder key.
field(key, 8, 17);
check(true); // Visible again.
"""], input=module, check=True)
