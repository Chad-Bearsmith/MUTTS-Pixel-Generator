const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 68 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_death_firearms_v119.wasm'));
const { mutts_death_firearms: repair } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const words = new Uint32Array(memory.buffer);
const key = 4096, source = 8192, length = 576 * 928, copy = source + 16 + length * 4;
const original = new Uint32Array(memory.buffer, source + 16, length);
const owned = new Uint32Array(memory.buffer, copy + 16, length);
const index = (x, y) => (927 - y) * 576 + x;
const revolver = ['.##..........','####.........','.###.........','.###.........','.###.........',
                  '.####........','.####........','.###h#.......','.##mhh#....#.','.###hh#....h#',
                  '..#.##.....h#','...........#.'];
const stels = ['.###.........','.###.........','.###.........','.###.........','####.........',
               '.###.........','.###.........','.####........','.###h#.......','.###hh#....#.',
               '.###hh#....h#','..#.##.....h#','...........#.'];
const shotgun = ['.....###########','.###############','##m#hhh########.','####hh#..#hh#...',
                 '.#####....##....'];
function stamp(pixels, x0, y0, rows, getColor) {
    rows.forEach((row, y) => Array.from(row).forEach((ch, x) => {
        if (ch !== '.') pixels[index(x0+x,y0+y)] = getColor(ch,x,y);
    }));
}
function setKey(value) {
    words[(key + 8) / 4] = value.length;
    new Uint16Array(memory.buffer, key + 12, value.length).set(Array.from(value, c => c.charCodeAt(0)));
}
function color(ch,x,y) {
    if (ch === 'm') return 0xfc112244;
    return ch === 'h' ? 0xfe83b518 : 0xff112233 + y*97+x;
}
function skipped() {
    const before = owned.slice();
    assert.equal(repair(key, source, copy), 0);
    assert.deepEqual(owned, before);
}
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
for (const [name, rows, y] of [['Revolver',revolver,42],['StelsPistol',stels,41]]) {
    original.fill(0x00112233);
    stamp(original,25,544+y,rows,color);
    const saved = original.slice(), expected = original.slice();
    stamp(expected,25,800+y,rows,color);
    owned.set(original);
    setKey(name+'#4');
    assert.equal(repair(key,source,copy),1);
    assert.deepEqual(owned,expected);
    assert.deepEqual(original,saved);
    skipped();
    owned.set(original);
    owned[index(25,544+y)] ^= 1;
    skipped();
    owned.set(original);
    original[index(2,805)] = owned[index(2,805)] = 0xff112233;
    skipped();
    owned.set(saved); original.set(saved);
    setKey('Pistol#4');
    skipped();
}
original.fill(0x00112233);
stamp(original,27,849,shotgun,color);
for (const x of [92,160]) {
    stamp(original,x,852,shotgun,(ch,dx,dy) => ch === 'm' ? 0xff445577 : color(ch,dx,dy));
}
const saved = original.slice(), expected = original.slice();
for (const x of [92,160]) stamp(expected,x,852,shotgun,() => 0);
stamp(expected,157,852,['.##.','#hh#','#hh#','.##.'],ch=> ch==='h' ? color('h') : color('#',5,0));
owned.set(original);
setKey('Shotgun#default');
assert.equal(repair(key,source,copy),1);
assert.deepEqual(owned,expected);
assert.deepEqual(original,saved);
skipped();
owned.set(original);
for (const k of ['2-Shotgun#1','ShotgunCase#1','Shotgun','Empty']) {
    setKey(k);
    skipped();
}
setKey('Shotgun#default');
for (const [ix, val] of [[index(97,852),0xff123456],[index(105,819),0xff111111],
                         [index(31,851),0xff83b518]]) {
    owned[ix]=original[ix]=val;
    skipped();
    owned[ix]=original[ix]=saved[ix];
}
assert.equal(repair(key, source, source),0);
assert.equal(repair(key, 0, copy),0);
assert.deepEqual(original,saved);
console.log('PASS firearm death poses, marked Shotgun hands, original source and unrelated pixels');
