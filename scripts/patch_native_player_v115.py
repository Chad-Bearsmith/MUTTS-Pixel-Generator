"""Restore the missing Pistol roll pose on the private firearm clone."""
import argparse
from pathlib import Path

import patch_native_player_v114 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_pistol_roll_v115.wasm'
BASE_SHA256 = 'a134a264f6c32febcaa68795e431bb8be90cfc3ff6a15c3a71168466fd076871'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # Local 25 is free after the v114 Weapon lookup. Save GetPixels before
    # Unity clones it, so the helper can check both source and destination.
    gun = k.key(k.FIREARM)
    lookup = gun + k.NULL + k.local(3) + k.op(16, 2041)
    clone = previous.hands.CLONE + k.op(33, 8) + k.local(8) + k.op(33, 13)
    repair = gun + k.local(25) + k.local(13) + k.op(16, helper) + b'\x1a'
    return k.v98.replace_once(body, lookup + clone,
                              lookup + k.op(0x22, 25) + clone + repair)


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    count, offset = w.ul(sections[3], 0)
    assert count == len(bodies)
    helper = dict(w.sections(HELPER.read_bytes()))
    assert helper[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert helper[3] == b'\x01\x00' and not set(helper).intersection((8, 9, 11, 12))
    i = k.BUILDER - w.DEF_FUNCS
    bodies[i] = patch_builder(bodies[i], count + w.DEF_FUNCS)
    bodies.append(w.body_from_helper(HELPER))
    sections[3] = w.uleb(count + 1) + sections[3][offset:] + b'\x01'
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
