const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 68 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_stels_block_v117.wasm'));
const { mutts_stels_block: repair } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const words = new Uint32Array(memory.buffer);
const key = 4096, source = 8192, length = 576 * 928, copy = source + 16 + 4 * length;
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const shape = ['.......#....', '.###########', '############', '.###########',
               '#hhh#.......', '#hh#........', '.##.........'];
function setKey(value) {
    words[(key + 8) / 4] = value.length;
    new Uint16Array(memory.buffer, key + 12, value.length).set(Array.from(value, c => c.charCodeAt(0)));
}
const index = (x, y) => (927 - y) * 576 + x;
const sites = [];
original.fill(0x00129920);
for (const [y, row] of shape.entries()) {
    for (const [x, mark] of Array.from(row).entries()) {
        if (mark === '.') continue;
        const dest = index(30 + x, 784 + y), donor = index(30 + x, 144 + y);
        original[dest] = original[donor] = ((mark === 'h' ? 254 : 255) << 24) | (dest * 73 & 0xffffff);
        sites.push(dest);
    }
}
assert.equal(sites.length, 46);
original[index(80, 120)] = 0xff123456; // Unrelated pixels outside either sprite.
owned.set(original);
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
const saved = original.slice();
const expected = original.slice();
for (const i of sites) expected[i] = 0;
function skipped() {
    const before = owned.slice();
    assert.equal(repair(key, source, copy), 0);
    assert.deepEqual(owned, before);
}
setKey('StelsPistol#fixture');
assert.equal(repair(key, source, copy), 1);
assert.deepEqual(owned, expected);
assert.deepEqual(original, saved);
skipped();
owned.set(original);
for (const name of ['Pistol#1', 'StelsPistol', 'StelsPistolCase#1', 'Empty']) {
    setKey(name);
    skipped();
}
setKey('StelsPistol#1');
for (const [ix, color] of [[sites[0], 0], [sites[0], 0xff224477], [index(31,788), 0xff112233],
                            [index(62, 743), 0xff111111], [index(40, 99), 0xff112233]]) {
    original[ix] = owned[ix] = color;
    skipped();
    original[ix] = owned[ix] = saved[ix];
}
owned[sites[2]] ^= 1;
skipped();
assert.equal(repair(key, source, source), 0);
assert.equal(repair(key, 0, copy), 0);
words[(copy + 12) / 4] = length - 1;
skipped();
assert.deepEqual(original, saved);
console.log('PASS Stels Pistol duplicate source, material, clone isolation and exact Block 1 sites');
