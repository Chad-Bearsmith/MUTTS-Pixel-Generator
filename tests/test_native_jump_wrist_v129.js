const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 70 });
const moduleBytes = fs.readFileSync('prototype/native_jump_wrist_v129.wasm');
const { mutts_jump_wrist: repair } = new WebAssembly.Instance(
    new WebAssembly.Module(moduleBytes), { env: { memory } }
).exports;

const length = 576 * 928;
const bodyKey = 4096, headKey = 4352, source = 8192, copy = source + 16 + length * 4;
const words = new Uint32Array(memory.buffer);
const art = new Uint32Array(memory.buffer, source + 16, length);
const layer = new Uint32Array(memory.buffer, copy + 16, length);
words[(source + 12) / 4] = words[(copy + 12) / 4] = length;
function key(address, value) {
    words[(address + 8) / 4] = value.length;
    new Uint16Array(memory.buffer, address + 12, value.length).set(Array.from(value, c => c.charCodeAt(0)));
}
function index(frame, x, y) {
    return (927 - 352 - y) * 576 + (frame - 1) * 64 + x;
}
// Original alpha and color roles, starting at x=24. Dots are transparent.
const shapes = {
    Lizard: [
        ['.##..........vv.', '#vv#........vvv#', '#vv#v.......#ss#', '.##vv.......v##.', '...#........#...'],
        ['.##..........v#.', '#vv#.........vv#', '#vv#.........ss#', '.##vv.......v##.', '..##v.......#...', '...##...........']
    ],
    FireLizard: [
        ['.##..........vv.', '#vv#........####', '#vv#v.......#ss#', '.##vv.......v##.', '...#........#...'],
        ['.##.........vvv.', '#vv#........vvv#', '#vv#........#ss#', '.##vv.......v##.', '..##v.......#...', '...##...........']
    ]
};
for (const [body, frames] of Object.entries(shapes)) {
    for (const shade of [0xff034844, 0xff000000, 0xffffffff]) {
        const roles = { '#': 0xff000000, s: shade, v: 0xffa07932 };
        art.fill(0x00123456);
        for (const frame of [2, 3]) {
            frames[frame - 2].forEach((row, dy) => Array.from(row).forEach((role, dx) => {
                if (role !== '.') art[index(frame, 24 + dx, 44 + frame + dy)] = roles[role];
            }));
        }
        const original = art.slice(), expected = art.slice();
        for (const frame of [2, 3]) {
            const top = 44 + frame;
            // All sixteen other bodies use this front-hand pattern in both poses.
            ['.##.', '#ss#', '#ss#'].forEach((row, dy) => Array.from(row).forEach((role, dx) => {
                const i = index(frame, 36 + dx, top + dy);
                if (role !== '.') expected[i] = roles[role];
                else if (art[i] >>> 24) expected[i] = 0;
            }));
        }
        layer.set(original);
        key(bodyKey, body + '#swatch');
        for (const head of ['Lizard#swatch','FireLizard#swatch','malformed']) {
            key(headKey, head);
            assert.equal(repair(bodyKey, headKey, source, copy), 0);
            assert(layer.every((v, i) => v === original[i]));
        }
        key(headKey, 'Human#swatch');
        assert.equal(repair(bodyKey, headKey, source, source), 0);
        key(bodyKey, 'FireLizardArmor#swatch');
        assert.equal(repair(bodyKey, headKey, source, copy), 0);
        key(bodyKey, body + '#swatch');
        for (const head of ['Human#swatch','']) {
            layer.set(original);
            key(headKey, head);
            assert.equal(repair(bodyKey, headKey, source, copy), 2);
            assert(layer.every((v, i) => v === expected[i]));
            assert(art.every((v, i) => v === original[i]));
        }
        // A changed Jump 2 clone must still allow a verified Jump 3.
        layer.set(original);
        layer[index(2, 37, 46)] = 0xffa13256;
        const guarded = layer.slice();
        assert.equal(repair(bodyKey, headKey, source, copy), 1);
        assert(layer.every((v, i) => v === (i % 576 >= 128 ? expected[i] : guarded[i])));
    }
}
console.log('PASS Lizard jump wrists, both reptilian head guards, swatch donors and per-pose validation');
