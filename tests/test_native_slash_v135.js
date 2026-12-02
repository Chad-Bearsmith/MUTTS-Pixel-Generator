// Exercise the complete release catalogue with colliding item/effect colors.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {execFileSync} = require('node:child_process');
const masks = require('../prototype/slash_masks_v135.json');
Object.assign(masks.Weapon, require('../prototype/slash_masks_v136.json').Weapon);
const packed = execFileSync(process.argv[2] || 'python', ['-c',
    "import sys; sys.path.insert(0,'scripts'); import patch_native_player_v135 as p; import patch_native_player_v136 as v, json; sys.stdout.buffer.write(p.catalogue()[:-1] + p.catalogue(json.loads(v.SLASH.read_text())))"]);
const memory = new WebAssembly.Memory({initial: 40});
const moduleBytes = fs.readFileSync('prototype/native_slash_v135.wasm');
const {slash_arc: apply} = new WebAssembly.Instance(new WebAssembly.Module(moduleBytes), {env: {memory}}).exports;
const key = 4096, catalogue = 8192, layer = 16384, count = 576 * 928;
const words = new Uint32Array(memory.buffer);
const pixels = new Uint32Array(memory.buffer, layer + 16, count);
assert(catalogue + packed.length <= layer);
new Uint8Array(memory.buffer, catalogue).set(packed);
words[(layer + 12) / 4] = count;
function setKey(name) {
    words[(key + 8) / 4] = name.length;
    new Uint16Array(memory.buffer, key + 12, name.length).set([...name].map(c => c.charCodeAt(0)));
}
for (const [category, records] of Object.entries(masks)) {
    const mode = category === 'Weapon' ? 0 : 2;
    assert.equal(Object.keys(records).length, mode ? 20 : 106);
    for (const [item, tile] of Object.entries(records)) {
        const name = item.replaceAll(' ', '') + '#5D2C28/0:0:0';
        setKey(name);
        pixels.fill(0);
        pixels[0] = 0xffabcdef; // unrelated animation frame
        const spots = [];
        for (const [dy, line] of tile.rows.entries()) {
            const start = (927 - 544 - tile.y - dy) * 576 + 128 + tile.x;
            [...line].forEach((ch, x) => {
                if (ch !== '.') pixels[start + x] = 0xff282c5d;
                if (ch === '*') spots.push(start + x);
            });
        }
        const before = pixels.slice();
        const paint = () => apply(key, layer, mode | 1, catalogue);
        assert.equal(apply(key, layer, mode, catalogue), 1, item);
        assert.equal(apply(key, layer, mode ^ 3, catalogue), 0, 'wrong category');
        setKey('Empty#test');
        assert.equal(paint(), 0);
        setKey(name);
        const last = spots.at(-1);
        for (const mismatch of [0, 0xff123456]) {
            pixels[last] = mismatch;
            assert.equal(paint(), 0, 'incomplete or nonuniform arc must skip before writing');
            pixels[last] = before[last];
        }
        assert.deepEqual(pixels, before);
        assert.equal(paint(), 1);
        const expected = before.slice();
        for (const pos of spots) expected[pos] = 0xffffffff;
        assert.deepEqual(pixels, expected, item);
        assert.equal(paint(), 0, 'already white');
    }
}
console.log('PASS all 126 isolated Slash masks, palette collisions, category and shape guards');
