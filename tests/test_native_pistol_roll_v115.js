const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 68 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_pistol_roll_v115.wasm'));
const { mutts_pistol_roll: repair } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const words = new Uint32Array(memory.buffer);
const key = 4096, source = 8192, length = 576 * 928, copy = source + 16 + 4 * length;
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const frame8 = ['.#########', '##########', '.#########', '#hhh#####.', '#hh#......', '.##.......'];
// The five grip sites in frame 7 match both original compact-pistol controls.
const frame7 = ['.......##.', '......#hh#', '.#####hhh#', '#########.', '##########', '#########.'];
const index = (col, x, y) => (63 - y) * 576 + (col - 1) * 64 + x;
function setKey(name) {
    words[(key + 8) / 4] = name.length;
    new Uint16Array(memory.buffer, key + 12, name.length).set(Array.from(name, c => c.charCodeAt(0)));
}
function shape(bitmap, col, left, top) {
    const sites = [];
    bitmap.forEach((row, y) => Array.from(row).forEach((symbol, x) => {
        if (symbol !== '.') sites.push([index(col, left + x, top + y), symbol]);
    }));
    return sites;
}
function skipped() {
    const before = owned.slice();
    assert.equal(repair(key, source, copy), 0);
    assert.deepEqual(owned, before);
}
words[(copy + 12) / 4] = words[(source + 12) / 4] = length;
setKey('Pistol#fixture');
const donors = shape(frame8, 8, 30, 50), targets = shape(frame7, 7, 28, 45);
assert.equal(targets.length, 43);
original.fill(0x00123456); // Transparent RGB must survive outside the restored silhouette.
for (const [i, symbol] of donors) original[i] = ((symbol === 'h' ? 254 : 255) << 24) | (i * 97 & 0xffffff);
owned.set(original);
const saved = original.slice(), expected = owned.slice();
targets.forEach(([i, symbol], j) => {
    const [donor, role] = donors[donors.length - 1 - j];
    assert.equal(symbol, role);
    expected[i] = original[donor];
});
assert.equal(repair(key, source, copy), 1);
assert.deepEqual(owned, expected);
assert.deepEqual(original, saved);
skipped();
owned.set(original);
for (const name of ['StelsPistol#1', 'PistolCase#1', 'Revolver#1', 'Empty', 'Pistol']) {
    setKey(name);
    skipped();
}
setKey('Pistol#fixture');
assert.equal(repair(key, source, source), 0);
assert.deepEqual(original, saved);
for (const [i, pixel] of [[index(7, 1, 1), 0xff102030], [donors[0][0], 0],
                           [index(8, 63, 63), 0xff000000], [index(8, 31, 53), 0xff112233]]) {
    original[i] = owned[i] = pixel;
    skipped();
    original[i] = owned[i] = saved[i];
}
owned[donors[0][0]] ^= 0x20;
skipped();
owned.set(original);
words[(copy + 12) / 4] = length - 1;
skipped();
assert.equal(repair(key, source, 0), 0);
assert.deepEqual(original, saved);
console.log('PASS Pistol roll geometry, grip placement, exact source colors, private copy and safe skips');
