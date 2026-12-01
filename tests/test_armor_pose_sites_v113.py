"""Exercise the shipped Armor pose function against independently reviewed write masks."""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import patch_native_player_v113 as patch

sections = dict(patch.w.sections((ROOT / 'game/Build/WebGL.wasm').read_bytes()))
body = patch.w.code_bodies(sections[10])[71946 - patch.w.DEF_FUNCS]
module = patch.k.tail.module([
    (1, bytes.fromhex('01 60 03 7f 7f 7f 00')),
    (2, b'\x01\x03env\x06memory\x02\x00\x50'),
    (3, b'\x01\x00'),
    (7, b'\x01\x05apply\x00\x00'),
    (10, patch.k.tail.code([body])),
])
test = """
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const memory = new WebAssembly.Memory({initial: 80});
const bytes = require('node:fs').readFileSync(0);
const {apply} = new WebAssembly.Instance(new WebAssembly.Module(bytes), {env:{memory}}).exports;
const words = new Uint32Array(memory.buffer);
const length = 576 * 928, armor = 4096, gun = armor + 16 + 4 * length + 64;
const pixels = words.subarray(armor / 4 + 4, armor / 4 + 4 + length);
const firearm = words.subarray(gun / 4 + 4, gun / 4 + 4 + length);
const index = (x,y) => (927-y)*576+x;
const refs = [index(28,83),index(25,83),index(27,86),index(29,338)];
const hashes = {};
for (const recipe of [0,3,4,5,6]) {
  for (const mode of ['ordinary','covered','ineligible','transparent donor']) {
    words.fill(0x89432fa1);
    const wing = recipe === 5;
    const opaque = wing !== (mode === 'ineligible');
    pixels.fill(opaque ? 0xffef8765 : 0x00ef8765);
    firearm.fill(mode === 'covered' ? 0xfe887766 : 0);
    refs.forEach((ref,j) => { pixels[ref] = (mode === 'transparent donor' ? 0 : 0xff000000) + j + 1; });
    const before = words.slice();
    apply(recipe, armor, gun);
    const mask = Buffer.alloc(length);
    for (let i=0; i<length; ++i) {
      if (pixels[i] === before[armor/4+4+i]) continue;
      assert.equal(mode,'ordinary');
      assert.equal(pixels[i]>>>24,255);
      const role = pixels[i]&0xffffff;
      assert(role>=1 && role<=4);
      mask[i]=role;
    }
    assert.deepEqual(words.subarray(0,armor/4+4),before.subarray(0,armor/4+4));
    assert.deepEqual(words.subarray(armor/4+4+length),before.subarray(armor/4+4+length));
    if (!recipe || recipe===3) assert(mask.every(x=>x===0));
    if (mode==='ordinary') hashes[recipe]=crypto.createHash('sha256').update(mask).digest('hex');
  }
}
console.log(JSON.stringify(hashes));
"""
actual = json.loads(subprocess.run(['node','-e',test], input=module, stdout=subprocess.PIPE, check=True).stdout)
# Digests of full atlas color-role planes from the source-art and seam review.
assert actual == {
    "0": "a555e63314c2027e0b621cfb69fcf0ec2620ba14178c9e962b5be0a6367e3b51",
    "3": "a555e63314c2027e0b621cfb69fcf0ec2620ba14178c9e962b5be0a6367e3b51",
    "4": "4afd557f8bcfe4d13999fdc95aa063d593ef6e65f2f1024b27d2e550678cf93f",
    "5": "19a6a1a3eb8d1e0874f2c1cebce72d62036a4d5059b3a132548d8d55ad9e0e40",
    "6": "bfbf04149600279b527e4d299f1373ebdda35fdefb33f31e2ef526d346d956ef"
}
print('PASS shipped Armor pose coordinates, swatch roles, occlusion, alpha and write bounds')
