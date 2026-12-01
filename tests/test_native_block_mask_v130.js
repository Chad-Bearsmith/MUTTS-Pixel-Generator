const assert = require('node:assert/strict');
const fs = require('node:fs');

const memory = new WebAssembly.Memory({ initial: 70 });
const bytes = fs.readFileSync('prototype/native_block_mask_v130.wasm');
const { mutts_block_mask: align } = new WebAssembly.Instance(
    new WebAssembly.Module(bytes), { env: { memory } }
).exports;
const length = 576 * 928, source = 8192, copy = source + 16 + 4 * length, key = 4096;
const words = new Uint32Array(memory.buffer);
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
function select(name) {
    const text = name + '#0098DC/0:0:0';
    words[(key + 8) / 4] = text.length;
    new Uint16Array(memory.buffer, key + 12, text.length).set(Array.from(text, c => c.charCodeAt(0)));
}
function index(left, x, y) {
    return (927 - 736 - y) * 576 + left + x;
}
// Native Mask silhouettes in the two 64 × 64 Block tiles, in top-down coordinates.
const shapes = {
    AnimeMask: [27, 42, [
        '...#######',
        '..########',
        '##########',
        '..########',
        '##########',
        '..########',
        '..########',
        '...######.'
    ]],
    BanditMask: [27, 47, [
        '##########',
        '##########',
        '.#######..'
    ]],
    BlackMask: [28, 45, [
        '#########',
        '#########',
        '#########'
    ]],
    DarkMask: [28, 42, [
        '..######.',
        '.########',
        '.########',
        '#########',
        '.########',
        '.########'
    ]],
    IronMask: [28, 42, [
        '..#######',
        '#########',
        '.########',
        '.########',
        '#########',
        '.########',
        '.########'
    ]],
    PlagueDoctorMask: [27, 42, [
        '...######.',
        '..########',
        '.#########',
        '#.########',
        '..########',
        '.#########',
        '...#######',
        '.....####.',
        '......###.',
        '.......#..'
    ]],
    Shadow: [30, 42, [
        '.#####',
        '######',
        '######',
        '######'
    ]],
    SuperMask: [27, 45, [
        '##########',
        '###..##..#',
        '##########'
    ]],
};
for (const [name, [left, top, rows]] of Object.entries(shapes)) {
    original.fill(0x00abcdef);
    const sites = [];
    rows.forEach((row, dy) => Array.from(row).forEach((c, dx) => {
        if (c !== '#') return;
        const i = index(64, left + dx, top + dy);
        original[i] = original[i - 64] = 0xff000000 + i;
        sites.push(i);
    }));
    const before = original.slice(), expected = before.slice();
    for (const i of sites) expected[i] = 0;
    for (const i of sites) expected[i - 576] = before[i];
    owned.set(original);
    select(name);
    assert.equal(align(key, source, 0), 1);
    assert.equal(align(key, source, source), 0);
    for (const control of ['Glass', 'Dracula', 'Terminator', name + 'Helmet']) {
        select(control);
        assert.equal(align(key, source, copy), 0);
    }
    select(name);
    assert(owned.every((v, i) => v === before[i]));
    assert.equal(align(key, source, copy), 1);
    assert(owned.every((v, i) => v === expected[i]));
    assert(original.every((v, i) => v === before[i]));
    assert.equal(align(key, source, copy), 0);
    owned.set(original);
    owned[sites[0]] ^= 1;
    assert.equal(align(key, source, copy), 0);
    original[sites[0] - 64] ^= 1;
    assert.equal(align(key, source, 0), 0);
    original[sites[0]] = original[sites[0] - 64] = 0;
    assert.equal(align(key, source, 0), 0);
}
console.log('PASS eight Block 2 mask shifts, original swatched pixels, clone validation and unrelated masks');
