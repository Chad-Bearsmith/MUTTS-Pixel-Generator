#!/usr/bin/env python3
"""Explicit native-helper + JS harness: smoke or full. Never changes game files."""
from pathlib import Path
import argparse,subprocess,sys,shutil,time
R=Path(__file__).resolve().parents[1]
P=argparse.ArgumentParser();P.add_argument('--smoke',action='store_true');P.add_argument('--full',action='store_true');opts=P.parse_args()
if opts.smoke==opts.full:P.error('Choose exactly one of --smoke or --full')
if not shutil.which('node'):
 raise SystemExit('Node.js is required; install from https://nodejs.org/')
smoke=[
 ('tests/test_player.js',),
 ('tests/test_catalog_order.py',),
 ('tests/test_randomize.js',),
 ('tests/test_native_alien_body_tail_v90.js',),
 ('tests/test_native_alien_body_mask_v98.js',),
 ('tests/test_alien_pose_masks.py',),
 ('tests/test_native_armed_body_v99.js',),
 ('tests/test_native_pose_tails_v109.js',),
 ('tests/test_native_keyed_underlay_v106.js',),
 ('tests/test_native_pose_gear_v112.js',),
 ('tests/test_armor_pose_sites_v113.py',),
 ('tests/test_native_slash_v114.js',),
 ('tests/test_native_body_pixels_v136.js',),
 ('tests/test_native_slash_v135.js',sys.executable),
 ('tests/test_native_pistol_roll_v115.js',),
 ('tests/test_native_climb_weapons_v116.js',),
 ('tests/test_native_stels_block_v117.js',),
 ('tests/test_native_space_back_v118.js',),
 ('tests/test_native_death_firearms_v119.js',),
 ('tests/test_native_firing_v120.py',),
 ('tests/test_native_revolver_fire_v121.js',),
 ('tests/test_stels_block_modes_v122.py',),
 ('tests/test_native_shot_block_v123.js',),
 ('tests/test_native_unarmed_poses_v124.js',),
 ('tests/test_native_alien_shot_glove_v125.js',),
 ('tests/test_native_elf_block_arm_v127.js',),
 ('tests/test_native_arm_details_v128.js',),
 ('tests/test_native_jump_wrist_v129.js',),
 ('tests/test_native_block_mask_v130.js',),
 ('tests/test_hidden_body_v131.py',),
 ('tests/test_native_pipeline_order.js',),
 ('tests/test_native_cape_back.js',),
 ('tests/test_native_hand_fallback.js',),
 ('tests/test_native_pose_hands_v111.js',),
 ('tests/test_native_small_backpack.js',),
 ('prototype/test_native_v89_uploads.js',),
 ('prototype/test_native_v89_items.js',),
]
full=smoke+[
 ('prototype/test_native_v87_inherited.js',),
 ('prototype/test_native_v87_swatches.js',),
 ('prototype/test_native_v89_layers.js',),
 ('prototype/test_native_v89_swatches.js',),
 ('prototype/test_native_v89_inherited_from_85.js',),
 ('prototype/test_native_v89_inherited_from_86.js',),
 ('prototype/test_native_v89_inherited_from_87.js',),
 ('tests/test_v88_layer_snapshot.js',),
 ('tests/test_v88_arm_source_evidence.js',),
]
for i,entry in enumerate(full if opts.full else smoke,1):
 cmd=[sys.executable if entry[0].endswith('.py') else 'node',*entry]
 print(f'\nRUN {i}: {" ".join(cmd)}',flush=True)
 t=time.monotonic()
 p=subprocess.run(cmd,cwd=R)
 if p.returncode:
  raise SystemExit(f'FAIL {entry[0]} exit {p.returncode}')
 print('PASS',entry[0],f'{time.monotonic()-t:.2f}s',flush=True)
print('\nPASS all requested', 'full' if opts.full else 'smoke','tests (not a live Unity test)')
