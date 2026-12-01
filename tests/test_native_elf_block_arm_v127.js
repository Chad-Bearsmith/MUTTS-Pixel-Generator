const assert = require('node:assert/strict');
const fs = require('node:fs');
const memory = new WebAssembly.Memory({ initial: 70 });
const helper = new WebAssembly.Module(fs.readFileSync('prototype/native_elf_block_arm_v127.wasm'));
const { mutts_elf_block_arm: align } = new WebAssembly.Instance(helper, { env: { memory } }).exports;
const length = 576 * 928, key = 4096, source = 8192, copy = source + 16 + length * 4;
const words = new Uint32Array(memory.buffer);
const name = new Uint16Array(memory.buffer, key + 12, 12);
function select(text) {
    words[(key + 8) / 4] = text.length;
    name.set(Array.from(text, c => c.charCodeAt(0)));
}
select('Elf#16');
const art = new Uint32Array(memory.buffer, source + 16, length);
const layer = new Uint32Array(memory.buffer, copy + 16, length);
words[(source+12)/4] = words[(copy+12)/4] = length;
const at = (x,y) => (927-736-y)*576+64+x;
// Distinct colors reveal reversed order and overlapping source/destination mistakes.
const rows = ['..xx........', '.xxx........', 'xxxx......xx', 'xxxx......xx', '.xx.........'];
art.fill(0x00223344);
const expected = art.slice();
for (const [row,pattern] of rows.entries()) {
    for (const [col,ch] of [...pattern].entries()) {
        if (ch === 'x') {
            const i = at(25+col,49+row);
            art[i] = 0xff123400 + row*12+col;
            expected[i] = 0;
        }
    }
}
for (const [row,pattern] of rows.entries()) {
    for (const [col,ch] of [...pattern].entries()) {
        if (ch === 'x') expected[at(26+col,50+row)] = art[at(25+col,49+row)];
    }
}
layer.set(art);
const original = art.slice();
assert.equal(align(key,source,copy),1);
assert.deepEqual(layer,expected);
assert.deepEqual(art,original);
function skip(k,s,c) {
    const before = layer.slice(), beforeSource = art.slice();
    assert.equal(align(k,s,c),0);
    assert.deepEqual(layer,before);
    assert.deepEqual(art,beforeSource);
}
skip(key,source,copy); // already corrected
layer.set(art);
for (const other of ['DarkElf#16','ElfArmor#16','Elf']) {
    select(other);
    skip(key,source,copy);
}
select('Elf#16');
skip(key,source,source);
skip(0,source,copy);
skip(key,0,copy);
skip(key,source,0);
layer[at(37,53)] = 0xff999999;
skip(key,source,copy); // occupied only in clone
art[at(37,53)] = layer[at(37,53)];
skip(key,source,copy); // changed source silhouette
console.log('PASS Elf Block 2 position, swatched pixels, source integrity and negative controls');
