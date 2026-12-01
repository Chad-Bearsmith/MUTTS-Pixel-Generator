"""Carry the confirmed idle hand color through both Unity animation paths."""
import argparse
from pathlib import Path
import patch_native_player_v110 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_pose_hands_v111.wasm'
BASE_SHA256 = '61c2c4e02b1ba7965f399eb3708d576c6a4325964e4be7286513ddd3724cb180'
k = previous.keyed
w = previous.wasm
OWNED, COLOR = 23, 24
CLONE = bytes.fromhex('41 b4 bd bc 01 28 02 00 10 e4 47')


def patch_builder(body, helper):
    replace = k.v98.replace_once
    assert body.startswith(bytes.fromhex('03 08 7f 02 7d 0a 7f'))
    body = body[:5] + b'\x0c' + body[6:]
    gun = CLONE + k.op(0x21, 8) + k.local(8) + k.op(0x21, 13)
    body = replace(body, gun, gun + k.local(13) + k.op(0x21, OWNED))
    # Follow object identity through the shield merge and the per-pose layer
    # shift. Both sites clone a layer that may or may not be the firearm.
    for destination, prefix, suffix in (
        (2, bytes.fromhex('20 03 28 02 8c 02 0b'), bytes.fromhex('41 80 c0 04')),
        (9, bytes.fromhex('10 bc 07'), bytes.fromhex('03 40')),
    ):
        old = prefix + CLONE + k.op(0x21, destination) + suffix
        remember = k.op(0x22, COLOR)  # temporary holds the pre-clone pointer
        follow = (k.local(COLOR) + k.local(OWNED) + b'\x46\x04\x40' +
                  k.local(destination) + k.op(0x21, OWNED) + b'\x0b')
        body = replace(body, old, prefix + remember + CLONE + k.op(0x21, destination) + follow + suffix)

    # 71939 returns whether its first-idle fallback actually ran.
    call = k.op(0x10, 71939)
    body = replace(body, call + b'\x1a', call + k.op(0x21, COLOR) +
                   k.local(13) + k.local(OWNED) + k.op(0x23, 25) + k.local(COLOR) +
                   k.op(0x10, helper) + k.op(0x21, COLOR))
    # Unity separately reads the selected firearm and copies a 64x64 region
    # into a new texture via SetPixel. Substitute the verified Color32 in
    # the output register only. The freshly retrieved source stays read-only.
    sample = bytes.fromhex('20 05 20 04 41 80 06 6a 41 c0 04 6c 20 02 6a 41 02 74 6a 28 02 10')
    choose = (k.op(0x21, 6) + k.local(COLOR) + k.local(6) + k.local(COLOR) + b'\x45\x45' +
              k.local(6) + bytes.fromhex('41 18 76 41 fe 01 46 71 1b'))
    return replace(body, sample, sample + choose)


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    n, offset = w.ul(sections[3], 0)
    assert n == len(bodies)
    helper = dict(w.sections(HELPER.read_bytes()))
    assert helper[1] == b'\x01' + k.v98.v97.FALLBACK_SIGNATURE
    assert helper[3] == b'\x01\x00' and not set(helper).intersection((8, 9, 11, 12))
    bodies[k.BUILDER - w.DEF_FUNCS] = patch_builder(bodies[k.BUILDER - w.DEF_FUNCS], n + w.DEF_FUNCS)
    bodies.append(w.body_from_helper(HELPER))
    sections[3] = w.uleb(n + 1) + sections[3][offset:] + w.uleb(k.v98.v97.FALLBACK_TYPE)
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
