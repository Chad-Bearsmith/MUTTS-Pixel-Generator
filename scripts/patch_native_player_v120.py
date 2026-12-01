"""Gate the editor character's Fire and PowerFire on its effective firearm selection."""
import argparse
from pathlib import Path

import patch_native_player_v119 as previous

ROOT = previous.ROOT
BASE_SHA256 = 'bef48e9fac9d0fdceaee0cf19c0d544f246045edbfd396541b3eb306e999b452'
FIRE = 12825  # CharacterControls.Fire(bool power)
k, w = previous.k, previous.w


def patch_fire(body, exports):
    # Local 2 is an existing scratch register, overwritten before its first
    # original read. A different character keeps its own original controls.
    editor = b'\x0cmutts_editor\x03'
    assert exports.count(editor) == 1
    slot, _ = w.ul(exports, exports.index(editor) + len(editor))
    # Each br_if 0 exits the outer block and continues the original action.
    # In the nested non-null-key branch, br_if 1 does the same for a
    # nonempty string. A null or zero-length key falls through to return.
    scratch = k.local(2)
    save_or_bypass = bytes.fromhex('22 02 45 0d 00')
    builder_field = bytes.fromhex('28 02 14')     # CharacterEditor.CharacterBuilder
    character_field = bytes.fromhex('28 02 0c')   # builder.Character / controls._character
    key_field = b'\x28\x02' + w.uleb(k.FIREARM)
    guard = b''.join([
        bytes.fromhex('02 40'),
        k.op(0x23, slot), save_or_bypass,
        scratch, builder_field, save_or_bypass,
        scratch, character_field, k.local(0), character_field, bytes.fromhex('47 0d 00'),
        scratch, key_field, bytes.fromhex('22 02 04 40'),
        scratch, bytes.fromhex('28 02 08 0d 01 0b 0f 0b'),
    ])
    locals_header = bytes.fromhex('01 01 7f')
    assert body.startswith(locals_header + bytes.fromhex('41 b3 e7 ee 01'))
    return locals_header + guard + body[len(locals_header):]


def build(baseline=None):
    baseline = previous.build() if baseline is None else baseline
    assert k.tail.sha256(baseline) == BASE_SHA256
    sections = dict(w.sections(baseline))
    bodies = w.code_bodies(sections[10])
    index = FIRE - w.DEF_FUNCS
    bodies[index] = patch_fire(bodies[index], sections[7])
    sections[10] = k.tail.code(bodies)
    return k.tail.module(sections.items())


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'game/Build/WebGL.wasm')
    parser.parse_args().output.write_bytes(build())
