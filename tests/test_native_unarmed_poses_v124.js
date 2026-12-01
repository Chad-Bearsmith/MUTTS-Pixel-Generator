const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 220 });
const bytes = fs.readFileSync('prototype/native_unarmed_poses_v124.wasm');
const { mutts_unarmed_poses: compose } = new WebAssembly.Instance(
    new WebAssembly.Module(bytes), { env: { memory } }
).exports;

const length = 576 * 928;
const list = 4096, scratch = 8192, back = 128 * 1024;
const front = back + 16 + length * 4, output = front + 16 + length * 4;
const words = new Uint32Array(memory.buffer);
const inputs = [back, front].map(ptr => {
    words[(ptr + 12) / 4] = length;
    return new Uint32Array(memory.buffer, ptr + 16, length);
});
words.set([3, back, 0, front], (list + 12) / 4);
words[(output + 12) / 4] = length;
const result = new Float32Array(memory.buffer, output + 16, length * 4);
const expected = new Float32Array(result.length);
result.fill(-1);
expected.fill(-1);
const poses = [[0,608], [64,608], [128,608], [192,608], [0,736], [64,736]];
for (const [left,top] of poses) {
    for (let y = 0; y < 64; ++y) {
        for (let x = 0; x < 64; ++x) {
            const i = (927 - top - y) * 576 + left + x;
            inputs[0][i] = x % 3 ? 0xff28b215 : 0x0028b215;
            inputs[1][i] = y % 4 ? 0x00ff32ab : 0xfe38125c;
            const rgba = y % 4 === 0 ? 0xfe38125c : x % 3 ? 0xff28b215 : 0;
            for (let channel = 0; channel < 4; ++channel)
                expected[i * 4 + channel] = ((rgba >>> (8 * channel)) & 255) / 255;
        }
    }
}
const snapshot = inputs.map(input => input.slice());
assert.equal(compose(list, scratch, 0), 1);
assert.equal(compose(output, scratch, 1), 1);
assert.deepEqual(result, expected);
inputs.forEach((input, i) => assert.deepEqual(input, snapshot[i]));

for (const badList of [0, memory.buffer.byteLength - 8, list]) {
    assert.equal(compose(list, scratch, 0), 1);
    words[(list + 24) / 4] = 123; // malformed final layer
    assert.equal(compose(badList, scratch, 0), 0);
    result.fill(-1);
    assert.equal(compose(output, scratch, 1), 0);
    assert(result.every(value => value === -1));
    words[(list + 24) / 4] = front;
}
assert.equal(compose(list, 0, 0), 0);
assert.equal(compose(list, scratch, 0), 1);
assert.equal(compose(list, scratch, 1), 0); // short destination
console.log('PASS six unarmed tiles, ordered transparency, source integrity, and invalid inputs');
