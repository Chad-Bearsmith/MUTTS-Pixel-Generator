const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 70 });
const moduleBytes = fs.readFileSync('prototype/native_arm_details_v128.wasm');
const { mutts_arm_details: repair } = new WebAssembly.Instance(
    new WebAssembly.Module(moduleBytes), { env: { memory } }
).exports;
const length = 576*928, key = 4096, source = 8192, copy = source + 16 + length*4;
const words = new Uint32Array(memory.buffer);
const art = new Uint32Array(memory.buffer, source+16, length);
const layer = new Uint32Array(memory.buffer, copy+16, length);
words[(source+12)/4] = words[(copy+12)/4] = length;
function select(text) {
    words[(key+8)/4] = text.length;
    new Uint16Array(memory.buffer,key+12,text.length).set(Array.from(text,c=>c.charCodeAt(0)));
}
// x marks an approved deletion. A # is an occupied texel to keep.
const cases = {
    DarkElf: [
        [224,64,30,51,['.xx','##','###','###','##']],
        [224,192,31,51,['.xx','.##','####','####','.##']]
    ],
    Skeleton: [
        [224,64,30,52,['##','###','###x','##']],
        [480,0,27,49,['###x.....##','####....####','####....####','.##......##']]
    ],
    Vampire: [
        [352,0,19,24,['x']],
        [352,0,25,51,['.###.......##','####......####','####......####','.##........##']]
    ]
};
for (const [body,patterns] of Object.entries(cases)) {
    const removals = [];
    art.fill(0x00123456);
    for (const [top,left,x,y,rows] of patterns) {
        rows.forEach((row,dy) => Array.from(row).forEach((ch,dx) => {
            if (ch === '.') return;
            const i = (927-top-y-dy)*576 + left+x+dx;
            art[i] = 0xff000000 + i;
            if (ch === 'x') removals.push(i);
        }));
    }
    layer.set(art);
    const original = art.slice(), expected = art.slice();
    for (const i of removals) expected[i] = 0;
    for (const invalid of ['Elf#0', body+'Armor#0', body]) {
        select(invalid);
        assert.equal(repair(key,source,copy),0);
        assert.deepEqual(layer,original);
    }
    select(body+'#24');
    assert.equal(repair(key,source,source),0);
    assert.equal(repair(key,source,copy),removals.length);
    assert.deepEqual(layer,expected);
    assert.deepEqual(art,original);
    assert.equal(repair(key,source,copy),0);
    // Reject an edited clone in this pose, but repair independent valid poses.
    layer.set(original);
    layer[removals[0]] = 0xff675432;
    const partial = expected.slice();
    const firstTop = patterns[0][0], firstLeft = patterns[0][1];
    const inFirst = removals.filter(i => 927-Math.floor(i/576) < firstTop+64 &&
        927-Math.floor(i/576) >= firstTop && i%576 >= firstLeft && i%576 < firstLeft+64);
    for (const i of inFirst) partial[i] = layer[i];
    assert.equal(repair(key,source,copy),removals.length-inFirst.length);
    assert.deepEqual(layer,partial);
    layer.set(original);
    art[removals[0]] = layer[removals[0]] = 0;
    assert.equal(repair(key,source,copy),removals.length-inFirst.length);
}
console.log('PASS five guarded arm poses, varying colors, immutable sources and independent skips');
