"""Extend successful Cape, Armor and Helmet corrections to verified animation poses."""
import argparse
from pathlib import Path

import patch_native_player_v111 as previous

ROOT = previous.ROOT
BASE_SHA256 = '2c4dd48f9d64fa123d0ec6e5f924105f466f5bb6a2f58f280d87128d88389aed'
HELPER = ROOT / 'prototype/native_pose_gear_v112.wasm'
k = previous.k
w = previous.w


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    count, start = w.ul(sections[3], 0)
    assert count == len(bodies)
    helper = dict(w.sections(HELPER.read_bytes()))
    keyed = dict(w.sections(k.HELPER.read_bytes()))
    assert helper[1] == keyed[1]
    assert helper[3] == b'\x01\x00' and not set(helper).intersection((8, 9, 11, 12))
    # Reuse the keyed helper's five-i32 signature.
    at = start
    for i in range(71941 - w.DEF_FUNCS + 1):
        type_id, at = w.ul(sections[3], at)
    builder = k.BUILDER - w.DEF_FUNCS
    body = bodies[builder]
    for field, copy, companion in (
        (k.CAPE, k.CAPE_COPY, k.NULL),
        (k.ARMOR, k.ARMOR_COPY, k.local(k.SHADOW_COPY)),
        (k.HELMET, k.HELMET_BODY_COPY, k.key(k.BODY)),
    ):
        apply = k.key(field) + k.local(copy) + companion + k.local(14) + k.local(13) + k.op(16, 71941)
        # The first argument is the validated recipe returned by v106.
        # Use v111's tracked firearm array for actual per-pose coverage.
        extension = k.local(copy) + companion + k.local(14) + k.local(previous.OWNED) + k.op(16, count + w.DEF_FUNCS)
        body = k.v98.replace_once(body, apply + b'\x1a', apply + extension + b'\x1a')
    bodies[builder] = body
    bodies.append(w.body_from_helper(HELPER))
    sections[3] = w.uleb(count + 1) + sections[3][start:] + w.uleb(type_id)
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
