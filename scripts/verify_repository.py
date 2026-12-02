#!/usr/bin/env python3
"""Verify pinned Unity assets and the reproducible native development build."""
from pathlib import Path
import hashlib,json,sys
sys.dont_write_bytecode=True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import patch_native_alien_tail_v90 as tail
import patch_native_player_v91 as player
import patch_native_player_v93 as backpack
import patch_native_player_v95 as randomize
import patch_native_player_v96 as native_button
import patch_native_player_v97 as hand_fallback
import patch_native_player_v98 as body_mask
import patch_native_player_v99 as armed_body
import patch_native_player_v100 as hide_presets
import patch_native_player_v101 as reset_editor
import patch_native_player_v103 as remove_presets
import patch_native_player_v105 as export_button
import patch_native_player_v106 as keyed_underlay
import patch_native_player_v107 as compact_catalog
import patch_native_player_v109 as pose_tails
import patch_native_player_v110 as alien_poses
import patch_native_player_v111 as pose_hands
import patch_native_player_v112 as pose_gear
import patch_native_player_v113 as armor_poses
import patch_native_player_v114 as melee_slash
import patch_native_player_v115 as pistol_roll
import patch_native_player_v116 as climb_weapons
import patch_native_player_v117 as stels_block
import patch_native_player_v118 as space_back
import patch_native_player_v119 as death_firearms
import patch_native_player_v120 as firing
import patch_native_player_v121 as revolver_fire
import patch_native_player_v122 as block_modes
import patch_native_player_v123 as shot_block
import patch_native_player_v124 as unarmed
import patch_native_player_v125 as alien_glove
import patch_native_player_v126 as armor_glove
import patch_native_player_v127 as elf_arm
import patch_native_player_v128 as arm_details
import patch_native_player_v129 as jump_wrist
import patch_native_player_v130 as block_mask
import patch_native_player_v131 as hidden_body
import patch_native_player_v132 as playback
import patch_native_player_v136 as catalog_v4
import patch_native_player_v135 as arcs
import patch_native_player_v134 as travel
import patch_native_player_v133 as shortcuts
R=Path(__file__).resolve().parents[1]
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
EXPECTED={
  'baselines/previous-v87.wasm':'0c47dc29fec0446fa5e8',
  'baselines/previous-v88.wasm':'12e3640b5f08041ed6fc',
  'game/Build/WebGL.wasm':'7cbac63a79de5c75',
  'game/Build/WebGL.data':'4f5ca8b0a0fa4fc894ae',
}
for name,prefix in EXPECTED.items():
 p=R/name
 assert p.is_file(),f'Missing {name}'
 actual=H(p)
 assert actual.startswith(prefix),f'Imported baseline mismatch {name}: {actual}'
 print('PASS pinned',name,actual[:20])
for name in ['AGENTS.md','docs/MUTTS_PIXEL_GENERATOR_PROJECT_RELEASE_RULES.md','docs/CODEX_HANDOFF.md','docs/GITHUB_SETUP.md','prototype/native_underlay_v89.c','prototype/native_underlay_v89.wasm','tests/v89-uploaded-layer-fixtures.json','references/Fix/Armor;Dracula.png','game/index.html','game/Changelog.txt']:
 assert (R/name).is_file(),f'Missing {name}'
old=json.loads((R/'game/MUTTS-v89-Build-Manifest.json').read_text())
assert old['sourceV88WasmSHA256']==H(R/'baselines/previous-v88.wasm')
baseline=tail.v89_baseline()
assert old['newNativeWasmSHA256']==tail.sha256(baseline)
baseline=player.v90.build()
v92_native=player.build()
assert tail.sha256(baseline)==player.PINNED_PLAYER_V90
baseline_sections=dict(tail.v89.sections(baseline))
v92_sections=dict(tail.v89.sections(v92_native))
assert baseline_sections.keys()==v92_sections.keys()
assert all(baseline_sections[sid]==v92_sections[sid] for sid in baseline_sections if sid not in (3,10))
old_bodies=tail.v89.code_bodies(baseline_sections[10])
new_bodies=tail.v89.code_bodies(v92_sections[10])
assert len(new_bodies)==len(old_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(old_bodies,new_bodies)) if a!=b]==[5031,71935]
assert new_bodies[71935-tail.v89.DEF_FUNCS]==tail.v89.body_from_helper(player.UNDERLAY_HELPER)
assert new_bodies[-1]==player.optional_overlay_lookup(old_bodies[player.LOOKUP-tail.v89.DEF_FUNCS])
print('PASS pinned v90 player, v91 underlay, and native function diff')
v94_native=backpack.build()
v94_sections=dict(tail.v89.sections(v94_native))
assert v94_sections.keys()==v92_sections.keys()
assert all(v94_sections[sid]==v92_sections[sid] for sid in v92_sections if sid!=10)
v94_bodies=tail.v89.code_bodies(v94_sections[10])
assert len(v94_bodies)==len(new_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(new_bodies,v94_bodies)) if a!=b]==[71935]
print('PASS v93 changes only the native underlay function')
v95_native=randomize.build()
v95_sections=dict(tail.v89.sections(v95_native))
assert v95_sections.keys()==v94_sections.keys()
assert all(v95_sections[sid]==v94_sections[sid] for sid in v94_sections if sid not in (3,6,7,10))
v95_bodies=tail.v89.code_bodies(v95_sections[10])
assert len(v95_bodies)==len(v94_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v94_bodies,v95_bodies)) if a!=b]==[5032,50008]
print('PASS v95 adds one palette accessor and changes only CharacterEditor.Start and CharacterEditor.Rebuild')
v96_native=native_button.build()
v96_sections=dict(tail.v89.sections(v96_native))
assert v96_sections.keys()==v95_sections.keys()
assert all(v96_sections[sid]==v95_sections[sid] for sid in v95_sections if sid not in (6,7,10))
v96_bodies=tail.v89.code_bodies(v96_sections[10])
assert len(v96_bodies)==len(v95_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v95_bodies,v96_bodies)) if a!=b]==[17081]
print('PASS v96 only modifies the native Button.Press body and adds UI exports and globals')
v97_native=hand_fallback.build()
v97_sections=dict(tail.v89.sections(v97_native))
assert v97_sections.keys()==v96_sections.keys()
assert all(v97_sections[sid]==v96_sections[sid] for sid in v96_sections if sid not in (3,10))
v97_bodies=tail.v89.code_bodies(v97_sections[10])
assert len(v97_bodies)==len(v96_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v96_bodies,v97_bodies)) if a!=b]==[5031]
assert v97_bodies[-1]==tail.v89.body_from_helper(hand_fallback.HELPER)
print('PASS v97 adds one hand fallback at the existing native builder call site')
v98_native=body_mask.build()
v98_sections=dict(tail.v89.sections(v98_native))
assert v98_sections.keys()==v97_sections.keys()
assert all(v98_sections[sid]==v97_sections[sid] for sid in v97_sections if sid!=10)
v98_bodies=tail.v89.code_bodies(v98_sections[10])
assert len(v98_bodies)==len(v97_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v97_bodies,v98_bodies)) if a!=b]==[5031,71936]
assert v98_bodies[body_mask.TAIL-tail.v89.DEF_FUNCS]==tail.v89.body_from_helper(body_mask.HELPER)
print('PASS v98 changes only the body mask helper and its builder call sites')
v99_native=armed_body.build()
v99_sections=dict(tail.v89.sections(v99_native))
assert v99_sections.keys()==v98_sections.keys()
assert all(v99_sections[sid]==v98_sections[sid] for sid in v98_sections if sid not in (3,10))
v99_bodies=tail.v89.code_bodies(v99_sections[10])
assert len(v99_bodies)==len(v98_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v98_bodies,v99_bodies)) if a!=b]==[5031]
assert v99_bodies[-1]==tail.v89.body_from_helper(armed_body.HELPER)
print('PASS v99 adds one armed Body helper and its builder call site')
v100_native=hide_presets.build()
v100_sections=dict(tail.v89.sections(v100_native))
assert v100_sections.keys()==v99_sections.keys()
assert all(v100_sections[sid]==v99_sections[sid] for sid in v99_sections if sid!=7)
print('PASS v100 adds one Unity export and preserves every native function body')
v101_native=reset_editor.build()
v101_sections=dict(tail.v89.sections(v101_native))
assert v101_sections.keys()==v100_sections.keys()
assert all(v101_sections[sid]==v100_sections[sid] for sid in v100_sections if sid not in (6,7,10))
v101_bodies=tail.v89.code_bodies(v101_sections[10])
assert len(v101_bodies)==len(v99_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v99_bodies,v101_bodies)) if a!=b]==[reset_editor.BUTTON_PRESS]
print('PASS v101 changes only Unity Button.Press and adds Reset globals and exports')
v104_native=remove_presets.build()
v104_sections=dict(tail.v89.sections(v104_native))
assert v104_sections.keys()==v101_sections.keys()
assert all(v104_sections[sid]==v101_sections[sid] for sid in v101_sections if sid!=7)
print('PASS v103 adds preset cleanup exports and preserves every native function body')
v105_native=export_button.build()
v105_sections=dict(tail.v89.sections(v105_native))
assert v105_sections.keys()==v104_sections.keys()
assert all(v105_sections[sid]==v104_sections[sid] for sid in v104_sections if sid not in (6,7,10))
v104_bodies=tail.v89.code_bodies(v104_sections[10])
v105_bodies=tail.v89.code_bodies(v105_sections[10])
assert len(v105_bodies)==len(v104_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v104_bodies,v105_bodies)) if a!=b]==[export_button.BUTTON_PRESS]
print('PASS v105 changes only Unity Button.Press and adds Export globals and exports')
v106_native=keyed_underlay.build()
v106_sections=dict(tail.v89.sections(v106_native))
assert v106_sections.keys()==v105_sections.keys()
assert all(v106_sections[sid]==v105_sections[sid] for sid in v105_sections if sid not in (1,3,10))
v106_bodies=tail.v89.code_bodies(v106_sections[10])
assert len(v106_bodies)==len(v105_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v105_bodies,v106_bodies)) if a!=b]==[keyed_underlay.BUILDER,tail.v89.FUNC]
assert v106_bodies[-1]==tail.v89.body_from_helper(keyed_underlay.HELPER)
print('PASS v106 changes the builder and underlay only, plus one new keyed helper')
v107_native=compact_catalog.build()
v107_sections=dict(tail.v89.sections(v107_native))
assert v107_sections.keys()==v106_sections.keys()
assert all(v107_sections[sid]==v106_sections[sid] for sid in v106_sections if sid not in (6,7,10))
v107_bodies=tail.v89.code_bodies(v107_sections[10])
assert len(v107_bodies)==len(v106_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v106_bodies,v107_bodies)) if a!=b]==[compact_catalog.INT_EVENT_INVOKE]
print('PASS v107 changes only UnityEvent<int>.Invoke and adds catalog mapping globals')
v109_native=pose_tails.build(v107_native)
v109_sections=dict(tail.v89.sections(v109_native))
assert v109_sections.keys()==v107_sections.keys()
assert all(v109_sections[sid]==v107_sections[sid] for sid in v107_sections if sid not in (3,10))
v109_bodies=tail.v89.code_bodies(v109_sections[10])
assert len(v109_bodies)==len(v107_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v107_bodies,v109_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v109_bodies[-1]==tail.v89.body_from_helper(pose_tails.HELPER)
print('PASS v109 changes only CharacterBuilder.Rebuild and appends one pose-tail helper')
v110_native=alien_poses.build(v109_native)
v110_sections=dict(tail.v89.sections(v110_native))
assert v110_sections.keys()==v109_sections.keys()
assert all(v110_sections[sid]==v109_sections[sid] for sid in v109_sections if sid not in (3,10))
v110_bodies=tail.v89.code_bodies(v110_sections[10])
assert len(v110_bodies)==len(v109_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v109_bodies,v110_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v110_bodies[-1]==alien_poses.mask_function()
print('PASS v110 extends the validated Alien mask call and appends one native function')
v111_native=pose_hands.build(v110_native)
v111_sections=dict(tail.v89.sections(v111_native))
assert v111_sections.keys()==v110_sections.keys()
assert all(v111_sections[sid]==v110_sections[sid] for sid in v110_sections if sid not in (3,10))
v111_bodies=tail.v89.code_bodies(v111_sections[10])
assert len(v111_bodies)==len(v110_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v110_bodies,v111_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v111_bodies[-1]==tail.v89.body_from_helper(pose_hands.HELPER)
print('PASS v111 changes only CharacterBuilder.Rebuild and appends the hand helper')
v112_native=pose_gear.build(v111_native)
v112_sections=dict(tail.v89.sections(v112_native))
assert v112_sections.keys()==v111_sections.keys()
assert all(v112_sections[sid]==v111_sections[sid] for sid in v111_sections if sid not in (3,10))
v112_bodies=tail.v89.code_bodies(v112_sections[10])
assert len(v112_bodies)==len(v111_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v111_bodies,v112_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v112_bodies[-1]==tail.v89.body_from_helper(pose_gear.HELPER)
print('PASS v112 changes only CharacterBuilder.Rebuild and appends the equipment pose helper')
v113_native=armor_poses.build(v112_native)
v113_sections=dict(tail.v89.sections(v113_native))
assert v113_sections.keys()==v112_sections.keys()
assert all(v113_sections[sid]==v112_sections[sid] for sid in v112_sections if sid not in (3,10))
v113_bodies=tail.v89.code_bodies(v113_sections[10])
assert len(v113_bodies)==len(v112_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v112_bodies,v113_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v113_bodies[-1]==armor_poses.pose_function()
print('PASS v113 changes only CharacterBuilder.Rebuild and appends the Armor pose helper')
v114_native=melee_slash.build(v113_native)
v114_sections=dict(tail.v89.sections(v114_native))
assert v114_sections.keys()==v113_sections.keys()
assert all(v114_sections[sid]==v113_sections[sid] for sid in v113_sections if sid not in (3,10))
v114_bodies=tail.v89.code_bodies(v114_sections[10])
assert len(v114_bodies)==len(v113_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v113_bodies,v114_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v114_bodies[-1]==tail.v89.body_from_helper(melee_slash.HELPER)
print('PASS v114 changes only CharacterBuilder.Rebuild and appends the melee slash helper')
v115_native=pistol_roll.build(v114_native)
v115_sections=dict(tail.v89.sections(v115_native))
assert v115_sections.keys()==v114_sections.keys()
assert all(v115_sections[sid]==v114_sections[sid] for sid in v114_sections if sid not in (3,10))
v115_bodies=tail.v89.code_bodies(v115_sections[10])
assert len(v115_bodies)==len(v114_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v114_bodies,v115_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v115_bodies[-1]==tail.v89.body_from_helper(pistol_roll.HELPER)
print('PASS v115 changes only CharacterBuilder.Rebuild and appends the Pistol roll helper')
v116_native=climb_weapons.build(v115_native)
v116_sections=dict(tail.v89.sections(v116_native))
assert v116_sections.keys()==v115_sections.keys()
assert all(v116_sections[sid]==v115_sections[sid] for sid in v115_sections if sid not in (3,10))
v116_bodies=tail.v89.code_bodies(v116_sections[10])
assert len(v116_bodies)==len(v115_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v115_bodies,v116_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v116_bodies[-1]==tail.v89.body_from_helper(climb_weapons.HELPER)
print('PASS v116 changes only CharacterBuilder.Rebuild and appends the climbing weapon helper')
v117_native=stels_block.build(v116_native)
v117_sections=dict(tail.v89.sections(v117_native))
assert v117_sections.keys()==v116_sections.keys()
assert all(v117_sections[sid]==v116_sections[sid] for sid in v116_sections if sid not in (3,10))
v117_bodies=tail.v89.code_bodies(v117_sections[10])
assert len(v117_bodies)==len(v116_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v116_bodies,v117_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v117_bodies[-1]==tail.v89.body_from_helper(stels_block.HELPER)
print('PASS v117 changes only CharacterBuilder.Rebuild and appends the Stels Pistol Block helper')
v118_native=space_back.build(v117_native)
v118_sections=dict(tail.v89.sections(v118_native))
assert v118_sections.keys()==v117_sections.keys()
assert all(v118_sections[sid]==v117_sections[sid] for sid in v117_sections if sid not in (3,10))
v118_bodies=tail.v89.code_bodies(v118_sections[10])
assert len(v118_bodies)==len(v117_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v117_bodies,v118_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v118_bodies[-1]==tail.v89.body_from_helper(space_back.HELPER)
print('PASS v118 changes only CharacterBuilder.Rebuild and appends the Space Back death helper')
v119_native=death_firearms.build(v118_native)
v119_sections=dict(tail.v89.sections(v119_native))
assert v119_sections.keys()==v118_sections.keys()
assert all(v119_sections[sid]==v118_sections[sid] for sid in v118_sections if sid not in (3,10))
v119_bodies=tail.v89.code_bodies(v119_sections[10])
assert len(v119_bodies)==len(v118_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v118_bodies,v119_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v119_bodies[-1]==tail.v89.body_from_helper(death_firearms.HELPER)
print('PASS v119 changes only CharacterBuilder.Rebuild and appends the death firearm helper')
v120_native=firing.build(v119_native)
v120_sections=dict(tail.v89.sections(v120_native))
assert v120_sections.keys()==v119_sections.keys()
assert all(v120_sections[i]==v119_sections[i] for i in v119_sections if i!=10)
v120_bodies=tail.v89.code_bodies(v120_sections[10])
assert len(v120_bodies)==len(v119_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v119_bodies,v120_bodies)) if a!=b]==[firing.FIRE]
print('PASS v120 changes only CharacterControls.Fire')
v121_native=revolver_fire.build(v120_native)
v121_sections=dict(tail.v89.sections(v121_native))
assert v121_sections.keys()==v120_sections.keys()
assert all(v121_sections[sid]==v120_sections[sid] for sid in v120_sections if sid not in (3,10))
v121_bodies=tail.v89.code_bodies(v121_sections[10])
assert len(v121_bodies)==len(v120_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v120_bodies,v121_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v121_bodies[-1]==tail.v89.body_from_helper(revolver_fire.HELPER)
print('PASS v121 changes only CharacterBuilder.Rebuild and appends the Revolver Fire helper')
v122_native=block_modes.build(v121_native)
v122_sections=dict(tail.v89.sections(v122_native))
assert v122_sections.keys()==v121_sections.keys()
assert all(v122_sections[i]==v121_sections[i] for i in v121_sections if i!=10)
v122_bodies=tail.v89.code_bodies(v122_sections[10])
assert len(v122_bodies)==len(v121_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v121_bodies,v122_bodies)) if a!=b]==[keyed_underlay.BUILDER]
print('PASS v122 changes only CharacterBuilder.Rebuild')
v123_native=shot_block.build(v122_native)
v123_sections=dict(tail.v89.sections(v123_native))
assert v123_sections.keys()==v122_sections.keys()
assert all(v123_sections[sid]==v122_sections[sid] for sid in v122_sections if sid not in (3,10))
v123_bodies=tail.v89.code_bodies(v123_sections[10])
assert len(v123_bodies)==len(v122_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v122_bodies,v123_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v123_bodies[-1]==tail.v89.body_from_helper(shot_block.HELPER)
print('PASS v123 changes only CharacterBuilder.Rebuild and appends the Shot and Block helper')
v124_native=unarmed.build(v123_native)
v124_sections=dict(tail.v89.sections(v124_native))
assert v124_sections.keys()==v123_sections.keys()
assert all(v124_sections[sid]==v123_sections[sid] for sid in v123_sections if sid not in (3,6,10))
def global_entries(section):
 count,pos=tail.v89.ul(section,0)
 return count,section[pos:]
n,entries=global_entries(v123_sections[6])
assert global_entries(v124_sections[6])==(n+3,entries+bytes.fromhex('7f 01 41 00 0b')*3)
v124_bodies=tail.v89.code_bodies(v124_sections[10])
assert len(v124_bodies)==len(v123_bodies)+2
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v123_bodies,v124_bodies)) if a!=b]==[keyed_underlay.BUILDER,unarmed.RESOLVE]
assert v124_bodies[-2]==tail.v89.body_from_helper(unarmed.HELPER)
assert v124_bodies[-1]==unarmed.merge_with_poses(v123_bodies[unarmed.MERGE-tail.v89.DEF_FUNCS],len(v123_bodies)+tail.v89.DEF_FUNCS)
print('PASS v124 builder, body sprite resolver, private renderer and muzzle state and private unarmed tile merge')
v125_native=alien_glove.build(v124_native)
v125_sections=dict(tail.v89.sections(v125_native))
assert v125_sections.keys()==v124_sections.keys()
assert all(v125_sections[sid]==v124_sections[sid] for sid in v124_sections if sid not in (3,10))
v125_bodies=tail.v89.code_bodies(v125_sections[10])
assert len(v125_bodies)==len(v124_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v124_bodies,v125_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v125_bodies[-1]==tail.v89.body_from_helper(alien_glove.HELPER)
print('PASS v125 changes only CharacterBuilder.Rebuild and appends the Alien Shot glove helper')
v126_native=armor_glove.build(v125_native)
v126_sections=dict(tail.v89.sections(v126_native))
assert v126_sections.keys()==v125_sections.keys()
assert all(v126_sections[sid]==v125_sections[sid] for sid in v125_sections if sid!=10)
v126_bodies=tail.v89.code_bodies(v126_sections[10])
assert v126_bodies[:-1]==v125_bodies[:-1]
assert v126_bodies[-1]==tail.v89.body_from_helper(armor_glove.HELPER)
print('PASS v126 changes only the Shot 1 glove helper')
v127_native=elf_arm.build(v126_native)
v127_sections=dict(tail.v89.sections(v127_native))
assert v127_sections.keys()==v126_sections.keys()
assert all(v127_sections[sid]==v126_sections[sid] for sid in v126_sections if sid not in (3,10))
v127_bodies=tail.v89.code_bodies(v127_sections[10])
assert len(v127_bodies)==len(v126_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v126_bodies,v127_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v127_bodies[-1]==tail.v89.body_from_helper(elf_arm.HELPER)
print('PASS v127 changes the Elf arm append in CharacterBuilder.Rebuild and adds the Block helper')
v128_native=arm_details.build(v127_native)
v128_sections=dict(tail.v89.sections(v128_native))
assert v128_sections.keys()==v127_sections.keys()
assert all(v128_sections[sid]==v127_sections[sid] for sid in v127_sections if sid not in (3,10))
v128_bodies=tail.v89.code_bodies(v128_sections[10])
assert len(v128_bodies)==len(v127_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v127_bodies,v128_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v128_bodies[-1]==tail.v89.body_from_helper(arm_details.HELPER)
print('PASS v128 extends the private arm append in CharacterBuilder.Rebuild for five poses')
v129_native=jump_wrist.build(v128_native)
v129_sections=dict(tail.v89.sections(v129_native))
assert v129_sections.keys()==v128_sections.keys()
assert all(v129_sections[sid]==v128_sections[sid] for sid in v128_sections if sid not in (3,10))
v129_bodies=tail.v89.code_bodies(v129_sections[10])
assert len(v129_bodies)==len(v128_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v128_bodies,v129_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v129_bodies[-1]==tail.v89.body_from_helper(jump_wrist.HELPER)
print('PASS v129 extends the private arm append for the two reptilian jump wrists')
v130_native=block_mask.build(v129_native)
v130_sections=dict(tail.v89.sections(v130_native))
assert v130_sections.keys()==v129_sections.keys()
assert all(v130_sections[sid]==v129_sections[sid] for sid in v129_sections if sid not in (3,10))
v130_bodies=tail.v89.code_bodies(v130_sections[10])
assert len(v130_bodies)==len(v129_bodies)+1
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v129_bodies,v130_bodies)) if a!=b]==[keyed_underlay.BUILDER]
assert v130_bodies[-1]==tail.v89.body_from_helper(block_mask.HELPER)
print('PASS v130 changes only the face mask append and adds the Block helper')
v131_native=hidden_body.build(v130_native)
v131_sections=dict(tail.v89.sections(v131_native))
assert v131_sections.keys()==v130_sections.keys()
assert all(v131_sections[sid]==v130_sections[sid] for sid in v130_sections if sid!=10)
v131_bodies=tail.v89.code_bodies(v131_sections[10])
assert len(v131_bodies)==len(v130_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v130_bodies,v131_bodies)) if a!=b]==[keyed_underlay.BUILDER,71956]
print('PASS v131 changes only the optional arm copies and private empty layer merge')
v132_native=playback.build(v131_native)
v132_sections=dict(tail.v89.sections(v132_native))
assert v132_sections.keys()==v131_sections.keys()
assert all(v132_sections[sid]==v131_sections[sid] for sid in v131_sections if sid not in (6,7,10))
v132_bodies=tail.v89.code_bodies(v132_sections[10])
assert len(v132_bodies)==len(v131_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v131_bodies,v132_bodies)) if a!=b]==[playback.CONTROLS_START]
print('PASS v132 only changes CharacterControls.Start and exposes existing Unity methods')
v133_native=shortcuts.build(v132_native)
v133_sections=dict(tail.v89.sections(v133_native))
assert v133_sections.keys()==v132_sections.keys()
assert all(v133_sections[sid]==v132_sections[sid] for sid in v132_sections if sid not in (6,7,10))
v133_bodies=tail.v89.code_bodies(v133_sections[10])
assert len(v133_bodies)==len(v132_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v132_bodies,v133_bodies)) if a!=b]==sorted([shortcuts.UPDATE, shortcuts.MOVE, shortcuts.ATTACK, shortcuts.FIXED])
print('PASS v133 changes only the preview input and movement functions')
v134_native=travel.build(v133_native)
v134_sections=dict(tail.v89.sections(v134_native))
assert v134_sections.keys()==v133_sections.keys()
assert all(v134_sections[sid]==v133_sections[sid] for sid in v133_sections if sid not in (6,7,10))
v134_bodies=tail.v89.code_bodies(v134_sections[10])
assert len(v134_bodies)==len(v133_bodies)
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v133_bodies,v134_bodies)) if a!=b]==[travel.BUILDER,travel.BUTTON_PRESS,shortcuts.FIXED]
print('PASS v134 changes only the atlas capture, Button.Press and preview FixedUpdate')
active_native=(R/'game/Build/WebGL.wasm').read_bytes()
v135_native=arcs.build(v134_native)
active_sections=dict(tail.v89.sections(v135_native))
assert active_sections.keys()==(v134_sections.keys() | {12})
assert all(active_sections[sid]==v134_sections[sid] for sid in v134_sections if sid not in (3,10,11))
old_segments, old_data = tail.v89.ul(v134_sections[11], 0)
segments, data = tail.v89.ul(active_sections[11], 0)
assert segments==old_segments+1 and active_sections[12]==tail.v89.uleb(segments)
assert active_sections[11][data:].startswith(v134_sections[11][old_data:])
active_bodies=tail.v89.code_bodies(active_sections[10])
assert len(active_bodies)==len(v134_bodies)+2
assert [i+tail.v89.DEF_FUNCS for i,(a,b) in enumerate(zip(v134_bodies,active_bodies)) if a!=b]==[travel.BUILDER]
print('PASS v135 adds the Slash mask routines and changes only CharacterBuilder.Rebuild')
assert active_native == catalog_v4.build(v135_native)
v136_sections = dict(tail.v89.sections(active_native))
assert v136_sections.keys() == active_sections.keys()
assert all(v136_sections[i] == active_sections[i] for i in active_sections if i not in (3, 10, 11))
v136_bodies = tail.v89.code_bodies(v136_sections[10])
assert len(v136_bodies) == len(active_bodies) + 2
assert [i + tail.v89.DEF_FUNCS for i, (a, b) in enumerate(zip(active_bodies, v136_bodies)) if a != b] == [
    travel.BUILDER, body_mask.TAIL, len(active_bodies) - 1 + tail.v89.DEF_FUNCS]
v136_manifest=json.loads((R/'game/MUTTS-v136-Build-Manifest.json').read_text())
m=json.loads((R/'game/MUTTS-v137-Build-Manifest.json').read_text())
assert m['newNativeWasmSHA256'] == v136_manifest['newNativeWasmSHA256']
assert m['v4Inputs'] == v136_manifest['v4Inputs']
assert m['sourceV135PlayerWasmSHA256'] == tail.sha256(v135_native)
assert m['v4Inputs'] == {name:H(R/'prototype'/name) for name in (
    'catalog_v136.json','body_pixels_v136.json','slash_masks_v136.json',
    'native_drakosha_v136.wasm','native_joins_v136.wasm')}
print('PASS v136 touches only the builder, Body mask gate and Slash catalogue dispatcher')
v134=json.loads((R/'game/MUTTS-v134-Build-Manifest.json').read_text())
assert m['sourceV134PlayerWasmSHA256']==tail.sha256(v134_native)==v134['newNativeWasmSHA256']
assert m['slashCatalogueSHA256']==H(arcs.MASKS) and m['slashArcHelperSHA256']==H(arcs.HELPER)
v133=json.loads((R/'game/MUTTS-v133-Build-Manifest.json').read_text())
assert m['sourceV133PlayerWasmSHA256']==tail.sha256(v133_native)==v133['newNativeWasmSHA256']
v132=json.loads((R/'game/MUTTS-v132-Build-Manifest.json').read_text())
assert m['sourceV132PlayerWasmSHA256']==tail.sha256(v132_native)==v132['newNativeWasmSHA256']
v131=json.loads((R/'game/MUTTS-v131-Build-Manifest.json').read_text())
assert m['sourceV131PlayerWasmSHA256']==tail.sha256(v131_native)==v131['newNativeWasmSHA256']
v130=json.loads((R/'game/MUTTS-v130-Build-Manifest.json').read_text())
assert m['sourceV130PlayerWasmSHA256']==tail.sha256(v130_native)==v130['newNativeWasmSHA256']
v129=json.loads((R/'game/MUTTS-v129-Build-Manifest.json').read_text())
assert m['sourceV129PlayerWasmSHA256']==tail.sha256(v129_native)==v129['newNativeWasmSHA256']
assert m['blockMaskHelperWasmSHA256']==H(block_mask.HELPER)
v128=json.loads((R/'game/MUTTS-v128-Build-Manifest.json').read_text())
assert m['sourceV128PlayerWasmSHA256']==tail.sha256(v128_native)==v128['newNativeWasmSHA256']
assert m['jumpWristHelperWasmSHA256']==H(jump_wrist.HELPER)
v127=json.loads((R/'game/MUTTS-v127-Build-Manifest.json').read_text())
assert m['sourceV127PlayerWasmSHA256']==tail.sha256(v127_native)==v127['newNativeWasmSHA256']
assert m['armDetailsHelperWasmSHA256']==H(arm_details.HELPER)
v126=json.loads((R/'game/MUTTS-v126-Build-Manifest.json').read_text())
assert m['sourceV126PlayerWasmSHA256']==tail.sha256(v126_native)==v126['newNativeWasmSHA256']
assert m['elfBlockArmHelperWasmSHA256']==H(elf_arm.HELPER)
v125=json.loads((R/'game/MUTTS-v125-Build-Manifest.json').read_text())
assert m['sourceV125PlayerWasmSHA256']==tail.sha256(v125_native)==v125['newNativeWasmSHA256']
assert m['armorShotGloveHelperWasmSHA256']==H(armor_glove.HELPER)
v124=json.loads((R/'game/MUTTS-v124-Build-Manifest.json').read_text())
assert m['sourceV124PlayerWasmSHA256']==tail.sha256(v124_native)==v124['newNativeWasmSHA256']
assert m['alienShotGloveHelperWasmSHA256']==H(alien_glove.HELPER)
v123=json.loads((R/'game/MUTTS-v123-Build-Manifest.json').read_text())
assert m['sourceV123PlayerWasmSHA256']==tail.sha256(v123_native)==v123['newNativeWasmSHA256']
assert m['unarmedPosesHelperWasmSHA256']==H(unarmed.HELPER)
v122=json.loads((R/'game/MUTTS-v122-Build-Manifest.json').read_text())
assert m['sourceV122PlayerWasmSHA256']==tail.sha256(v122_native)==v122['newNativeWasmSHA256']
assert m['shotBlockHelperWasmSHA256']==H(shot_block.HELPER)
v121=json.loads((R/'game/MUTTS-v121-Build-Manifest.json').read_text())
assert m['sourceV121PlayerWasmSHA256']==tail.sha256(v121_native)==v121['newNativeWasmSHA256']
v120=json.loads((R/'game/MUTTS-v120-Build-Manifest.json').read_text())
assert m['sourceV120PlayerWasmSHA256']==tail.sha256(v120_native)==v120['newNativeWasmSHA256']
assert m['revolverFireHelperWasmSHA256']==H(revolver_fire.HELPER)
v119=json.loads((R/'game/MUTTS-v119-Build-Manifest.json').read_text())
assert m['sourceV119PlayerWasmSHA256']==tail.sha256(v119_native)==v119['newNativeWasmSHA256']
v118=json.loads((R/'game/MUTTS-v118-Build-Manifest.json').read_text())
assert m['sourceV118PlayerWasmSHA256']==tail.sha256(v118_native)==v118['newNativeWasmSHA256']
assert m['deathFirearmsHelperWasmSHA256']==H(death_firearms.HELPER)
v117=json.loads((R/'game/MUTTS-v117-Build-Manifest.json').read_text())
assert m['sourceV117PlayerWasmSHA256']==tail.sha256(v117_native)==v117['newNativeWasmSHA256']
assert m['spaceBackHelperWasmSHA256']==H(space_back.HELPER)
v116=json.loads((R/'game/MUTTS-v116-Build-Manifest.json').read_text())
assert m['sourceV116PlayerWasmSHA256']==tail.sha256(v116_native)==v116['newNativeWasmSHA256']
assert m['stelsBlockHelperWasmSHA256']==H(stels_block.HELPER)
v115=json.loads((R/'game/MUTTS-v115-Build-Manifest.json').read_text())
assert m['sourceV115PlayerWasmSHA256']==tail.sha256(v115_native)==v115['newNativeWasmSHA256']
assert m['climbWeaponsHelperWasmSHA256']==H(climb_weapons.HELPER)
v114=json.loads((R/'game/MUTTS-v114-Build-Manifest.json').read_text())
assert m['sourceV114PlayerWasmSHA256']==tail.sha256(v114_native)==v114['newNativeWasmSHA256']
assert m['pistolRollHelperWasmSHA256']==H(pistol_roll.HELPER)
v113=json.loads((R/'game/MUTTS-v113-Build-Manifest.json').read_text())
assert m['sourceV113PlayerWasmSHA256']==tail.sha256(v113_native)==v113['newNativeWasmSHA256']
assert m['slashHelperWasmSHA256']==H(melee_slash.HELPER)
v112=json.loads((R/'game/MUTTS-v112-Build-Manifest.json').read_text())
assert m['sourceV112PlayerWasmSHA256']==tail.sha256(v112_native)==v112['newNativeWasmSHA256']
assert m['armorPoseSitesSHA256']==H(armor_poses.SITES)
v111=json.loads((R/'game/MUTTS-v111-Build-Manifest.json').read_text())
assert m['sourceV111PlayerWasmSHA256']==tail.sha256(v111_native)==v111['newNativeWasmSHA256']
assert m['poseGearHelperWasmSHA256']==H(pose_gear.HELPER)
v110=json.loads((R/'game/MUTTS-v110-Build-Manifest.json').read_text())
assert m['sourceV110PlayerWasmSHA256']==tail.sha256(v110_native)==v110['newNativeWasmSHA256']
assert m['poseHandHelperWasmSHA256']==H(pose_hands.HELPER)
v109=json.loads((R/'game/MUTTS-v109-Build-Manifest.json').read_text())
assert m['sourceV109PlayerWasmSHA256']==tail.sha256(v109_native)==v109['newNativeWasmSHA256']
assert m['alienPoseMasksSHA256']==H(alien_poses.MASKS)
v108=json.loads((R/'game/MUTTS-v108-Build-Manifest.json').read_text())
v107=json.loads((R/'game/MUTTS-v107-Build-Manifest.json').read_text())
assert v108['unityAssets']==v107['unityAssets']
assert m['sourceV108PlayerWasmSHA256']==tail.sha256(v107_native)==v108['newNativeWasmSHA256']
assert m['poseTailHelperWasmSHA256']==H(pose_tails.HELPER)
v106=json.loads((R/'game/MUTTS-v106-Build-Manifest.json').read_text())
v105=json.loads((R/'game/MUTTS-v105-Build-Manifest.json').read_text())
v104=json.loads((R/'game/MUTTS-v104-Build-Manifest.json').read_text())
v103=json.loads((R/'game/MUTTS-v103-Build-Manifest.json').read_text())
v102=json.loads((R/'game/MUTTS-v102-Build-Manifest.json').read_text())
v101=json.loads((R/'game/MUTTS-v101-Build-Manifest.json').read_text())
v100=json.loads((R/'game/MUTTS-v100-Build-Manifest.json').read_text())
v99=json.loads((R/'game/MUTTS-v99-Build-Manifest.json').read_text())
v98=json.loads((R/'game/MUTTS-v98-Build-Manifest.json').read_text())
v97=json.loads((R/'game/MUTTS-v97-Build-Manifest.json').read_text())
v96=json.loads((R/'game/MUTTS-v96-Build-Manifest.json').read_text())
v95=json.loads((R/'game/MUTTS-v95-Build-Manifest.json').read_text())
v94=json.loads((R/'game/MUTTS-v94-Build-Manifest.json').read_text())
v93=json.loads((R/'game/MUTTS-v93-Build-Manifest.json').read_text())
v92=json.loads((R/'game/MUTTS-v92-Build-Manifest.json').read_text())
assert v94['unityAssets']==v93['unityAssets']
assert v102['unityAssets']==v101['unityAssets']
assert v104['unityAssets']==v103['unityAssets']
assert m['sourceV106PlayerWasmSHA256']==tail.sha256(v106_native)==v106['newNativeWasmSHA256']
assert m['sourceV105PlayerWasmSHA256']==tail.sha256(v105_native)==v105['newNativeWasmSHA256']
assert m['keyedUnderlayWasmSHA256']==H(keyed_underlay.HELPER)
assert m['selectedLegacyUnderlayWasmSHA256']==H(keyed_underlay.SELECTED_LEGACY)
assert m['sourceV104PlayerWasmSHA256']==tail.sha256(v104_native)==v104['newNativeWasmSHA256']
assert m['sourceV102PlayerWasmSHA256']==tail.sha256(v101_native)==v102['newNativeWasmSHA256']
assert m['sourceV100PlayerWasmSHA256']==tail.sha256(v100_native)==v100['newNativeWasmSHA256']
assert m['sourceV99PlayerWasmSHA256']==tail.sha256(v99_native)==v99['newNativeWasmSHA256']
assert m['sourceV98PlayerWasmSHA256']==tail.sha256(v98_native)==v98['newNativeWasmSHA256']
assert m['sourceV97PlayerWasmSHA256']==tail.sha256(v97_native)==v97['newNativeWasmSHA256']
assert m['sourceV96PlayerWasmSHA256']==tail.sha256(v96_native)==v96['newNativeWasmSHA256']
assert m['sourceV95PlayerWasmSHA256']==tail.sha256(v95_native)==v95['newNativeWasmSHA256']
assert m['sourceV94PlayerWasmSHA256']==tail.sha256(v94_native)==v94['newNativeWasmSHA256']
assert set(m['unityAssets']) == {'Build/WebGL-v137.data', 'Build/WebGL.wasm', 'Build/WebGL.loader.js', 'Build/WebGL.framework.js'}
for asset in ('Build/WebGL.loader.js', 'Build/WebGL.framework.js'):
 assert m['unityAssets'][asset] == v92['unityAssets'][asset]
assert H(R/'game/Build/WebGL.data') == v92['unityAssets']['Build/WebGL.data']
assert m['sourceV92PlayerWasmSHA256']==v92['newNativeWasmSHA256']==tail.sha256(v92_native)
assert m['underlayHelperWasmSHA256']==H(backpack.UNDERLAY_HELPER)
assert m['handFallbackWasmSHA256']==H(hand_fallback.HELPER)
assert m['bodyMaskWasmSHA256']==H(body_mask.HELPER)
assert m['armedBodyWasmSHA256']==H(armed_body.HELPER)
assert m['newNativeWasmSHA256']==H(R/'game/Build/WebGL.wasm')
assert set(m['activeScripts'])=={p.name for p in (R/'game').glob('*.js')}
assert set(m['activeCss'])=={p.relative_to(R/'game').as_posix() for p in (R/'game').rglob('*.css')}
for group in ('unityAssets','activeScripts','activeCss'):
 for n,h in m[group].items():
  assert H(R/'game'/n)==h,f'Manifest mismatch {n}'
assert H(R/'game/index.html')==m['entryHTMLSHA256']
title=f'MUTTS Pixel Generator [{m["version"]}]'
assert '<title>MUTTS Pixel Generator</title>' in (R/'game/index.html').read_text()
assert f'productName: "{title}"' in (R/'game/index.html').read_text()
assert (R/'game/Changelog.txt').read_text().startswith(title)
# Imported traces retain their original producer identity.
for f in (R/'diagnostics/v88').glob('PixelHero-v88-IdleAutoHandTrace*.json'):
 assert json.loads(f.read_text())['result']['build']=='Pixel Hero Maker [v.88]'
print('PASS v137 Web manifest, product titles, source references, and diagnostics')
print('NOTE: no browser gameplay testing performed by this script')
