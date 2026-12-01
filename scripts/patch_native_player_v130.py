"""Move eight face masks with the head in the second Block frame."""
import argparse
from pathlib import Path
import patch_native_player_v129 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_block_mask_v130.wasm'
BASE_SHA256 = '88b651c897ba358895928f5603f9d3790324b7fdad0fd98a0cf04787e13a71d8'
k, w = previous.k, previous.w


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    bodies = w.code_bodies(parts[10])
    count, offset = w.ul(parts[3], 0)
    assert count == len(bodies)
    helper = k.op(0x10, count + w.DEF_FUNCS)
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    builder = k.BUILDER - w.DEF_FUNCS
    body = bodies[builder]
    assert body.startswith(bytes.fromhex('03 08 7f 02 7d 12 7f'))
    body = body[:5] + b'\x13' + body[6:]
    # CharacterBuilder field 68 supplies the effective Mask key. The original
    # GetPixels result stays in local 1 until a private copy passes validation.
    mask_key = k.key(68)
    lookup = mask_key + bytes.fromhex('41 00 20 03 10 f9 0f 21 01')
    args = mask_key + k.local(1)
    clone = bytes.fromhex('41 b4 bd bc 01 28 02 00 10 e4 47')
    fix = (args + k.NULL + helper + b'\x04\x40' + k.local(1) + clone +
           k.op(0x22, 31) + b'\x04\x40' + args + k.local(31) + helper +
           b'\x04\x40' + k.local(31) + k.op(0x21, 1) + b'\x0b' * 3)
    bodies[builder] = k.v98.replace_once(body, lookup, lookup + fix)
    bodies.append(w.body_from_helper(HELPER))
    parts[3] = w.uleb(count + 1) + parts[3][offset:] + b'\x01'
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
