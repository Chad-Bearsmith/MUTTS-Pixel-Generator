"""Realign the Elf's arm in the second Block pose before composing equipment."""
import argparse
from pathlib import Path

import patch_native_player_v126 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_elf_block_arm_v127.wasm'
BASE_SHA256 = '073563dffdd6a858a97d044185be6bd47a8d91e94da0ef482140c7e967948a3e'
k, w = previous.k, previous.w


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    compiled = dict(w.sections(HELPER.read_bytes()))
    assert compiled[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert compiled[3] == b'\x01\x00' and not set(compiled).intersection((8, 9, 11, 12))
    bodies = w.code_bodies(parts[10])
    count, offset = w.ul(parts[3], 0)
    assert count == len(bodies)
    builder = k.BUILDER - w.DEF_FUNCS
    body = bodies[builder]
    assert body.startswith(bytes.fromhex('03 08 7f 02 7d 11 7f'))
    body = body[:5] + b'\x12' + body[6:]
    # Keep the original arm returned by GetPixels and the distinct clone the
    # builder passes to its source104 append. v124 uses this same unarmed path.
    lookup = bytes.fromhex('20 09 28 02 00 41 00 20 03 10 f9 0f')
    clone = bytes.fromhex('41 b4 bd bc 01 28 02 00 10 e4 47 21 02')
    observe = bytes.fromhex('20 02 41 cc 01')
    helper = k.op(0x10, count + w.DEF_FUNCS)
    fix = k.key(k.BODY) + k.local(30) + k.local(2) + helper + b'\x1a'
    bodies[builder] = k.v98.replace_once(body, lookup + clone + observe,
        lookup + k.op(0x22, 30) + clone + fix + observe)
    bodies.append(w.body_from_helper(HELPER))
    parts[3] = w.uleb(count + 1) + parts[3][offset:] + b'\x01'
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
