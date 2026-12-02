// The v4 source supplies possible joins. The current Body and gun own the decision.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const fixtures = require('../prototype/body_pixels_v136.json');
const memory = new WebAssembly.Memory({initial: 80});
function helper(name) {
    const bytes = fs.readFileSync('prototype/native_' + name + '_v136.wasm');
    return new WebAssembly.Instance(new WebAssembly.Module(bytes), {env: {memory}}).exports;
}
const {drakosha_tail: dragon} = helper('drakosha');
const {body_joins: joins} = helper('joins');
const count = 576 * 928, words = new Uint32Array(memory.buffer);
const owned = 16384, firearm = owned + 16 + count * 4;
function atlas(ptr) {
    words[(ptr + 12) / 4] = count;
    return new Uint32Array(memory.buffer, ptr + 16, count);
}
const body = atlas(owned), gun = atlas(firearm);
const at = ([x, y]) => (927 - y) * 576 + x;
function key(ptr, name) {
    words[(ptr + 8) / 4] = name.length;
    new Uint16Array(memory.buffer, ptr + 12, name.length).set(Array.from(name, c => c.charCodeAt(0)));
    return ptr;
}
const armor = key(8192, 'Alien#00CCFF');
const selected = key(4096, 'Drakosha#AB4723');
assert.equal(dragon(selected, armor, 0), 1);
assert.equal(dragon(selected, key(9000, 'Alien Costume#00CCFF'), 0), 0);
assert.equal(dragon(key(5000, 'DrakoshaExtra#AB4723'), armor, 0), 0);
body.fill(0xff776655);
const expected = body.slice();
for (const [y, left, end] of fixtures.drakoshaTailSpans) {
    expected.fill(0, at([left, y]), at([end, y]));
}
assert.equal(dragon(selected, armor, owned), 1);
assert.deepEqual(body, expected);
const ids = {FireLizard: 2, Furry: 7, Lizard: 8, Merman: 9, Werewolf: 10};
for (const [name, samples] of Object.entries(fixtures.armedBodyFills)) {
    body.fill(0);
    gun.fill(0);
    const expected = body.slice();
    for (const [index, {donor, targets}] of samples.entries()) {
        const color = 0xff771100 + index;
        expected[at(donor)] = body[at(donor)] = color;
        for (const [i, spot] of targets.entries()) {
            const pixel = at(spot);
            if (i % 3 === 0) gun[pixel] = 0xff123456;
            else if (i % 3 === 1) expected[pixel] = body[pixel] = 0xff222222;
            else expected[pixel] = color;
        }
    }
    const original = body.slice(), weapon = gun.slice();
    joins(0, owned, firearm);
    joins(ids[name], owned, owned);
    assert.deepEqual(body, original);
    joins(ids[name], owned, firearm);
    assert.deepEqual(body, expected, name);
    assert.deepEqual(gun, weapon, name);
}
console.log('PASS Drakosha tail bounds, selected layers, armed joins, swatches and occlusion');
