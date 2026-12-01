const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 70 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_alien_shot_glove_v125.wasm'));
const { mutts_alien_shot_glove: repair } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const length = 576 * 928, key = 4096, source = 8192, copy = source + 16 + 4 * length;
const words = new Uint32Array(memory.buffer);
const keyText = new Uint16Array(memory.buffer, key + 12, 7);
words[(key + 8) / 4] = 7;
keyText.set(Array.from('Alien#4', ch => ch.charCodeAt(0)));
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
const shared = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const index = (x,y) => (927 - 608 - y) * 576 + x;
shared.fill(0x001a342b); // transparent RGB
for (const y of [50,51]) {
    for (const x of [29,30,32,33,36,37]) shared[index(x,y)] = 0xff000000 + x * 241 + y;
}
const original = shared.slice();
owned.set(shared);
const expected = owned.slice();
for (const y of [50,51]) {
    expected[index(35,y)] = shared[index(36,y)];
    expected[index(36,y)] = shared[index(37,y)];
    expected[index(37,y)] = 0;
}
assert.equal(repair(key, source, 0), 1);
assert.equal(repair(key, source, copy), 1);
assert.deepEqual(owned, expected);
assert.deepEqual(shared, original);
assert.equal(repair(key, source, copy), 0);
assert.deepEqual(owned, expected);
owned.set(shared);
function skip(k, s, c) {
    const before = owned.slice(), srcBefore = shared.slice();
    assert.equal(repair(k,s,c), 0);
    assert.deepEqual(owned,before);
    assert.deepEqual(shared,srcBefore);
}
skip(0,source,copy);
skip(key,0,copy);
skip(key,source,source);
keyText[5] = 32;
skip(key,source,copy);
keyText[5] = 35;
owned[index(35,51)] = 0xffedf120;
skip(key,source,copy); // edited destination
shared[index(35,51)] = owned[index(35,51)];
skip(key,source,copy); // occupied target on the source
words[(copy + 12)/4] = 7;
skip(key,source,copy);
console.log('PASS Alien Shot 1 glove alignment, source integrity and negative controls');
