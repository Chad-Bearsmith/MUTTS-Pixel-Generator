"""Restore the middle Space Back death pose on a private Back layer."""
import argparse
from pathlib import Path

import patch_native_player_v117 as previous
from patch_native_player_v111 import CLONE

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_space_back_v118.wasm'
BASE_SHA256 = '97452fef6e3f15065bcad241974850cb30f76f13dde365458f6e62dcf0c23faa'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # Back is the first ordered layer lookup. Local 25 is available until
    # the later Weapon and Firearm lookups. Probe before allocating a clone.
    back = k.key(64)
    lookup = back + k.NULL + k.local(3) + k.op(16, 2041) + k.op(33, 2)
    probe = back + k.local(2) + k.NULL + k.op(16, helper)
    clone = k.local(2) + CLONE + k.op(33, 25)
    paint = back + k.local(2) + k.local(25) + k.op(16, helper)
    conditional = b'\x04\x40'
    return k.v98.replace_once(body, lookup, lookup + probe + conditional + clone +
                              paint + conditional + k.local(25) + k.op(33, 2) + b'\x0b\x0b')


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
