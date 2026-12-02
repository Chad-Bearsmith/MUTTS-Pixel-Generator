"""Protect reviewed Slash 3 arcs on the private Weapon and Firearm layers."""
import argparse
import json
import re
import struct
from pathlib import Path

import patch_native_player_v134 as previous

ROOT, k, w = previous.ROOT, previous.k, previous.w
BASE_SHA256 = '557f2cdc90ec69defe4a5302591768ccf18d9751492f23ee8e195587b59c33fc'
HELPER = ROOT / 'prototype/native_slash_v135.wasm'
MASKS = ROOT / 'prototype/slash_masks_v135.json'
const = previous.previous.positive_i32


def catalogue(records=None):
    if records is None:
        records = json.loads(MASKS.read_text())
    table = bytearray()
    for category, label in enumerate(('Weapon', 'Firearm')):
        for item, tile in records[label].items():
            name = item.replace(' ', '').encode('ascii')
            # Each reviewed tile is cropped to its occupied bounds. A star
            # marks the effect, a hash marks original item art, a dot is clear.
            occupancy = bytearray(64 * 64)
            spans = []
            for y, line in enumerate(tile['rows'], tile['y']):
                x = tile['x']
                assert 0 <= x <= x + len(line) <= 64 and 0 <= y < 64 and set(line) <= set('.#*')
                occupancy[y * 64 + x:y * 64 + x + len(line)] = bytes(ch != '.' for ch in line)
                spans.extend((y, x + m.start(), x + m.end()) for m in re.finditer(r'\*+', line))
            silhouette = 2166136261
            for occupied in occupancy:
                silhouette = ((silhouette ^ occupied) * 16777619) & 0xffffffff
            assert 0 < len(name) < 256 and 0 < len(spans) < 256
            table.extend(struct.pack('<BBBI', len(name), category, len(spans), silhouette))
            table.extend(name)
            for span in spans:
                table.extend(bytes(span))
    return bytes(table) + b'\x00'


def patch_builder(body, dispatch):
    # The existing Weapon clone is shared with the v114/v116 repairs. Query
    # the selected swatched source, and only paint the independently owned copy.
    for ptr, mode in ((2, 0), (25, 1)):
        args = k.key(48) + k.local(ptr) + const(mode)
        old = args + k.op(16, 71947)
        body = k.v98.replace_once(body, old, old + args + k.op(16, dispatch) + b'\x72')
    # The firearm clone is ready before shield composition and hand correction.
    old = k.key(52) + k.local(25) + k.local(13) + k.op(16, 71948) + b'\x1a'
    owned = k.local(13) + k.local(25) + b'\x47\x04\x40'
    paint = k.key(52) + k.local(13) + const(3) + k.op(16, dispatch) + b'\x1a\x0b'
    return k.v98.replace_once(body, old, old + owned + paint)


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == b'\x01' + k.v98.v97.FALLBACK_SIGNATURE
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    count, pos = w.ul(parts[3], 0)
    bodies = w.code_bodies(parts[10])
    assert count == len(bodies) and 12 not in parts
    worker = count + w.DEF_FUNCS
    idx = previous.BUILDER - w.DEF_FUNCS
    bodies[idx] = patch_builder(bodies[idx], worker + 1)
    bodies.append(w.body_from_helper(HELPER))

    # Keep the catalogue out of the player's static memory map. memory.init
    # reads our passive data segment into an aligned temporary stack frame.
    table = catalogue()
    stack_size = const((len(table) + 15) & ~15)
    segments, start = w.ul(parts[11], 0)
    stack = b'\x23\x00'
    reserve = stack + stack_size + b'\x6b' + k.op(0x22, 3) + b'\x24\x00'
    init = k.local(3) + k.NULL + const(len(table)) + b'\xfc\x08' + w.uleb(segments) + b'\x00'
    call = b''.join(k.local(i) for i in range(4)) + k.op(16, worker)
    restore = k.local(3) + stack_size + b'\x6a\x24\x00'
    bodies.append(bytes.fromhex('01 01 7f') + reserve + init + call + restore + b'\x0b')
    parts[3] = w.uleb(count + 2) + parts[3][pos:] + w.uleb(k.v98.v97.FALLBACK_TYPE) + b'\x01'
    parts[10] = k.tail.code(bodies)
    parts[11] = w.uleb(segments + 1) + parts[11][start:] + b'\x01' + w.uleb(len(table)) + table
    # The DataCount section precedes Code in the WebAssembly binary format.
    sections = [(sid, data) for sid, data in parts.items() if sid < 10]
    return k.tail.module(sections + [(12, w.uleb(segments + 1)), (10, parts[10]), (11, parts[11])])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
