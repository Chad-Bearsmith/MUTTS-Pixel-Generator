'use strict';

const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const poses = require('../diagnostics/animation/v112-gear-poses.json');
const { cases } = require('../prototype/fixtures_v82.json');

const memory = new WebAssembly.Memory({ initial: 112 });
const binary = fs.readFileSync(path.join(__dirname, '../prototype/native_pose_gear_v112.wasm'));
const { mutts_pose_gear: apply } = new WebAssembly.Instance(
  new WebAssembly.Module(binary), { env: { memory } }
).exports;
const words = new Uint32Array(memory.buffer), length = 576 * 928;
const list = 4096, item = 8192, gun = item + (length + 4) * 4, back = gun + (length + 4) * 4;
function pixels(ptr) {
  words[ptr / 4 + 3] = length;
  return words.subarray(ptr / 4 + 4, ptr / 4 + 4 + length);
}
function layers(...items) {
  words[list / 4 + 3] = items.length;
  words.set(items, list / 4 + 4);
}
const owner = pixels(item), weapon = pixels(gun), rear = pixels(back);
const index = (x, y, row = 1, frame = 1) => (927 - row * 64 - y) * 576 + (frame - 1) * 64 + x;
const rgba = ([r,g,b,a]) => (r + g * 256 + b * 65536 + a * 16777216) >>> 0;
const ids = { Cape: 1, Apache: 3, Alien: 4, Angel: 5, Dracula: 6, Hellsing: 11, 'Snow Rider': 12 };
for (const [name, groups] of Object.entries(poses)) {
  const fixture = cases.find(c => c.sourceFile.includes(';' + name + '.'));
  const colors = new Map(fixture.changed.map(p => [[p.x,p.y].join(), rgba(p.after)]));
  const sites = groups.flatMap(({ idleSites, placements }) =>
    placements.flatMap(([row, frame, dx, dy]) => idleSites.map(([x, y]) =>
      [index(x + dx, y + dy, row, frame), colors.get([x,y].join())])));
  for (const occluded of [false, true]) {
    const canary = 0xff87a7b4;
    owner.fill(canary);
    weapon.fill(0);
    rear.fill(0xff343434);
    layers(item, back, gun);
    if (name === 'Cape') owner[index(27,19)] = colors.get('27,17');
    if (name === 'Angel') owner[index(25,19)] = colors.get('26,18');
    if (name === 'Hellsing') owner[index(28,19)] = colors.get('27,17');
    if (name === 'Alien' || name === 'Dracula') {
      owner[index(28,19)] = colors.get(name === 'Alien' ? '27,18' : '26,14');
      owner[name === 'Alien' ? index(26,19) : index(27,22)] = colors.get('27,19');
      owner[index(29,274)] = colors.get('26,15') || 0;
    }
    for (const [i] of sites) {
      if (name === 'Cape' || name === 'Hellsing') owner[i] = 0;
      if (occluded) weapon[i] = 0xfe718293;
    }
    const expected = owner.slice(), gunBefore = weapon.slice(), backBefore = rear.slice();
    if (!occluded) for (const [i, color] of sites) expected[i] = color;
    assert.equal(apply(ids[name], item, back, list, gun), sites.length ? ids[name] : 0);
    assert.deepEqual(owner, expected, name);
    assert.deepEqual(weapon, gunBefore);
    assert.deepEqual(rear, backBefore);
  }
}
// Original Apache shadow silhouette, before and after the first-idle erase.
const shadowRows = ['.####.####........', '.############.....', '.#############....',
  '.##############...', '################..', '#################.', '#################.',
  '#################.', '.################.', '.#################', '.#################',
  '.################.', '..########..##..#.', '..########......#.', '..########......#.',
  '..######..........', '...####...........'];
for (const erased of [false, true]) {
  rear.fill(0);
  weapon.fill(0);
  for (const [y, row] of shadowRows.entries())
    for (let x = 0; x < row.length; ++x)
      if (row[x] === '#') rear[index(x + 20,y + 2)] = 0xff123456;
  if (erased) rear[index(27,17)] = 0;
  rear[index(27,17,2)] = 0xff010203;
  layers(item, back, gun);
  const expected = rear.slice();
  expected[index(27,17,2)] = 0;
  assert.equal(apply(3, item, back, list, gun), 3);
  assert.deepEqual(rear, expected);
}
layers(back, gun);
assert.equal(apply(3, item, back, list, gun), 0);
layers(item, item, gun);
assert.equal(apply(3, item, back, list, gun), 0);
layers(item, back);
assert.equal(apply(3, item, back, list, gun), 0);
layers(item, back, gun);
assert.equal(apply(0, item, back, list, gun), 0);
assert.equal(apply(3, item, back, list, 0), 0);
console.log('PASS pose footprints, original idle fixtures, whole-array bounds, layer and firearm controls');
