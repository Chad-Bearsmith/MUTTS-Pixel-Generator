"""Carry the five starter melee items on the shared private Weapon clone during climbs."""
import argparse
from pathlib import Path

import patch_native_player_v115 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_climb_weapons_v116.wasm'
BASE_SHA256 = 'ab9a7bd093e111ff1586ec0510b7993a75d3aaa7b5c8e3af1c102861acfb57bb'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # Extend both v114 Weapon calls so slash and climb edits share its clone.
    # Both helpers run even if the first succeeds. An accepted edit from
    # either helper is enough to substitute the private array.
    for pointer, mode in [(2, k.NULL), (25, k.ONE)]:
        args = k.key(48) + k.local(pointer) + mode
        slash = args + k.op(16, 71947)
        body = k.v98.replace_once(body, slash, slash + args + k.op(16, helper) + b'\x72')
    return body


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
