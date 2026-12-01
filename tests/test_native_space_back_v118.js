const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 68 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_space_back_v118.wasm'));
const { mutts_space_back: repair } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const words = new Uint32Array(memory.buffer);
const key = 4096, source = 8192, length = 576 * 928, copy = source + 16 + 4 * length;
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const icon = ['.#......', '.#......', '.#......', '.#####..', '######..', '######..', '######..',
              '.#####..', '.#####..', '.#####..', '.#####..', '.#####..', '..####..', '...#####'];
const index = (x, y) => (927 - y) * 576 + x;
function setKey(text) {
    words[(key + 8) / 4] = text.length;
    new Uint16Array(memory.buffer, key + 12, text.length).set(Array.from(text, c => c.charCodeAt(0)));
}
function skip() {
    const before = owned.slice();
    assert.equal(repair(key, source, copy), 0);
    assert.deepEqual(owned, before);
}
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
original.fill(0x00112233);
original[index(142, 847)] = 0xff112233;
const sites = [];
for (const [y, row] of icon.entries()) {
    for (const [x, ch] of Array.from(row).entries()) {
        if (ch === '.') continue;
        const src = index(22 + x, 840 + y), dest = index(86 + x, 841 + y);
        original[src] = 0xff000000 | (src * 99 & 0xffffff);
        sites.push([src, dest]);
    }
}
assert.equal(sites.length, 60);
const saved = original.slice(), expected = saved.slice();
owned.set(original);
setKey('SpaceBack#fixture');
assert.equal(repair(key, source, 0), 1);
assert.deepEqual(original, saved);
for (const [src, dest] of sites) expected[dest] = saved[src];
assert.equal(repair(key, source, copy), 1);
assert.deepEqual(owned, expected);
skip();
assert.deepEqual(original, saved);
owned.set(saved);
for (const other of ['SpaceBack', 'SpaceBackpack#1', 'SmallBackpack#1', 'Empty']) {
    setKey(other);
    skip();
}
setKey('SpaceBack#4');
for (const [ix, value] of [[sites[0][0], 0], [sites[0][0], 0xfe112233],
                           [index(3, 801), 0xff223344], [index(65, 802), 0xff223344]]) {
    original[ix] = owned[ix] = value;
    skip();
    original[ix] = owned[ix] = saved[ix];
}
owned[sites[4][0]] ^= 1;
skip();
assert.equal(repair(key, source, source), 0);
assert.equal(repair(key, 0, copy), 0);
words[(source + 12) / 4] = length - 1;
assert.equal(repair(key, source, 0), 0);
assert.deepEqual(original, saved);
console.log('PASS Space Back frame placement, swatch pixels, clone isolation, populated and unrelated controls');
