"""Whiten reviewed melee effects on a private copy of the selected Weapon."""
import argparse
from pathlib import Path

import patch_native_player_v111 as hands
import patch_native_player_v113 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_slash_v114.wasm'
BASE_SHA256 = '871cea9f32064b0a2cf7e9f291e3ce3e1e19177c57f6687305357fefe8ed9477'
k, w = previous.k, previous.w


def patch_builder(body, helper):
    # Unity local 2 holds the GetPixels result just before its ordered layer append.
    declarations = bytes.fromhex('03 08 7f 02 7d 0c 7f')
    assert body.startswith(declarations)
    body = body[:5] + b'\x0d' + body[6:]
    lookup = k.key(48) + k.NULL + k.local(3) + k.op(16, 2041) + k.op(33, 2)
    check = k.key(48) + k.local(2) + k.NULL + k.op(16, helper)
    clone = k.local(2) + hands.CLONE + k.op(0x22, 25)
    paint = k.key(48) + k.local(25) + k.ONE + k.op(16, helper)
    begin_if = b'\x04\x40'
    return k.v98.replace_once(body, lookup, lookup + check + begin_if +
                              clone + k.local(2) + b'\x47' + begin_if +
                              paint + begin_if + k.local(25) + k.op(33, 2) + b'\x0b' * 3)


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
