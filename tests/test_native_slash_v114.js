// Original row 9, frame 3 art, independent of the native helper's row spans.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const tiles = require('./v114-weapon-tiles.json');
const memory = new WebAssembly.Memory({ initial: 40 });
const moduleBytes = fs.readFileSync('prototype/native_slash_v114.wasm');
const { mutts_slash: slash } = new WebAssembly.Instance(new WebAssembly.Module(moduleBytes), { env: { memory } }).exports;
const key = 4096, layer = 8192, count = 576 * 928;
const words = new Uint32Array(memory.buffer);
const pixels = new Uint32Array(memory.buffer, layer + 16, count);
const white = 0xffffffff;
const expectedCounts = { Axe: 60, Sword: 63, 'Magic Wand': 91, Broadsword: 0 };

function setKey(name) {
    words[(key + 8) / 4] = name.length;
    const chars = new Uint16Array(memory.buffer, key + 12, name.length);
    for (let i = 0; i < name.length; i++) chars[i] = name.charCodeAt(i);
}

function checkSkip() {
    const before = pixels.slice();
    assert.equal(slash(key, layer, 1), 0);
    assert.deepEqual(pixels, before);
}

for (const [name, tile] of Object.entries(tiles)) {
    const itemKey = name.replaceAll(' ', '') + '#test';
    for (const color of [0xffcfe6f9, 0xff20285b, 0xffcab900, 0xff000000]) {
        setKey(itemKey);
        words[(layer + 12) / 4] = count;
        pixels.fill(0);
        pixels[0] = color;
        const effect = [], weapon = [];
        tile.rows.forEach((row, y) => Array.from(row).forEach((value, x) => {
            const pos = (927 - 576 - tile.y - y) * 576 + 128 + tile.x + x;
            if (value === '.') return;
            pixels[pos] = color; // Same RGBA on art and effect exposes color-wide recolors.
            (value === '*' ? effect : weapon).push(pos);
        }));
        assert.equal(effect.length, expectedCounts[name]);
        if (!effect.length) {
            checkSkip();
            continue;
        }
        const source = pixels.slice();
        assert(slash(key, layer, 0));
        assert.deepEqual(pixels, source);
        const expected = source.slice();
        for (const pos of effect) expected[pos] = white;
        assert(slash(key, layer, 1));
        assert.deepEqual(pixels, expected);
        checkSkip();
        pixels.set(source);
        for (const [pos, bad] of [[effect.at(-1), 0], [effect[1], 0xff123456],
                                   [weapon[0], 0xfe112233], [(927 - 576) * 576 + 128, color]]) {
            pixels[pos] = bad;
            checkSkip();
            pixels[pos] = source[pos];
        }
        for (const wrong of ['Empty#test', itemKey.replace('#', 'X'), 'Broadsword#test']) {
            setKey(wrong);
            checkSkip();
        }
        setKey(itemKey);
        words[(layer + 12) / 4] = count - 1;
        checkSkip();
        assert.equal(slash(key, 0, 1), 0);
        assert.equal(slash(0, layer, 1), 0);
    }
}
console.log('PASS isolated Weapon masks, palette collisions, source immutability and mismatch guards');
