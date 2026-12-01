"""Fill empty merged Shot and Block firearm poses with the playback sprite."""
import argparse
from pathlib import Path

import patch_native_player_v122 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_shot_block_v123.wasm'
BASE_SHA256 = 'dda568bcec36d76a6eebf707fbfcfc5130f468aff8325dac5bf2960637da0ad2'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # The v121 helper already runs only when Unity keeps the firearm in the
    # merged sheet. Share its private clone before hand and shield processing.
    args = k.key(k.FIREARM) + k.local(25) + k.local(13)
    revolver = args + k.op(16, 71953) + b'\x1a'
    return k.v98.replace_once(body, revolver + b'\x0b',
                              revolver + args + k.op(16, helper) + b'\x1a\x0b')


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
