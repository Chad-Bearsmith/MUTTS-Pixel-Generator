# Animation correction evidence

## v.135 Slash arcs on swatched weapons and firearms

In v.134 the item swatch tinted the third Slash frame’s arc on 94 Weapons and 20 Firearms. The reviewed masks distinguish the swing from item highlights by comparison with the item’s other poses. The Scythe, for example, has 95 arc pixels and 10 white highlights on the blade. The builder applies each mask to the swatched item’s private copy before compositing. [Reviewed source tiles](../../prototype/slash_masks_v135.json)

- On the default Human, a local Unity session selected all 104 Weapons, all 23 Firearms, and the Empty control for each slot at swatches 4 and 19. Complete preview textures and animation PNGs matched v.134 at every pixel outside the reviewed masks. All 8,308 arc pixels across the affected items became opaque white at each swatch. The three previously corrected weapons and ten items without arcs matched the complete baseline.
- A further 28 selections combined Furry, Angel, Hellsing, Blue Shield, Cape and Small Backpack with Scythe, Executioner, SVD or 2-Shotgun. At the arc sites, each result matched the same layered outfit with the original white item swatch in v.134. The rest of each sheet matched the baseline with the selected swatch.
- Pressing S in Chromium produced the expected on-screen Slash 3 pixels for Scythe, Bolt, Lightstaff Red and SVD on layered outfits. The animation button downloads matched that frame. The cached Weapon or Firearm source array matched v.134 byte for byte for all four selections, including after export.

## v.133 keyboard and touch shortcuts

The original Controls object in the Unity preview panel supplies the desktop shortcut legend. On narrow screens and short touch displays the same shortcuts appear as larger buttons below the canvas. The original character controller consumes press, hold and release input from both devices. E plays the existing Heal effect. Holding Shift with a direction selects Run. Jump uses the original vertical physics while the renderer keeps the character's root over the shadow.

- **Unity playback.** Desktop Chromium exercised 19 keys or key combinations on the starting Human and on a Merman with Alien, Small Backpack, Blue Shield and Bolt. The armed character used all four Shot and both Block poses without a detached firearm during those draws. The three Die poses came from the character atlas. Both types of muzzle flash appeared when firing Bolt, and neither appeared for the unarmed Human.
- **Player controls.** Desktop key holds and Android-emulated touch holds animated the character at the preview anchor. Mouse and touch exports matched the default idle PNG throughout movement. Reset restored the starting outfit and Idle. With Export focused, Up and Down navigated between action buttons and Enter produced a PNG download.

## v.132 animated preview

The native Unity dropdown above the character selects 23 animations. Both original Animators run in the editor. Walk, Run and Climb play in place. Fire and Power Fire use the original firing action, including its check for a visible firearm. The character, detached gun and effects share one viewport transform. The PNG exporter continues to capture first-idle artwork on each outfit rebuild.

- **Rendered frames.** On the default Human, Idle 1 occupied the same 48 × 64 design pixels centered over the shadow as v.131. All 15 Walk, Climb, Shot, Block and Die character draws on a Merman with Alien, Small Backpack, Blue Shield and Bolt matched the corresponding native atlas pixels after blending. The four Shot and two Block tiles matched the same outfit with the firearm cleared. Bolt and Stels Pistol differed in Die 1 and matched in Die 2 and 3.
- **Equipment and effects.** Desktop Chromium played all 23 menu choices on the default Human and the layered Merman. Six actions were also sampled on Werewolf with Angel and Stels Pistol and on Furry with Bow and Cape. The four armed Walk frames each included a separate gun draw. Shot and Block had none. Armed Fire and Power Fire each displayed their three native muzzle sprites. Both unarmed firing choices produced no muzzle draw.
- **Editor and export.** Actual mouse and emulated Android touch selections played Walk, exported the same idle PNG, randomized the equipment, and reset the Human and its preview. Hiding Body, Eyes and Head yielded a transparent PNG. A separate two-tab desktop run switched away during loading. The canvas stayed hidden in the background and was revealed after returning to the editor.

## v.131 Body visibility and empty outfits

On v.130, clicking the Body eye on the starting Human left the previous sprite on screen. Unity tried to copy an absent arm texture, and the rebuild stopped. Skipping that copy exposed a second error when the last visible layer was hidden. The builder now copies an arm only when one is present and uploads a transparent texture when its layer list is empty.

- **Full sheets.** Twelve outfits were captured with Body visible, hidden and restored, using both separate and merged firearm rendering. All 48 visible and restored sheets were byte-identical to v.130. For ten hidden outfits, all 20 sheets matched v.130 with transparent Human body and arm artwork. The remaining four sheets matched a second v.130 reference that passed the absent source directly to the compositor with Body hidden. This kept the native hand-color selection active for Stels Pistol with Alien, Elf head, shield and backpack. The other outfit used Fire Lizard, Human head, Dude Maul and Super Mask.
- **Player controls and PNG export.** Using the Unity buttons on the starting Human produced a 320 × 320 PNG. Hiding Body left the head and eyes in a 200 × 200 PNG. Hiding Eyes and Head made the complete 1280 × 1280 export transparent. Reset reproduced the starting PNG pixel for pixel.
- **Unity playback.** All 36 Shot and Block character draws on six outfits matched the checked sheets, including a mask alone, the Stels Pistol outfit and a Fire Lizard with Body hidden and restored.

## v.130 face masks in Block 2

The Human head moves down one pixel between Block 1 and Block 2. Eight Mask layers repeated their first pose at the old height. This put the Bandit Mask over the eyes and left an exposed strip beneath the Black Mask. The affected items are Anime Mask, Bandit Mask, Black Mask, Dark Mask, Iron Mask, Plague Doctor Mask, Shadow and Super Mask. Glass, Dracula and Terminator already move with the face. [Compare Block 1 and both versions of Block 2 for all eight masks](v130-block-masks.png)

- **Source and equipment review.** The v.129 Unity sweep selected all 128 nonempty Hair, Mask, Ears, Helmet and Eyes entries individually, with the Head hidden on a Human. For the affected masks, the native texture chosen by the Mask row accounted for every changed visible pixel. Both original Block tiles had identical visible RGBA values. All ten ear items and all three control masks moved down one pixel in Block 2. Hair12 and Shadow also had an isolated source pixel in Climb 1, but neither changed the composed Human at that location in either climb pose.
- **Repair.** The builder checks the selected Mask key, its source silhouette and agreement between the two original poses. It shifts the mask’s own swatched artwork on a private copy before foreground layers are composed. The source textures and the adjacent Block 1 tile retain their original pixels.
- **Whole-sheet comparisons.** A private v.129 build loaded source textures with the eight Block 2 masks placed one pixel lower before composition. All 170 v.130 atlases from 85 selections matched that reference byte for byte. Exactly 100 sheets changed from v.129, exclusively in Block 2. The matrix included all 12 Mask choices, all 18 head types, all 25 Mask swatches across the eight repairs, hiding and restoring masks, and layered outfits with Alien, Hellsing, Small Backpack, Cape, Blue Shield and Revolver.
- **Unity playback.** Across one outfit for each Mask choice including Empty, all 24 Block and 48 Shot character draws matched their reference after alpha blending.

## v.129 jump hands on mixed-head Lizard and Fire Lizard outfits

The Lizard and Fire Lizard arm textures carry part of the snout contour in Jump 2 and Jump 3. With a Human head, the Fire Lizard could show a bright tooth-colored pixel on its raised hand. A glove could leave Body-colored pixels where the black glove edge belonged. The other 16 bodies all have the same outline and two-by-two shaded fist at this location. [Compare four mixed-head poses](v129-jump-wrists.png)

The builder now checks the effective Head selection before repairing the private arm layer. With either reptilian head equipped, it uses the original artwork. With another head or the Head hidden, it rebuilds the hand edge using the selected arm’s intact outline and shading from the same frame. Each pose has its own source and clone checks.

- **Whole sheets.** The 142 selections produced 284 atlases across ordinary and forced-merge rendering. The candidate matched independently edited source art for mixed-head outfits and matched v.128 for the controls. All 32 combinations of the two reptilian bodies and 16 other heads showed the expected hand in both poses. Against v.128, 152 sheets changed, exclusively inside the two hand regions. The 60 armed sheets matched v.128 throughout.
- **Visibility and color.** Twenty additional sheets covered hiding, restoring and switching the Head. Another 100 matched the independent reference across all 25 Body swatches on a Lizard with Dude Maul and a bare-handed Fire Lizard. Both wore the Human head.
- **Private Unity playback.** All 30 Jump draws from ten outfits matched their reference after alpha blending. The four attached Fire draws on the two Bolt outfits also matched. Cases included bare hands, Dude Maul, Expert Sheef, Alien, matching heads and mixed heads.
- **Demigod recoil.** The original atlas uses two front-hand positions in Fire 2 across the selectable bodies. To isolate the suspect pixels, a private v.128 build omitted the front portion of the ordinary arm layer in Jump 2, Jump 3 and Fire 2. All 384 armed sheets in the six-body comparison matched their intact v.128 controls across the entire sheet. In Demigod playback, detached Bolt and Revolver used the Ready body with a separate firearm. With the firearm attached, both Fire frames matched the composed sprite. These tests found no recoil defect attributable to those arm pixels.

## v.128 arm artwork in five poses

Two Dark Elf arm pixels covered the shading beneath the hand in Crouch, and two more did the same in Crawl 3. One Skeleton arm pixel covered the black outline in Crouch and one in Jab 1. The Vampire’s Jump 1 arm layer had a detached pixel 27 rows above the hand. Clearing these seven pixels on the private arm layer lets the outfit underneath supply the shading, outline or transparency. [Compare all five poses before and after](v128-arm-details.png)

- **Source review.** The scan covered 47 occupied arm tiles across the 18 selectable bodies and compared their coverage with seven glove layers. It also surfaced body-specific contours on Lizard and Fire Lizard in Jump and on Demigod in Fire. The artwork comparison alone did not establish an error in those poses.
- **Whole-sheet comparison.** A private v.127 player loaded source artwork with the seven pixels cleared before swatching and composition. All 206 v.128 atlases from 103 selections matched that reference byte for byte, including separate and merged firearm rendering. The selections covered ten armor choices including Empty, layered outfits with Bow, Blue Shield, Hellsing, Cape and Small Backpack, nine pairs of Body and Armor swatches, and Bolt, Revolver and Stels Pistol. Every change from v.127 was at one of the seven reviewed positions. All fourteen atlases from seven control bodies matched v.127 throughout.
- **Unity playback.** All five affected poses were played with empty equipment, with Alien armor, and with Alien plus the layered outfit. The fifteen affected draws and the other 47 sampled character draws matched the reference after alpha blending.

## v.127 Elf arm alignment in Block 2

In v.126 the Elf’s two hands sat one pixel up and left in the second Block frame. Four exposed arm pixels showed through Alien armor. The Elf and Human arm textures have identical visible pixels in all four Shot frames and Block 1. Moving the Elf’s 19 visible Block 2 arm pixels one pixel right and down reproduces the Human’s authored pose exactly, including its outline and shading. The Elf head and torso already use the Human frame positions. [Compare both Block poses on four Elf outfits](v127-elf-block.png)

- **Scope of the review.** For the seven gloves corrected in v.125 and v.126, the scan compared glove coverage with the colored arm pixels of all 18 selectable bodies in Shot 2–4 and Block 1–2. The only exposed arm pixels were on Elf in Block 2. The repair moves the Elf’s own swatched pixels on the builder’s private arm copy, before applying gloves, bows and shields.
- **Independent reference.** A private v.126 player loaded an Elf source texture with the Human’s original Block 2 arm artwork substituted before swatching. All 148 v.127 atlases from 74 selections matched that reference byte for byte. The 114 Elf sheets covered empty hands, the seven gloves, bow, firearm, shield and back layers, and all 25 Body swatches. Every change was confined to Block 2. All 34 sheets for the 17 other bodies matched v.126 in full.
- **Unity playback.** In a private scene with the original Animators enabled, all 36 Shot and Block draws on six outfits matched the reference atlas after alpha blending. These included Elf with Alien, Predator and Bow, Snow Rider with shield and Revolver, Dude Maul with Bolt, an unarmored Elf, and a Merman control.

## v.126 glove alignment on six armors in Shot 1

Dude Maul, Dude Vader, Expert Sheef, Imperial Storm Duder, Predator and Snow Rider share the Alien glove’s one-pixel offset. In v.125 each exposed two Merman hand pixels and painted over the two outline pixels to their right. The repair moves the forward two-by-two glove patch one pixel left using each armor’s selected shading. [Compare the six armors with the hand visible and with Bow equipped](v126-shot-gloves.png)

- **Atlas comparison.** A private v.125 reference loaded the corrected glove artwork before Unity applied any swatches or composed the outfit. All 142 v.126 atlases matched that reference byte for byte. The 71 selections used both ordinary and forced-merge rendering and covered the six armors on Merman with the Weapon slot empty, each of the five bows, Bolt, and four additional combinations of swatches with Space Back and Blue Shield. Five control selections included the previously corrected Alien.
- **Scope.** Against the shipped v.125 build, the 132 affected atlases changed only in the two hand rows of Shot 1. Where the two glove columns had distinct shades, all six pixels in the old and new footprint changed. With uniform shading, four changed. All ten control atlases matched v.125 throughout.
- **Playback.** A private scene with the original Animators enabled played Shot with each of the six armors, first with the Weapon slot empty and then with Bow. All 48 on-screen character poses matched the independent reference after alpha blending.

## v.125 Alien glove alignment in Shot 1

On Merman with Alien armor, Bolt, Space Back and Blue Shield, the rightmost glove patch in Shot 1 sat one pixel to the right of the hand. On two consecutive rows it exposed the body swatch at x=35 and painted over the black outline at x=37. The arm artwork places the hand interior at x=35–36. [Compare the reported frame before and after](v125-alien-shot-hand.png)

The builder checks the Alien armor key and the original Shot 1 glove silhouette, then shifts the two-by-two patch left on a private copy of the glove layer. This preserves the selected armor color and lets Unity draw the hand outline and any foreground equipment in their original order. Both ordinary unarmed composition and the firearm pose pass use this lookup.

The comparison used 78 selections in the ordinary and forced-merge paths. A separate private copy of the v.124 player loaded source artwork with the glove repositioned before swatching or layering. Each of the 156 v.125 atlases matched that reference byte for byte. Coverage included the reported outfit with all 23 firearms and Empty, all 18 bodies, all 25 armor swatches, all five bows, Sword, and four other armor selections including Empty. Against v.124, exactly four pixels changed in each of the 148 Alien atlases, and all eight armor controls were identical. In private Unity playback, the character draw matched the repaired atlas for the reported Merman outfit and a Furry with Alien and Revolver, with separate and attached firearm rendering.

## v.124 unarmed Shot and Block

With a firearm selected, all four Shot frames and both Block frames use the same pose, colors and layer order as the outfit with Firearm set to Empty. This supersedes the v.123 pose choice. The comparison image shows three Human selections followed by two layered outfits. [View the six frames](v124-unarmed-shot-block.png)

The builder composes the outfit a second time with the effective firearm key set to Empty and captures just the six tiles before uploading the ordinary atlas. It retains the firearm selection for other poses. In detached playback the body sprite resolver also suppresses the separate firearm and its muzzle effects for these six sprite keys. A rebuild mid-pose observes the same visibility state.

- **Unity atlas comparison.** 144 selections produced 288 complete atlases across the ordinary and forced-merge paths. Every target tile matched its outfit’s Empty control byte for byte, and all pixels outside the six cells matched v.123. All 100 Empty control atlases also matched v.123 throughout. Coverage included all 23 firearms on Human and on Merman with Alien, Space Back and Blue Shield, all 18 Body items, and all 25 swatches on a Furry with Angel, Hellsing, Cape, Small Backpack and Blue Shield.
- **Unity playback.** The six poses were checked on five outfits, with both separate and attached firearm rendering. Tests exercised switching gear, hiding, showing and removing a firearm mid-Block, returning to Ready, and using Fire and PowerFire. In a transition test, all 197 sampled Shot and Block draws were free of the gun and muzzle effect, including attempts to fire while blocking. Both reappeared when firing from Ready. The public preview and PNG export use the first idle frame.
- **Rebuild cost.** The extra composition runs once per armed rebuild. In a seven-rebuild desktop Chromium sample, median native rebuild time went from 38 to 58 ms for Human with AK-47 and from 49 to 55 ms for the layered Furry. Device and outfit affect timing.

## v.123 firearms throughout Shot and Block

The approved B row is now used for the four Shot poses and both Block poses in the merged sheet. Across the 23 selectable firearms this fills 129 blank poses. Revolver and Stels Pistol retain their four original Shot poses each. Stels Pistol also retains its original first Block pose. [View the six merged frames on five outfits](v123-shot-block.png)

The native builder uses the selected firearm's own Ready sprite, including its material and grip markers. That sprite matched the detached firearm's pixel placement across all 138 Shot and Block draws previously captured on a Furry with Small Backpack and Blue Shield. When an attached firearm or a forced merge needs the sprite, the helper checks its Ready silhouette and copies visible texels only into tiles that are entirely transparent in both the original firearm and its private copy. The original hand-color and shield passes then compose the outfit.

- **Independent reference.** A private v.122 build loaded original textures with the 129 blank poses filled before Unity built the sheet. All 126 v.123 merged atlases matched that reference byte for byte. The test covered all 23 selectable firearms and Empty on Human and on Merman with Alien, Space Back and Blue Shield, all 25 firearm swatches for AK-47, Revolver and Stels Pistol on a layered Furry, and hide, show and clear transitions.
- **Regression checks.** Across these selections, 484 merged pose tiles changed from v.122. Every change fell in a previously empty firearm pose in the two target rows. All nine authored firearm poses and all 126 ordinary detached atlases matched v.122.
- **Unity playback.** A private v.123 scene played the six poses on Human with AK-47, Revolver and Stels Pistol, Merman with Alien and Bolt, and Furry with Angel and Stels Pistol. The on-screen character matched its native atlas in each pose with both renderer settings. The detached configuration supplied a separate firearm draw. The attached configuration displayed the gun in the character draw. The public preview and PNG export still use the first idle frame.

## v.122 Stels Pistol in merged Block 1

The Stels Pistol has 46 original texels in its first Block frame. In v.121, the duplicate-draw correction from v.117 cleared them in all rendering modes. That prevented a double grip when Unity drew the firearm separately, but removed the gun when Unity merged the firearm into its character atlas.

v.122 applies that correction only when the firearm is detached and the rebuild uses the separate renderer. An attached firearm or a full-sheet rebuild using `forceMerge` retains the original tile. This uses the same private firearm layer and original swatch and hand-color passes.

- **Atlas verification.** A private Unity player built each of 76 selections twice, once with its ordinary renderer and once with a forced merge. All 76 ordinary atlases matched v.121 byte for byte. In the merged sheets, 28 Stels selections changed only in Block 1. Each repaired tile matched Unity's output on v.116, before the duplicate-draw fix. The other 48 merged sheets matched v.121 throughout. The matrix covered all 23 selectable firearms and Empty on Human and Merman with Alien, Space Back and Blue Shield, all 25 firearm swatches on a layered Furry, and hide, show and clear transitions.
- **Playback.** With the two original Animators enabled in a private scene, both Block poses matched their atlas tiles on Human, Merman with Alien and Furry with Angel. The test sampled 24 character draws across v.121 and v.122 in the separate and attached configurations. The ordinary player and PNG export display the first idle frame.

### Shot and Block frame comparison

Each image shows the same Human through four Shot poses (row 10) and two Block poses (row 12). A shows the authored firearm tiles, including the restored Stels Pistol tile. B preserves that artwork and fills empty firearm tiles using the separate firearm's playback position. For each of the nine illustrated fills, a screen capture of the character and firearm drawn together supplied a check on the position, grip and color. The B rows illustrate a possible sheet change.

| Firearm | Frames with original firearm art | Comparison |
| --- | --- | --- |
| AK-47 and 20 other firearms | None of the six | [AK-47 frames](shot-block-ak-47.png) |
| Revolver | Shot 1–4 | [Revolver frames](shot-block-revolver.png) |
| Stels Pistol | Shot 1–4 and Block 1 | [Stels Pistol frames](shot-block-stels-pistol.png) |

## v.121 Revolver Fire tiles

In v.120 the original Revolver layer had no artwork in either Fire tile in row 11. The normal editor could still show the gun by drawing it separately. When Unity merged the firearm into the character sheet, the Revolver disappeared from both poses. [Compare both repaired poses in private Unity playback](v121-revolver-fire.png)

The repair uses the Revolver's own 43 Ready texels, including its five hand-color markers. Fire 1 uses their Ready position. Fire 2 shifts them one texel left, the recoil used by 21 of the 22 firearms that already had both poses. The native builder applies the selected swatch, hand color and shield ordering. It keeps these poses for an attached firearm or a full-sheet rebuild requested with `CharacterBuilder.Rebuild(forceMerge: true)`.

- **Full-sheet comparison.** A private v.120 build loaded a reference texture with the two Revolver poses supplied directly in the original artwork. On v.121, Unity's merged atlases matched that reference across all 76 selections. Against unmodified v.120, 28 Revolver selections changed only in the two Fire tiles. The other 48 matched across the entire 576 × 928 atlas. The matrix included all 23 selectable firearms on Human and Merman with Alien, Space Back and Blue Shield, all 25 firearm swatches on a Furry with Angel, Hellsing, Cape, Space Back and Blue Shield, and hide, show and clear sequences.
- **Playback.** In a private scene with the original Animators enabled, F played both attached Fire poses on Human, Merman with Alien and Furry with Angel. Each of the six v.121 character draws matched its merged tile, and Unity issued no separate firearm draw during those poses. In the normal detached configuration, F and Q continued to draw the Revolver separately. The public preview and PNG export use the first idle frame.
- **Native controls.** The helper checks the item key, original Ready silhouette, private copy and both empty destinations. The fixture compares the complete output and original arrays, including all five grip markers, and tests changed donor pixels, occupied targets, an unrelated key and aliased buffers.

## v.120 firing and Heal playback

On v.119, pressing F or Q with the Firearm slot empty produced a visible muzzle flash. The first effect draw changed 257 screen pixels for F and 463 for Q on a newly loaded Human. The same issue appeared with a Magic Wand equipped by itself. Unity's detached firearm setting stays enabled even after the editor clears or hides the item. The firing action used that setting to select an animation, then spawned the effect regardless of the selection. [See the before and after in private Unity playback](v120-firing.png)

v.120 checks the current character builder's effective Firearm key when a firing action begins. Hiding and clearing the item both empty the key. A visible firearm retains its native recoil, muzzle position and sound path. The patch changes one function, CharacterControls.Fire, which handles F and Q.

- **Firing and return to Ready.** In private Chromium WebGL playback, all 23 selectable firearms displayed both sizes of muzzle flash, including all three effect sprites for each size. Unity drew the character, effect and separate firearm in that order. Empty, Magic Wand alone, hidden Bolt and removed Bolt produced zero firearm or flash draws on either input. Showing Bolt again restored both effects. The rest captures contained the Ready pose and no muzzle flash.
- **Artwork and layers.** The 30 selections included Merman with Alien, Space Back, Blue Shield and Bolt, and Furry with Angel, Hellsing, Cape, Small Backpack, Blue Shield and Stels Pistol. All 240 sampled character draws matched their atlas tiles after blending. All 104 sampled separate firearm textures matched the selected original artwork and the outfit's grip color. Across the 27 selections captured on both versions, the full 576 × 928 RGBA atlases matched pixel for pixel.
- **Heal.** The controller contains an independent Heal state on its effects layer. The original character controls have a Hit shortcut. For Heal, the test called Unity's Animator.Play on the existing state in a private build. On Human and both layered outfits, Heal briefly tinted the character green and returned to the original colors, while each separately drawn gun retained its ordinary tint. The 94 sampled Heal and return draws matched the source pixels blended with Unity's tint to within one 8-bit channel level.
- **Full-sheet follow-up.** The Revolver source has two blank Fire tiles in row 11. All 22 other selectable firearms have art in those tiles. During actual F and Q playback the editor keeps the Body in Ready and draws the Revolver separately, so both shots showed the revolver. A future full-sheet export that reads row 11 directly will need its own Revolver artwork or composition of the separate draw.

The public preview and PNG export use the first idle frame. The playback tests enabled the two original Animator components in a private scene.

## v.119 firearms in the first Die frame

Every selectable firearm appears in Die 1 and leaves view for Die 2 and Die 3. On v.118, Revolver and Stels Pistol disappeared one frame early, and the selectable Shotgun remained in view for all three frames. [All 23 firearms in private Unity playback](v119-firearm-death-poses.png)

Pistol uses the same upright firearm and grip in Slash 1 and Die 1, at the same tile coordinates. Revolver and Stels Pistol each have their own upright Slash 1 artwork. The v.119 helper copies those native pixels into the empty first death pose on the private firearm layer. For Shotgun, Die 2 now reveals the underlying outfit. Die 3 uses the empty-hand silhouette shared by Bolt and the alternate original Shotgun texture, with outline and hand colors from the selected Shotgun. The native builder then applies the outfit's grip color and shield layering.

- **Source comparison.** A private v.118 scene used independently edited source textures for the three firearms. Its complete atlases matched v.119 on 123 selections, including every firearm on Human and on Merman with Alien, Space Back and Blue Shield. The three affected firearms also passed all 25 Firearm swatch controls on a Furry with layered equipment. All 5,217 changed pixels fell in the intended death tiles. The 42 control atlases matched v.118 byte for byte.
- **Playback.** Private Unity playback covered 81 death poses across all 23 firearms, Empty, and three layered outfits. Every Human Die 1 firearm matched the complete original weapon material and the outfit's grip donor. Unity rendered the three poses from the character atlas alone and returned to Ready. With Shotgun equipped, the last two Human poses matched Bolt's gun-free poses pixel for pixel.

## v.118 Space Back and the low stances

Space Back disappeared during the middle Die frame on v.117. A Human wearing it matched an unequipped Human at every pixel in that frame. The original Back texture had 60 opaque pixels in Die 1, an empty Die 2, and 20 opaque pixels in Die 3. Each of the six other Back items repeats its own Die 1 artwork one pixel lower in Die 2.

The v.118 builder verifies the selected Back item, its complete Die 1 silhouette and its empty Die 2 tile. It applies the same one-pixel shift to the item's own swatched artwork on a private copy before Unity composes the outfit. On a Human, 56 of the 60 restored pixels were visible. Nine showed through on the Furry + Angel + Cape + shield outfit and 29 on the Merman + Alien outfit. [Compare the three Die frames in private Unity playback](v118-space-back.png)

For an independent reference, a private copy of the original Unity data supplied those 60 pixels in the Space Back texture. The v.117 builder using that reference and the v.118 builder using the unedited artwork produced identical full atlases for all 57 selections. The cases covered all 25 Back swatches, all 23 selectable firearms plus Empty, and every Back option. Against v.117 with the unedited artwork, all 951 changed pixels fell in Space Back's Die 2 tile. Seven control atlases matched throughout.

### Crouch, crawl, stand, Hit and Die

- **Movement and layers.** Hold Down, add Right to crawl, release Right, then release Down to stand. The original SitDown and StandUp clips travel between the first two Crawl sprites and Ready. Private playback covered all four low-stance tiles and all three Die tiles across 30 equipment selections, including Human, the five tailed Bodies, and layered armor, backpack and shield controls. All 210 Body draws matched the sampled atlas after alpha blending. All 60 armed low-stance firearm textures matched the original Bolt with the outfit's hand color. The three Die frames used the character atlas alone.
- **Tails.** The five bare tailed Bodies passed the tail-to-torso connection check in all seven poses with Bolt. Alien Armor passed 1,068 tail-mask site checks across armed and unarmed outfits. Seven lizard pixels differed from the Human control. A second run removed the reviewed tail sites from the original lizard Body textures before Unity built the outfit. The Alien outfits matched that reference byte for byte. The corresponding outfits without Alien exposed the removed pixels.
- **Hit.** The original Hit clip animates the SpriteRenderer's green and blue channels. In private playback, H produced a red flash on both a Human and a Merman wearing Alien, Blue Shield, Space Back and Bolt, then returned the Body to its ordinary colors. Across 13 sampled Hit and Ready draws, visible Body colors were within one 8-bit channel level of the predicted tint and alpha blend.
- **Firearms during Die.** The original poses differ by item. Bolt and Pistol appear in Die 1 and disappear in Die 2. Revolver and Stels Pistol are absent in Die 1 as well. Shotgun remains visible in all three frames. [Compare the firearm poses on the same Human](v117-firearm-death-poses.png)

## v.117 Stels Pistol during Block

In the first Block frame, v.116 drew the Stels Pistol twice. Drawing the five partially transparent grip pixels twice changed their final color. On the Human it also left an extra black edge. In the Furry + Angel + Hellsing + Cape outfit a black edge covered white equipment art. The separate firearm sprite and the firearm layer's Block 1 tile contained the same 46 original texels in the same positions, including the five hand markers.

[First Block frame on three outfits, with changed screen pixels highlighted](v117-stels-block.png)

The v.117 builder checks the selected firearm, both 64 × 64 silhouettes, all visible colors, hand markers and the private copy before clearing the duplicate from the firearm layer. Unity then merges the shield and applies its usual hand color. The original Stels Pistol texture supplies the separate draw.

### Jab, Shot and Block playback

The v.21–v.23 changelogs referred to animation rows 10 and 12 as Jab and Bow Shot. The original Unity clips and their active sprite keys identify **row 8 as Jab** (three frames), **row 10 as Shot** (four frames), and **row 12 as Block** (two frames). A private v.116 session read the active keys in native memory during each corresponding atlas draw. Press J, O and B respectively with the original Animators enabled. R returns to Ready.

With the AK-47 equipped, a Human's Body-only draw lacks the extended unarmed arm in Shot and Block. The second draw supplies the firearm and gripping hand. Copying unarmed pixels onto that pose would leave an extra arm. A future sheet export showing the complete armed pose would need to composite the separate draw at its playback position. [Unarmed, Body-only and combined AK-47 playback](v116-ak47-draws.png)

- **v.116 audit.** All 324 Body draws (36 equipment selections × nine poses) matched their actual Unity UV rectangles after alpha blending. Across all 23 selectable firearms on a Furry with Small Backpack and Blue Shield, Jab carried the firearm in the character atlas. Shot and Block used a separate draw in every armed pose. All 174 sampled separate firearm textures across the matrix matched the original artwork with the outfit's idle hand donor.
- **Single-draw control.** In a private v.116 session, the same outfit equipped with Pistol supplied the underlying Block tile. Substituting that tile for the Stels Pistol tile left the native separate Stels Pistol draw in place. The v.117 player matched this control on Human, Furry + Small Backpack + Blue Shield, and Furry + Angel + Hellsing + Cape. Across these three outfits and their Pistol controls, 90 on-screen comparisons passed.
- **Atlas regression.** Across 74 matched v.116 and v.117 full atlases, the 26 Stels Pistol selections differed only in Block 1. Each matched the single-draw control. The checks covered all 25 Firearm swatch controls and the layered shield case. All 48 control atlases matched v.116 byte for byte.

## v.116 back-carried weapons during climbs

In v.115, Axe, Broadsword, Knife, Magic Wand and Sword disappeared in both climbing frames. Each of the other 99 selectable melee items had original climbing artwork. Private Unity playback confirmed that equipping any of the five produced the same climbing sprite as leaving Weapon empty.

The two repaired poses use each weapon’s own inventory pixels and selected swatch. Hunter Knife supplied the placement reference for Knife, Iron Sword and the colored wands supplied the grip-up references for the blades and wand, and Small Axe and Woodcutter Axe supplied the head-up references for Axe. The repair runs on the Weapon layer so the original climbing draw order determines which pixels a cape covers.

[Both climbing poses before and after the repair, including the cape comparison](v116-climbing-weapons.png)

- **Swatches.** Each of the five weapons passed a pixel comparison in both complete climbing tiles for all 25 native Weapon swatch controls. Each item produced 25 distinct palettes.
- **Layering.** Across 28 full-atlas comparisons with v.115, all 763 visible pixel changes were in the two climbing frames. The outfits included a bare Human, a layered Furry in Angel armor, and a layered Merman in Alien armor. In the layered outfits, the cape covered 344 repaired weapon pixels. All 13 controls, including hidden weapons and unaffected items, matched v.115 across the complete atlas.
- **Playback.** The repaired player passed 53 on-screen outfit and pose comparisons, including both climbing frames for each of the five weapons, alone and with a cape. The jumping and landing audit also checked all 23 selectable firearms. Unity drew each firearm separately during jumps and again after landing. During climbing, the firearm appeared in the character atlas in both poses.

The public preview and PNG export still use the first idle frame. The comparison image comes from a private Unity scene with the original Animators enabled.

## v.115 Pistol roll frame

On v.114 the Pistol disappeared for the seventh frame of the roll. The original Pistol texture has a completely transparent cell there. The other 22 selectable firearms each have visible artwork in all nine roll frames. A private Unity playback capture reproduced the dropout on a Furry wearing Small Backpack and Blue Shield.

[Frames 6, 7 and 8 before and after the repair](v115-pistol-roll.png)

Revolver and Stels Pistol each supply an independent placement reference. For both items, rotating the complete frame 8 firearm by 180° reproduces frame 7 exactly, including the colors and all five grip sites. With the top left of Unity’s 64 × 64 roll tile as the origin, source (x, y) maps to (67 − x, 100 − y). The Pistol has the same five grip sites in frame 8. The repair uses its own 38 firearm pixels and five grip pixels. Its frame 7 placement is reconstructed from the two references.

The native builder checks the selected Firearm key, the empty target tile, the full donor silhouette and the grip markers before changing the private firearm clone. Shield composition and the existing outfit hand-color correction then run in their usual order.

### Roll coverage

- **Playback.** On v.114, all 18 tested outfits reached every roll frame and returned to the ready pose. The outfits included the five tailed Bodies with and without Bolt, Human controls, and layered outfits. The on-screen Body draw matched its atlas at all 162 outfit/frame combinations after alpha blending. Across 309 sampled roll draws, Unity issued no separate firearm draw. Armed roll poses carried the firearm in the character atlas. In all 462 sampled armed ready draws after the roll, Unity drew the firearm separately. The five bare Bodies passed the existing detached-tail comparison against their matched unarmed poses.
- **Firearm artwork.** All 23 selectable firearms were tested on a Furry with Body swatch 19, Blue Shield and Small Backpack. Across the nine roll frames, all 16,066 visible firearm artwork pixels matched their source and all 1,367 original grip markers matched that outfit’s first-idle donor. The Pistol’s blank frame was the sole source gap.
- **Alien Armor.** In the Merman + Alien + Small Backpack + Blue Shield + 2-Shotgun outfit, all 44 roll tail-mask sites matched the Human control. Removing only the Armor exposed Body differences at 33 of those sites.
- **Repair verification.** Across 42 v.114/v.115 full-atlas pairs, all 19 Pistol outfits matched the predicted rotation and the other 23 controls matched v.114 byte for byte. All 723 changed pixels fell on the 43 reconstructed sites in frame 7. The matrix covered six Bodies, contrasting swatches, layered outfits, every other selectable firearm and Empty. In the private v.115 scene, Furry + Pistol and Furry + Revolver each completed all nine roll frames and returned to both ready poses. The resulting on-screen Body pixels matched the native atlases.

The public preview and PNG export continue to use the first idle frame. To reproduce the animated comparison, enable the original Animators in the private test scene, equip Pistol, press N to roll, and read the seventh tile at atlas x = 384–447, y = 864–927.

## v.114 melee slash and private playback

Axe, Sword and Magic Wand each have a flat slash effect in animation row 9, frame 3. The original Unity art and the v.36/v.37 changelogs identify 60, 63 and 91 effect pixels respectively. In v.113 these rendered pale at startup, brown with Weapon swatch 4 and cyan with swatch 19. In v.114 each effect renders opaque white. The weapon art retains the selected swatch. The independent [source tile fixtures](../../tests/v114-weapon-tiles.json) use `*` for the effect and `#` for other Weapon art.

Chromium captured 30 before-and-after pairs of complete 576 × 928 Unity atlases. The matrix included the three weapons, Broadsword and Empty, each at the three swatches on a Human and on a Furry wearing Angel, Hellsing, Cape, Small Backpack and Blue Shield. Across the 18 changed pairs, all 1,284 pixel differences fell on the expected effect. Both controls and every first-idle frame matched v.113. Two additional pairs used Executioner and Druid Helmet with Magic Wand or Empty. Sixteen effect pixels overlapped other visible art, and the wand kept its original draw priority.

The private playtest enabled both original Unity Animators. It captured complete idle and walk loops for Human + Axe, the layered Furry + Sword, Merman + Magic Wand and Werewolf + Alien + Small Backpack + Bolt. It also captured each melee swing through all four slash frames and the armed ready poses with a separate Bolt draw. Across 44 distinct outfit/pose combinations, all visible Body-draw texels matched the corresponding atlas and transparent texels preserved the scene background. The three slashes were visible at their expected colors on screen. The public preview and PNG export use the first idle frame.

A second run compared repeated visits to the same pose. All 39 repeated Body draws matched their atlas after accounting for character movement. One combined walk capture showed three extra white texels below the Werewolf. Isolating the draws placed them outside Bolt’s screen bounds and the Body draw matched its reference. At the same screen position, 12 further v.113 captures and 13 v.114 captures of that walk pose matched byte for byte for the Body, Bolt, and combined result. The movement-effect trace below identifies the transient.

[Three slash sequences and the armed walk, captured from Unity](v114-playback.png)

### White pixels beneath the Werewolf

Unity’s original `Run` effect draws the three white pixels under the feet. In the shipped `resources.assets`, the `Run` animation clip (object 346) references `Run_0`, `Run_1` and `Run_2` in order. Its first sprite (object 581) uses rectangle (0, 148, 48, 24) on the 288 × 172 `SpriteEffects` texture (object 146), measured from the bottom left. Decoding that rectangle gives exactly three opaque white texels, at x = 18–20 on its bottom row.

In the private v.114 scene, equip Werewolf, Alien, Small Backpack and Bolt. Walk to the right edge, release Right, then press Right again. Capture the framebuffer immediately before and after the draw that samples the `Run_0` rectangle. On 14 draws during walk frame 1, that single draw produced exactly the same 44 white screen pixels as the original capture (x = 307–317, y = 295–298, measured from the top left). With the movement-effect draw suppressed in the test, all 24 observed `Run_0` calls in the right-edge control produced zero changed pixels. An unarmed Human also produced the strip when starting to run.

For future animation checks, compare the character atlas to the Body draw and compare the firearm across its own draw. A framebuffer comparison spanning both can include movement effects rendered between them. The official first-idle preview and PNG export use the character atlas.

## v.113 remaining Armor sites

All 54 observations left by the v.112 review now match their verified reference colors in the Human + Bolt atlas. The repair covers the neighboring pixels that belong to the same features. Across 102 reviewed coordinates, Bolt exposes 100 and covers two on Dracula’s right collar.

| Armor | Previously flagged sites | Reviewed coordinates | Pose evidence |
| --- | ---: | ---: | --- |
| Alien | 1 | 1 | The unarmed outfit and original Alien texture both supply the outline pixel that joins the dark edges at (27,21) in row 11, frame 2. |
| Angel | 3 | 14 | The four-column inner-wing region has a unique alignment with the accepted idle wing in both the private Armor layer and the unarmed outfit. It moves down one pixel in row 12, frame 2 and stays at idle height in row 14, frame 1. |
| Dracula | 50 | 87 | The actual pose’s collar texture and the unarmed outfit supply 71 collar colors and one hem pixel. Fifteen seam pixels follow the continuous dark torso boundary upwards from its red hem, using the accepted idle seam shade. |

[Before and after](v113-armor-poses.png) · [All 54 observations and rendered RGBA values](v113-armor-review.csv)

The builder applies the pose function only for the Armor recipe validated by the v.112 layer checks. Alien and Dracula fill transparent Armor pixels. Angel recolors opaque wing pixels. Each color comes from the current private Armor array. Existing firearm coverage blocks the write.

Chromium produced 92 before-and-after full-atlas pairs across the three Armor items, all 23 selectable firearms, bare and stacked outfits, alternate swatches, no firearm and unrelated Armor controls. The 77 changed pairs differed at 2,285 pixels in total. Every change fell within a reviewed site. All first-idle frames and visible firearm hand markers matched v.112. A second check independently composed 12 stacked outfits from the original Unity layer arrays and native swatch donors. All 408 site comparisons matched, including 102 visible changes.

A playback test enabled the Unity Animators in a temporary scene. Row 3, frame 3 showed all 12 Dracula collar pixels at their expected colors after the Body and separate Bolt draws.

## v.112 equipment artwork

| Item | Additional armed poses | Changed pixels with Bolt across these poses |
| --- | ---: | ---: |
| Cape | 1 | 1 |
| Apache Armor | 8 | 8 |
| Alien Armor | 2 | 8 |
| Angel Armor | 8 | 52 |
| Dracula Armor | 16 | 178 |
| Hellsing Helmet on Human | 8 | 8 |

[Compare v.111 and v.112 on the Unity atlas](v112-equipment-poses.png) · [Reviewed pose coordinates](v112-gear-poses.json)

The reference is each item’s accepted first-idle correction. A test version of v.111 exposed the private layers and skipped the idle geometry writes to show the original artwork. Each placement required a unique alignment of the complete feature under comparison. For example, both original Cape textures repeat the same 5 × 5 neighborhood in the second idle. For Angel, the unarmed and uncorrected armed renders can agree throughout the wing region even when an occluded part of the underlying layer differs. Dracula’s two collar sides and lower seam were checked independently against the rendered controls and original source artwork. The placement file records the reference sites and their row, frame, x offset and y offset.

Each repair runs after the existing item, firearm and layer checks. The rendered firearm blocks writes wherever it has coverage. Hellsing fills only empty pixels on the private Human Body. Apache can erase its private shadow only when its silhouette matches the original shadow. The other items take their colors from the live swatch donors used by their first-idle corrections.

Chromium built 258 paired full atlases from v.111 and v.112. The sweep included all 23 selectable firearms for each of the six repaired items, plus Small Backpack and Snow Rider controls. The 165 changed pairs differed at 5,756 pixels in total. Every difference was within a verified feature footprint. All first-idle tiles, all unarmed atlases and every firearm hand marker matched v.111 byte for byte.

An additional 20 stacked outfit comparisons included Human and Furry, two firearms, unarmed controls, matched Cape and Back swatches, Blue Shield, Hellsing and four Armor items. The test reconstructed Unity’s composition from the original v.111 layer arrays, the independent placement fixtures and each outfit’s native swatch donors. All 1,072 target-site comparisons matched the v.112 render, including 351 visible changes.

In a separate test scene with both Unity Animators enabled, Chromium captured the Body draw and the following Bolt draw in row 2, frame 1. All 29 repaired sites across the five affected Armor and Helmet outfits had the expected color or transparency on screen after both draws. Snow Rider served as the sixth outfit control.

### Remaining pose questions

The nine Snow Rider candidates in row 4 are accounted for. All 625 visible helmet pixels distinguished from the matching Human across those four frames appeared one pixel higher in the armed render, with identical RGBA.

Rechecking the v.111 candidate list with Bolt leaves 54 observations whose pixels still differ from the first-idle reference. One is on Alien, three are on Angel and 50 are on Dracula. Their surrounding artwork differs across poses or the whole collar, wing or seam does not support the suggested placement. These observations need pose-specific references before extending the templates. Several observations can refer to the same feature.

## v.111 firearm hands

Unity uses two firearm images. For some poses it bakes the firearm into the character atlas. For others it builds a separate 64 × 64 sprite from the selected firearm. On v.110, Furry with Bolt had the correct hand in the first idle pose and the default Human hand in the second idle and walk poses. Adding a Cape or Small Backpack could also give baked hands a rear item’s color.

[Compare the second idle and walk images for Furry with Bolt](v111-firearm-hands.png)

The builder now follows its private firearm array through the shield merge and pose-shift clones. After the existing first-idle passes it checks their donor against every idle marker on that array. The animation helper recolors only surviving firearm markers. When Unity creates the separate sprite, it uses the same donor for marked pixels as it copies them into the new texture. An unknown donor or a mismatch at a first-idle marker skips both changes.

Chromium WebGL produced 72 paired full-atlas captures from v.110 and v.111. Every visible hand marker in the candidate matched the reference on that outfit’s first idle. Across 52 changed pairs, 6,837 marker RGB values changed. Every alpha value, every other pixel, and every first-idle frame matched v.110. The sweep included all 23 nonempty firearms on Furry with Small Backpack and Blue Shield. Bolt controls included Werewolf, Merman, Cape, Alien gloves, and Body swatch indices 4, 12 and 19.

A separate test scene enabled both Unity Animators. For ten matched outfit pairs we read the actual 64 × 64 texture during the first walk-frame firearm draw and captured the framebuffer across that draw. Each candidate texture matched v.110 byte for byte outside its seven hand markers. All seven matched the current idle donor, including the tinted Alien glove. The public player continues to use the first idle for its preview and export.

### Remaining equipment artwork

[Candidate atlas coordinates and comparison colors](v111-gear-candidates.csv)

The comparison covers all 14 animation rows with Bolt on Human. Each CSV entry has a first-idle reference site from the original accepted fixture. At the candidate site the selected item, Human and Bolt source textures and the unarmed outfit, unarmed Human and armed Human renders have the same local neighborhood as the reference site, allowing translations of up to two pixels. The equipped render differs. Coordinates start at zero within each tile. Row and frame numbers start at one. Several translations can match one correction, so the rows are candidate locations for review.

- Apache, Alien, Dracula and Hellsing have differences with matching 5 × 5 neighborhoods. For example, in row 2 frame 1 Apache retains an opaque black pixel at (27,17), and Alien loses four torso pixels at x=27, y=18–21.
- Angel has 3 × 3 matches. Snow Rider has nine source-colored pixels across row 4’s four frames that disappear when armed. Their local neighborhoods do not establish the intended outline.
- Cape loses its known red pixel at (27,17) in the second idle. Small Backpack with Apache passed its first-idle depth control with both Bolt and E-11, with and without Blue Shield. The backpack is visible with Bolt and the foreground is black with E-11.

## v.110 Alien Armor

Alien Armor now suppresses the underlying tail in 42 additional poses for each of the five tailed Bodies. The first idle frame continues to use its original mask. The native builder applies the animation mask only after the existing Alien Armor check validates the selected Body and its private pixel array.

[Compare the five Bodies and two Unity playback captures](v110-alien-armor.png)

The masks use the original Body texture silhouettes. All 47 populated animation cells were reviewed for each Body, including the climbing and rolling poses. The Orc, Vampire and Zombie A torso silhouettes served as tailless controls. The mask preserves Furry’s separate right-side detail in Roll frame 3 and Fire Lizard’s additional torso artwork in Roll. The two lizards have distinct outline pixels in Roll frame 9.

| Body | Additional poses with a tail mask | Body texels in those masks |
| --- | ---: | ---: |
| Werewolf | 42 | 865 |
| Furry | 42 | 1,050 |
| Merman | 42 | 359 |
| Lizard | 42 | 747 |
| Fire Lizard | 42 | 747 |

For the Chromium WebGL comparisons, the same selections went through three native builds. v.109 supplied the original image. A test build cleared the entire private Body array after the same Alien check, exposing all underlying equipment at the target sites. The v.110 result had to equal that control at every mask coordinate and equal v.109 everywhere else, across the full 576 × 928 RGBA atlas. The 66 outfit comparisons included all 18 Bodies, unarmed and armed characters, other Armor, matching swatches, and stacks with Hellsing, Small Backpack, Cape and Blue Shield. Unity playback additionally covered unarmed Merman and Werewolf with the separately drawn Bolt.

The firearm sweep compared all 23 selectable firearms on each of the five Bodies. All 4,830 pose comparisons passed the same checks. Of these, 4,614 showed a pixel difference from v.109. In the remaining comparisons, the other layers already concealed the Body tail.

## v.109 player results

All 28 Bolt-equipped poses flagged by the original tail check now connect the surviving Body tail to the torso in the Unity-built atlas. This includes 16 Werewolf, 6 Furry and 6 Merman poses. The public preview and PNG export still display the first idle frame.

The width, height and slope of each join follow the surviving tail and torso in that pose. Every filled Bolt site was empty in the original Body source and armed render, and inside the matched unarmed silhouette. The short joins reconstruct the hidden artwork using the selected Body’s outline and shade. They use the same two color donors as the accepted first-idle correction. The builder supplies the private Body copy and original firearm, and bypasses the repair for Alien Armor.

[Before and after during Unity playback](v109-playback.png) · [Per-pose pixel fixtures](v109-tail-fixtures.json)

The playback image shows the Body and Bolt drawn in the same Unity frame with the two Animator components enabled in a test scene. Labels identify the atlas row and frame. In the fixtures, coordinates are tile-local and measured from the top left. Each string represents one row. `#` marks existing Body art, `.` marks an empty control, `O` is a new outline pixel and `S` is a new shade pixel.

Across the original 226 equipment comparisons, 174 full atlases were byte-identical to v.108. The other 52 differed only at the listed repair sites, with 2,248 previously transparent pixels filled in total. The earlier six candidate poses also matched their previous captures across the tested outfits.

The firearm sweep covered all 23 nonempty Firearm dropdown options. All 644 affected Body/pose/firearm combinations had visible tail and torso source pixels in the same connected component. A second set of controls used Body swatch indices 4, 12 and 19 with Bolt, E-11 and no firearm, including layered outfits. The repaired colors matched the same Body’s live idle donors in each observed change. Unarmed and Alien Armor controls matched v.108 byte for byte.

In separate layer-order tests, Angel Armor retained all 131 independently identified foreground pixels at would-be repair sites. Small Backpack alone stayed behind the tail at all 140 overlapping sites across the three Bodies. The full comparison included a stacked outfit with Angel Armor, Santa Hood Beard, Cape, Small Backpack and Blue Shield.

## v.108 investigation

The v.108 public player uses the first idle frame. These captures come from a separate Chromium WebGL test build using the v.107 native player and startup swatches. The experiment re-enabled the two Unity Animator components for playback. The native rebuild supplied a private Body copy and the original firearm atlas to the candidate helper, and skipped Alien Armor.

[Atlas pose comparison](bolt-tail-poses.png) · [Pose coordinates](bolt-tail-poses.csv) · [Furry push playback](furry-push.png) · [Outfit comparisons](atlas-controls.csv)

## Identifying a detached tail

Compare each Bolt-equipped pose with the unarmed version of the same Body, the original Body artwork, and a Human control. A detached region must contain at least two left-side pixels that match the unarmed Body, differ from the Human control, and connect to the torso in the unarmed pose. Count diagonal neighbors as connected. The screen covered Werewolf, Furry, Merman, Lizard and Fire Lizard across 14 animation rows, including Roll. It can miss thin gaps that leave a connection intact.

| Body | Flagged frames | Reconnected by the candidate | Open |
| --- | ---: | ---: | ---: |
| Werewolf | 16 | 1 | 15 |
| Furry | 6 | 4 | 2 |
| Merman | 6 | 1 | 5 |
| Lizard | 0 | 0 | 0 |
| Fire Lizard | 0 | 0 | 0 |

## Reconstructing the six tested poses

Use the Body-specific target coordinates and two live Body color donors from `prototype/native_armed_body_v99.c`. For each joined row in the pose CSV, translate only the target coordinates by the listed deltas. Atlas coordinates are `64 * (frame - 1) + x + delta_x` and `64 * row + y + delta_y`, measured from the top left. Sample donor colors at the original first-idle coordinates. Write only where the private Body pixel and the corresponding firearm pixel are both transparent.

Row 2, frame 1 is the reference pose for the three Bodies. Furry's three push frames matched its reference in original Body RGBA and unarmed opacity over the repair sites and their immediate neighbors. A unique translation was required. The other 22 flagged frames need pose-specific artwork decisions or independent donor evidence.

Across 226 original and candidate atlas pairs, 174 were byte-identical. The other 52 had 354 pixel changes in total. Every change filled a transparent pixel at a listed Body site. The outfit CSV gives the number for each pair. Captures include unarmed, different firearm masks, shields, and Alien Armor controls. This series used the startup swatches.

For the three Furry push frames, each playback image combines the actual Body draw with the following separate Bolt draw from the same Unity frame. The tail and torso went from two visible connected components to one in each frame. The large atlas contact sheet shows the builder texture before Unity's separate firearm draw.
