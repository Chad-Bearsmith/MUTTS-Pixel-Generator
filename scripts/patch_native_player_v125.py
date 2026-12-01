"""Align the Alien glove with the unarmed hand in Shot 1."""
import argparse
from pathlib import Path
import patch_native_player_v124 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_alien_shot_glove_v125.wasm'
BASE_SHA256 = '4a736c183ace0432d5e56f7537ac25d44ba143b2a9d1cd8c3025ac695186135f'
k, w = previous.k, previous.w


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    bodies = w.code_bodies(parts[10])
    count, offset = w.ul(parts[3], 0)
    assert count == len(bodies)
    helper = previous.call(count + w.DEF_FUNCS)
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    builder = k.BUILDER - w.DEF_FUNCS
    body = bodies[builder]
    assert body.startswith(bytes.fromhex('03 08 7f 02 7d 10 7f'))
    body = body[:5] + b'\x11' + body[6:]
    # The original unarmed Armor companion lookup (also used by the v124
    # pose pass) returns a shared Color32[]. Append only the repaired clone.
    lookup = bytes.fromhex('20 07 28 02 00 41 00 20 03 10 f9 0f 21 02')
    args = k.key(k.ARMOR) + k.local(2)
    clone = bytes.fromhex('41 b4 bd bc 01 28 02 00 10 e4 47')
    fix = (args + k.NULL + helper + b'\x04\x40' + k.local(2) + clone +
           k.op(0x21, 29) + k.local(29) + b'\x04\x40' +
           args + k.local(29) + helper + b'\x04\x40' +
           k.local(29) + k.op(0x21, 2) + b'\x0b' * 3)
    bodies[builder] = k.v98.replace_once(body, lookup, lookup + fix)
    bodies.append(w.body_from_helper(HELPER))
    parts[3] = w.uleb(count + 1) + parts[3][offset:] + b'\x01'
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
