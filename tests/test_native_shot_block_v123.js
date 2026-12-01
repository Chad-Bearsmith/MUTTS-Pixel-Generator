const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 68 });
const moduleBytes = fs.readFileSync('prototype/native_shot_block_v123.wasm');
const { mutts_shot_block: fill } = new WebAssembly.Instance(
    new WebAssembly.Module(moduleBytes), { env: { memory } }
).exports;

const length = 576 * 928, key = 4096, source = 8192, copy = source + 16 + length * 4;
const words = new Uint32Array(memory.buffer);
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const index = (x, y) => (927 - y) * 576 + x;
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
words[(key + 8) / 4] = 8;
new Uint16Array(memory.buffer, key + 12, 8).set(Array.from('Revolver', c => c.charCodeAt(0)));
original.fill(0x00112233);
const shape = ['.........#.', '.##########', '###########', '.#########.',
               '#hhh##.....', '#hh#.......', '.##........'];
shape.forEach((row, y) => Array.from(row).forEach((ch, x) => {
    if (ch !== '.') original[index(30+x,144+y)] = (ch === 'h' ? 0xfe432101 : 0xff135791) + 11*y+x;
}));
// Source art in Shot 2 and private art in Block 2 must each keep its entire pose.
original[index(64,608)] = 0xffabcdef;
owned.set(original);
owned[index(127,799)] = 0xffabcdef;
const expected = owned.slice();
for (const [left, top] of [[0,608],[128,608],[192,608],[0,736]]) {
    shape.forEach((row, y) => Array.from(row).forEach((ch, x) => {
        if (ch !== '.') expected[index(left+30+x,top+48+y)] = original[index(30+x,144+y)];
    }));
}
const saved = original.slice();
assert.equal(fill(key,source,copy),4);
assert.deepEqual(owned,expected);
assert.equal(fill(key,source,copy),0);
assert.deepEqual(owned,expected);
assert.deepEqual(original,saved);

function skip(src = source, dest = copy) {
    const before = owned.slice();
    assert.equal(fill(key,src,dest),0);
    assert.deepEqual(owned,before);
}
owned.set(original);
skip(source,source);
skip(0);
owned[index(39,144)] ^= 1;
skip(); // Material mismatch on the donor clone.
original[index(39,144)] = owned[index(39,144)] = 0;
skip(); // Unknown donor silhouette.
original.set(saved);
owned.set(saved);
words[(key+8)/4] = 0;
skip();
console.log('PASS Shot and Block donor placement, marked grip, authored poses, bounds and safe skips');
