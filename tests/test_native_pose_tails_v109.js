'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const poses = require('../diagnostics/animation/v109-tail-fixtures.json');
const helper = fs.readFileSync(path.join(__dirname, '../prototype/native_pose_tails_v109.wasm'));
const memory = new WebAssembly.Memory({initial: 96});
const {mutts_pose_tails: repair} = new WebAssembly.Instance(new WebAssembly.Module(helper), {env: {memory}}).exports;
const words = new Uint32Array(memory.buffer);
const width = 576, height = 928, count = width * height;
const ownedBody = 4096, firearm = ownedBody + 16 + 4 * count;
function atlas(address) {
    words[(address + 12) / 4] = count;
    return new Uint32Array(memory.buffer, address + 16, count);
}
const body = atlas(ownedBody), gun = atlas(firearm);
const pos = (row, frame, x, y) => (height - 1 - 64 * row - y) * width + 64 * (frame - 1) + x;

for (const [name, id] of [['Furry', 7], ['Merman', 9], ['Werewolf', 10]]) {
    for (const [outline, shade] of [[0xff000000, 0xff614a31], [0xffcc1177, 0xff441199], [0xff334455, 0xff334455]]) {
        for (const gunAlpha of [0, 1, 254, 255]) {
            body.fill(0);
            gun.fill(0);
            body[pos(1, 1, 28, 19)] = outline;
            body[name === 'Merman' ? pos(1, 1, 26, 21) : pos(1, 1, 25, 19)] = shade;
            const writes = [];
            for (const pose of poses.filter(p => p.body === name)) {
                for (const [dy, line] of pose.pixels.entries()) {
                    for (const [dx, pixel] of [...line].entries()) {
                        const i = pos(pose.row, pose.frame, pose.x + dx, pose.y + dy);
                        if (pixel === '#') body[i] = 0xffbeef34;
                        if (pixel === 'O' || pixel === 'S') {
                            gun[i] = (gunAlpha << 24) | 0x163489;
                            if (!gunAlpha) writes.push([i, pixel === 'O' ? outline : shade]);
                        }
                    }
                }
            }
            const expected = body.slice(), source = gun.slice();
            for (const [i, color] of writes) expected[i] = color;
            for (let pass = 0; pass < 2; ++pass) {
                repair(id, ownedBody, firearm);
                assert.deepEqual(body, expected, name + ' repair sites and palette');
                assert.deepEqual(gun, source, 'firearm source');
            }
        }
    }
}

// Both headers are valid, but the second array overlaps the owned Body.
words[(ownedBody + 64 + 12) / 4] = count;
const snapshot = new Uint8Array(memory.buffer).slice();
for (const args of [[8, ownedBody, firearm], [7, ownedBody, ownedBody], [7, 0, firearm],
                    [7, ownedBody, ownedBody + 64],
                    [9, ownedBody + 1, firearm], [10, ownedBody, memory.buffer.byteLength - 32]]) {
    assert.equal(repair(...args), 0);
}
assert.deepEqual(new Uint8Array(memory.buffer), snapshot);
body[pos(1, 1, 28, 19)] = 0;
const missingOutline = body.slice();
assert.equal(repair(9, ownedBody, firearm), 0);
assert.deepEqual(body, missingOutline);
console.log('PASS 28 armed Body poses, live palette donors, firearm alpha, idempotence and invalid inputs');
