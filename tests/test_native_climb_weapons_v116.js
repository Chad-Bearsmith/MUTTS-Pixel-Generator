const assert = require('node:assert/strict');
const fs = require('node:fs');
const items = require('./v116-climbing-weapons.json');
const memory = new WebAssembly.Memory({initial: 40});
const binary = fs.readFileSync('prototype/native_climb_weapons_v116.wasm');
const {mutts_climb_weapon: carry} = new WebAssembly.Instance(new WebAssembly.Module(binary), {env: {memory}}).exports;
const key = 4096, layer = 8192, length = 576 * 928;
const words = new Uint32Array(memory.buffer);
const plane = new Uint32Array(memory.buffer, layer + 16, length);
const at = (x, y) => (927 - y) * 576 + x;
function setName(name) {
    words[(key + 8) / 4] = name.length;
    new Uint16Array(memory.buffer, key + 12, name.length).set(Array.from(name, c => c.charCodeAt(0)));
}
function draw(pixels, shape, x, y, tint) {
    shape.forEach((row, j) => Array.from(row).forEach((role, i) => {
        if (role !== '.') pixels[at(x + i, y + j)] = (0xff000000 | ((tint + role.charCodeAt(0) * 98765) & 0xffffff));
    }));
}
function skipped() {
    const before = plane.slice();
    assert.equal(carry(key, layer, 1), 0);
    assert.deepEqual(plane, before);
}
for (const [name, ref] of Object.entries(items)) {
    const item = name.replaceAll(' ', '') + '#test';
    words[(layer + 12) / 4] = length;
    for (const tint of [0, 0xe02090]) {
        setName(item);
        plane.fill(0x00aabbcc); // Preserve transparent RGB outside the carried pixels.
        plane[at(0, 64)] = 0xffaccafe;
        draw(plane, ref.icon, ...ref.iconOrigin, tint);
        const before = plane.slice(), expected = plane.slice();
        const [x, y] = ref.climbOrigin;
        for (const column of [0, 64]) draw(expected, ref.climb, x + column, 320 + y, tint);
        assert.equal(carry(key, layer, 0), 1);
        assert.deepEqual(plane, before);
        assert.equal(carry(key, layer, 1), 1);
        assert.deepEqual(plane, expected);
        skipped();
        plane.set(before);
        for (const pos of [at(0, 0), at(63, 383), at(127, 320)]) {
            plane[pos] = 0xffaaaaaa;
            skipped();
            plane[pos] = before[pos];
        }
        const first = at(ref.iconOrigin[0] + ref.icon[0].search(/[^.]/), ref.iconOrigin[1]);
        for (const alpha of [0, 254]) {
            plane[first] = (alpha << 24) | (before[first] & 0xffffff);
            skipped();
        }
        plane.set(before);
        for (const bad of ['Empty', 'HunterKnife#1', item.replace('#', 'X')]) {
            setName(bad);
            skipped();
        }
    }
    setName(item);
    words[(layer + 12) / 4] = length - 1;
    skipped();
    assert.equal(carry(0, layer, 1), 0);
    assert.equal(carry(key, 0, 1), 0);
}
console.log('PASS both climb poses, swatches, occupied tiles, icon mismatches and unrelated items');
