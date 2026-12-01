'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

const memory = new WebAssembly.Memory({ initial: 224 });
const wasm = fs.readFileSync(path.join(__dirname, '../prototype/native_pose_hands_v111.wasm'));
const { mutts_pose_hands: tint } = new WebAssembly.Instance(
  new WebAssembly.Module(wasm), { env: { memory } }
).exports;
const words = new Uint32Array(memory.buffer);
const width = 576, length = width * 928;
const source = 0x1000, copy = 0x220000, scratch = 0x440000;
const original = new Uint32Array(memory.buffer, source + 16, length);
const rendered = new Uint32Array(memory.buffer, copy + 16, length);
const ref = 486171, idle = 820 * width + 20, header = 920 * width;
const arm = 0xffaabbcc, glove = 0xff112233, raw = 0xfe998877;
const set = (offset, value) => { words[(scratch + offset) / 4] = value; };
const marker = color => color - 0x01000000;

function trial({ status = 1, fallback = 0, overlay = 0, fresh = 0, absent = 1,
                 armFresh = 1, count = 7, color = arm, mismatched = false,
                 target = copy, expected = 0 }) {
  words.fill(0);
  words[source / 4 + 3] = words[copy / 4 + 3] = length;
  set(446696, status);
  set(446704, color);
  set(446608, armFresh);
  set(446612, fresh);
  set(411668, absent);
  set(2584832 + 4 * ref, arm);
  set(4722944 + 4 * ref, overlay);
  original.fill(raw, idle, idle + count);
  original[0] = original[1] = original[header] = raw;
  rendered.set(original);
  rendered.fill(marker(color), idle, idle + count);
  if (mismatched) rendered[idle] = raw;
  rendered[1] = glove; // the shield covered a hand marker
  rendered[2] = raw;   // another layer added a marker-shaped pixel
  const untouched = original.slice(), wanted = rendered.slice();
  if (expected) wanted[0] = expected;
  assert.equal(tint(source, target, scratch, fallback) >>> 0, expected);
  assert.deepEqual(original, untouched);
  assert.deepEqual(rendered, wanted);
}

trial({ expected: marker(arm) });
trial({ color: 0xff000000, expected: 0xfe000000, count: 9 });
trial({ status: 0, fallback: 1, expected: marker(arm) });
trial({ status: 0, fallback: 1, overlay: glove, fresh: 1, color: glove, expected: marker(glove) });
trial({ status: 0, fallback: 1, overlay: 0x00c0ffee, fresh: 1, expected: marker(arm) });
trial({ status: 2 });
trial({ status: 6 });
trial({ status: 0, fallback: 1, armFresh: 0 });
trial({ status: 0, fallback: 1, absent: 0 });
trial({ mismatched: true });
trial({ count: 8 });
trial({ color: 0xfeabcdef });
trial({ target: 0 });
console.log('PASS animation hand provenance, source immutability, occlusion and rejected inputs');
