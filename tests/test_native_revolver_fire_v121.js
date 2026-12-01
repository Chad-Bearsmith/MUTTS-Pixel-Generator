const assert = require('node:assert/strict');
const fs = require('node:fs');

const memory = new WebAssembly.Memory({ initial: 68 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_revolver_fire_v121.wasm'));
const { mutts_revolver_fire: repair } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const words = new Uint32Array(memory.buffer);
const length = 576 * 928, key = 4096, source = 8192, copy = source + 16 + 4 * length;
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const index = (x, y) => (927 - y) * 576 + x;
const shape = ['.........#.', '.##########', '###########', '.#########.',
               '#hhh##.....', '#hh#.......', '.##........'];
function select(name) {
    words[(key + 8) / 4] = name.length;
    new Uint16Array(memory.buffer, key + 12, name.length).set(Array.from(name, c => c.charCodeAt(0)));
}
function expectSkip(src = source, dst = copy) {
    const before = owned.slice();
    assert.equal(repair(key, src, dst), 0);
    assert.deepEqual(owned, before);
}
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
select('Revolver#123456/0:0:0');
original.fill(0x00123456);
const expected = original.slice();
shape.forEach((row, y) => Array.from(row).forEach((ch, x) => {
    if (ch === '.') return;
    const color = (ch === 'h' ? 0xfe135012 : 0xff579003) + x + 11*y;
    original[index(30+x,144+y)] = expected[index(30+x,144+y)] = color;
    expected[index(30+x,720+y)] = expected[index(93+x,720+y)] = color;
}));
const saved = original.slice();
owned.set(saved);
assert.equal(repair(key, source, copy), 1);
assert.deepEqual(owned, expected);
expectSkip(); // Already-repaired private copy.
owned.set(saved);
expectSkip(source, source);
expectSkip(0);
select('RevolverPlus#123456');
expectSkip();
select('Revolver#123456');
for (const [x, y] of [[39,144],[0,672],[127,735]]) {
    const i = index(x,y);
    owned[i] ^= 0xff000000;
    expectSkip(); // Changed donor or either destination, including the final texel.
    owned[i] = saved[i];
}
assert.deepEqual(original, saved);
console.log('PASS both Revolver Fire poses, recoil, grip markers, source preservation and safe skips');
