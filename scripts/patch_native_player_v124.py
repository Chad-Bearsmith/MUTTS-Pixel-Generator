"""Use the same outfit's unarmed composition in Shot and Block."""
import argparse
from pathlib import Path
from zlib import crc32

import patch_native_player_v123 as previous

ROOT = previous.ROOT
HELPER = ROOT / 'prototype/native_unarmed_poses_v124.wasm'
BASE_SHA256 = '37801cfa4e17a96bb562ff15b2966d55a19e71d42c64e9c9b567de586d8e336e'
k, w = previous.k, previous.w
MERGE, RESOLVE = 22151, 5946  # TextureHelper.MergeLayers, SpriteResolver.ResolveSpriteToSpriteRenderer
SCRATCH_BYTES = 6 * 64 * 64 * 4 + 16
replace = k.v98.replace_once
get = k.local


def call(index):
    return k.op(0x10, index)


def set_local(index):
    return k.op(0x21, index)


def global_get(slot):
    return k.op(0x23, slot)


def global_set(slot):
    return k.op(0x24, slot)


def patch_builder(body, helper, merge, hidden_body, restore_gun):
    key, scratch, capturing = 26, 27, 28
    assert body.startswith(bytes.fromhex('03 08 7f 02 7d 0d 7f'))
    body = body[:5] + b'\x10' + body[6:]
    # v123's fill is superseded in all six cells. Preserve the adjacent Fire repair.
    old_fill = k.key(k.FIREARM) + get(25) + get(13) + call(71954) + b'\x1a'
    body = replace(body, old_fill, b'')
    # Only the internal pass reads Empty instead of the selected item.
    # Keep the managed builder and the UI selection intact in both passes.
    original_key = k.key(k.FIREARM)
    assert body.count(original_key) == 21
    body = body.replace(original_key, get(key))
    # These calls are already inside the armed-only branch.
    args = get(25) + get(13)
    body = body.replace(get(key) + args, original_key + args)
    empty = k.op(0x41, 3109004) + bytes.fromhex('28 02 00')
    init = bytes.fromhex('41 dc e7 ee 01 41 01 3a 00 00 0b')
    # External callers pass a Boolean forceMerge. The private -1 call returns
    # before texture upload. Its third argument is the parent's stack buffer.
    start = (get(1) + bytes.fromhex('41 7f 46 04 40') +
             k.ONE + set_local(capturing) + get(2) + set_local(scratch) +
             empty + set_local(key) + k.NULL + set_local(1) + b'\x05' +
             original_key + k.op(0x22, key) + b'\x04\x40' +
             get(key) + bytes.fromhex('28 02 08 04 40') +
             bytes.fromhex('23 00') + k.op(0x41, SCRATCH_BYTES) +
             b'\x6b' + k.op(0x22, scratch) + bytes.fromhex('24 00') +
             get(0) + bytes.fromhex('41 7f') + get(scratch) + call(k.BUILDER) +
             b'\x0b' * 3)
    # Reset the diagnostics for the outer pass after the inner has finished.
    reset = k.NULL + k.ONE + bytes.fromhex('23 19') + call(71934) + b'\x1a'
    body = replace(body, reset, b'')
    body = replace(body, init, init + start + reset)
    finish = (get(capturing) + b'\x04\x40' +
              get(14) + get(scratch) + k.NULL + call(helper) + b'\x1a' +
              get(3) + bytes.fromhex('41 90 02 6a 24 00 0f 0b'))
    # A rebuild can change equipment while the current resolver key stays the
    # same. Honor the last resolved body pose at both native enable call sites.
    disable = get(1) + k.NULL + k.NULL + call(4517)
    forget = (global_get(restore_gun) + get(1) + b'\x46\x04\x40' +
              k.NULL + global_set(restore_gun) + b'\x0b')
    body = replace(body, disable, forget + disable)
    enable = get(1) + k.ONE + k.NULL + call(4517)
    body_renderer = get(0) + bytes.fromhex('28 02 0c 28 02 0c')
    visibility = (body_renderer + global_get(hidden_body) + b'\x46\x04\x7f' +
                  get(1) + global_set(restore_gun) + k.NULL + b'\x05' + k.ONE + b'\x0b')
    body = replace(body, enable, get(1) + visibility + k.NULL + call(4517))
    return replace(body, get(3) + call(MERGE) + bytes.fromhex('36 02 4c'),
                   finish + get(scratch) + call(merge) + bytes.fromhex('36 02 4c'))


def merge_with_poses(body, helper):
    # Keep the original MergeLayers entry point and ABI for unrelated callers.
    # The private copy uses its otherwise unused MethodInfo input for scratch.
    assert body.startswith(bytes.fromhex('01 03 7f'))
    body = bytes.fromhex('01 04 7f') + get(2) + set_local(6) + body[3:]
    upload = get(0) + get(4) + k.NULL + call(7518)
    return replace(body, upload, get(6) + b'\x04\x40' + get(4) + get(6) +
                   k.ONE + call(helper) + bytes.fromhex('1a 0b') + upload)


def patch_resolver(body, editor_slot, hidden_body, restore_gun, restore_muzzle):
    assert body.startswith(bytes.fromhex('01 01 7f'))
    body = bytes.fromhex('01 04 7f') + body[3:]
    # Capture m_SpriteKeyInt before local 0 is reused for the resolved renderer.
    fetch = get(0) + get(0) + call(9202)
    body = replace(body, fetch, get(0) + bytes.fromhex('28 02 20') + set_local(3) + fetch)
    # Only the editor character's Body controls its paired firearm renderer.
    pose_tests = []
    for action, count in [('Shot', 4), ('Block', 2)]:
        for frame in range(count):
            sprite_key = crc32(f'{action}_{frame}'.encode()) & 0x3fffffff
            # i32.const uses signed LEB even for these positive sprite keys.
            encoded = w.uleb(sprite_key)
            if encoded[-1] & 0x40:
                encoded = encoded[:-1] + bytes((encoded[-1] | 0x80, 0))
            pose_tests.append(get(3) + b'\x41' + encoded + b'\x46')
    hidden = pose_tests[0] + b''.join(test + b'\x72' for test in pose_tests[1:])
    bail_if_null = k.op(0x22, 4) + bytes.fromhex('45 0d 00')
    # Restore only the renderer this pose suppressed. Unity may already
    # have disabled it because the equipped firearm is hidden or empty.
    # The muzzle is a separate transform. Its child effects may still be
    # playing when the body enters Block, even though the gun is already hidden.
    muzzle = (get(4) + bytes.fromhex('28 02 14') + k.op(0x22, 5) + b'\x04\x40' +
              get(5) + k.NULL + call(770) + set_local(5) + b'\x0b')
    hide_muzzle = (get(5) + b'\x04\x40' + get(5) + k.NULL + call(22542) + b'\x04\x40' +
                   get(5) + global_set(restore_muzzle) + get(5) + k.NULL + k.NULL +
                   call(2401) + b'\x0b\x0b')
    show_muzzle = (get(5) + b'\x04\x40' + get(5) + global_get(restore_muzzle) +
                   b'\x46\x04\x40' + k.NULL + global_set(restore_muzzle) +
                   get(5) + k.ONE + k.NULL + call(2401) + b'\x0b\x0b')
    sync = (b'\x02\x40' + k.op(0x23, editor_slot) + bail_if_null +
            get(4) + bytes.fromhex('28 02 14') + bail_if_null +
            get(4) + bytes.fromhex('28 02 0c') + bail_if_null +
            get(4) + bytes.fromhex('28 02 0c') + get(0) + bytes.fromhex('47 0d 00') +
            get(4) + bytes.fromhex('28 02 18') + bail_if_null + muzzle +
            get(4) + bytes.fromhex('28 02 0c') + bail_if_null +
            hidden + b'\x04\x40' + hide_muzzle + get(0) + global_set(hidden_body) +
            get(4) + k.NULL + call(14098) + b'\x04\x40' +
            get(4) + global_set(restore_gun) + get(4) + k.NULL + k.NULL + call(4517) +
            b'\x0b\x05' + show_muzzle + k.NULL + global_set(hidden_body) +
            get(4) + global_get(restore_gun) + b'\x46\x04\x40' +
            k.NULL + global_set(restore_gun) + get(4) + k.ONE + k.NULL + call(4517) +
            b'\x0b\x0b\x0b')
    assign = get(0) + get(2) + k.NULL + call(2873)
    return replace(body, assign, assign + sync)


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    parts = dict(w.sections(baseline))
    bodies = w.code_bodies(parts[10])
    n, pos = w.ul(parts[3], 0)
    assert n == len(bodies)
    helper = n + w.DEF_FUNCS
    module = dict(w.sections(HELPER.read_bytes()))
    assert module[1] == bytes.fromhex('01 60 03 7f 7f 7f 01 7f')
    assert module[3] == b'\x01\x00' and not set(module).intersection((8, 9, 11, 12))
    bodies.extend([w.body_from_helper(HELPER), merge_with_poses(bodies[MERGE-w.DEF_FUNCS], helper)])
    label = b'\x0cmutts_editor\x03'
    assert parts[7].count(label) == 1
    slot, _ = w.ul(parts[7], parts[7].index(label) + len(label))
    globals_count, offset = w.ul(parts[6], 0)
    # Each slot holds a renderer identity or zero. Keep these private to WASM.
    private_state = (globals_count, globals_count + 1)
    parts[6] = w.uleb(globals_count + 3) + parts[6][offset:] + bytes.fromhex('7f 01 41 00 0b') * 3
    bodies[k.BUILDER-w.DEF_FUNCS] = patch_builder(bodies[k.BUILDER-w.DEF_FUNCS], helper, helper + 1, *private_state)
    bodies[RESOLVE-w.DEF_FUNCS] = patch_resolver(bodies[RESOLVE-w.DEF_FUNCS], slot, *private_state, globals_count + 2)
    parts[3] = w.uleb(n + 2) + parts[3][pos:] + b'\x01\x01'
    parts[10] = k.tail.code(bodies)
    return k.tail.module(parts.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
