"""Run the Alien animation function from the shipped player on a canary-filled atlas."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import patch_native_player_v110 as patch

sections = dict(patch.wasm.sections((ROOT / 'game/Build/WebGL.wasm').read_bytes()))
function = patch.wasm.code_bodies(sections[10])[71943 - patch.wasm.DEF_FUNCS]
module = patch.keyed.tail.module([
    (1, bytes.fromhex('01 60 02 7f 7f 00')),
    (2, b'\x01\x03env\x06memory\x02\x00\x23'),
    (3, b'\x01\x00'),
    (7, b'\x01\x05clear\x00\x00'),
    (10, patch.keyed.tail.code([function])),
])
node = """
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const memory = new WebAssembly.Memory({initial: 35});
const moduleBytes = require('node:fs').readFileSync(0);
const {clear} = new WebAssembly.Instance(new WebAssembly.Module(moduleBytes), {env: {memory}}).exports;
const words = new Uint32Array(memory.buffer);
const count = 576 * 928, start = (4096 + 16) / 4;
const pixels = words.subarray(start, start + count);
const results = {};
for (const id of [2, 7, 8, 9, 10, 0, 4]) {
    for (const canary of [0xffa98365, 0x01000000]) {
        words.fill(canary);
        clear(id, 4096);
        assert(words.subarray(0, start).every(x => x === canary));
        assert(words.subarray(start + count).every(x => x === canary));
        assert(pixels.every(x => x === 0 || x === canary));
        const erased = Buffer.from(pixels.map(x => Number(x === 0)));
        const digest = crypto.createHash('sha256').update(erased).digest('hex');
        if (results[id]) assert.equal(digest, results[id]);
        results[id] = digest;
    }
}
console.log(JSON.stringify(results));
"""
actual = json.loads(subprocess.run(['node', '-e', node], input=module, stdout=subprocess.PIPE, check=True).stdout)
# Independent hashes of bottom-up occupancy planes from the reviewed original source artwork.
untouched = hashlib.sha256(bytes(576 * 928)).hexdigest()
assert actual == {
    '0': untouched, '4': untouched,
    '2': '938241aba6393f9307131933e1c2db193392f776abe1f18cd402b108d7d01050',
    '7': '16a229c9ac6a8c075a0da5a564916debcdb46a8c70ffe4294e86ab0a0de867f3',
    '8': '7725879ca3c50c355aece6695df3ae0d1ebdc94ba3838083bc5e385cd534a723',
    '9': '59e0a49e234259cb166ad631d56b6d456334e1a48ee48f496150cc74be9ee42e',
    '10': '01f08c992ec840f1feb5fd7a84898db0fb1a159f1877875c0abdf6ebeab92005',
}
print('PASS compiled Alien pose masks, complete atlas write bounds and palette controls')
