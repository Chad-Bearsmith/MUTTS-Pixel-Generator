# Build, verify, and test notes

## Dependencies

For read-only checks: Python 3.10+ and Node.js 18+ (newer LTS recommended). Native helper rebuild requires Clang with WebAssembly target and a compatible linker. Browser playback tests require a WebGL-capable browser.

This repository contains compiled helpers, so the basic tests do **not** need a Clang installation.

## Repository layout

Development tools live in `scripts/`, pinned native inputs in `baselines/`, regression inputs in `tests/fixtures/`, and captured evidence in `diagnostics/`. The Pages workflow stages the player from `game/`. See the [release rules](MUTTS_PIXEL_GENERATOR_PROJECT_RELEASE_RULES.md) for deployment checks.

## Recommended first checks

```sh
python scripts/verify_repository.py
python scripts/run_tests.py --smoke
python scripts/run_tests.py --full
```

On Windows, run these from the project root in PowerShell with `py` or `python` depending on your installation. Run the full tests after a native correction change or before a release. Some tests allocate substantial WebAssembly memory.

## Native helper rebuild (only when deliberately modifying its C source)

Without the later compile flags, `prototype/native_underlay_v89.c` builds the historical helper represented by `prototype/native_underlay_v89.wasm`. Use the current player commands below for v.136.

Example toolchain commands (Linux/macOS compatible shell, adjust for your Clang installation):

```sh
clang --target=wasm32 -O2 -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--export=phm_native_underlay -o prototype/native_underlay_v89.wasm prototype/native_underlay_v89.c
python scripts/patch_native_underlay_v89.py
python scripts/verify_repository.py
python scripts/run_tests.py --full
```

`scripts/patch_native_underlay_v89.py` asserts the SHA-256 of the pinned `baselines/previous-v88.wasm` input and rewrites `game/Build/WebGL.wasm` by replacing **only function 71935**. Changes for later versions need new versioned scripts and tests, not silent edits to v.89 history.

## Rebuilding the native player

The native Unity Randomize button clones Export's visuals and batches the original dropdown and swatch callbacks into one editor rebuild. Starting in v.97, the entry page and scripts share a build key in their asset URLs. Update that key in the entry page and Randomize script when cutting a new player version.

Reproduce the checked-in helpers with Zig 0.17.1.

```sh
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_alien_body_tail_v90.wasm prototype/native_alien_body_tail_v90.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -DPHM_EXACT_DRACULA_HIGHLIGHT -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_underlay_v91.wasm prototype/native_underlay_v89.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -DPHM_EXACT_DRACULA_HIGHLIGHT -DPHM_PROTECT_SMALL_BACKPACK -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_underlay_v93.wasm prototype/native_underlay_v89.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_hand_fallback_v97.wasm prototype/native_hand_fallback_v97.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_alien_body_mask_v98.wasm prototype/native_alien_body_mask_v98.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_armed_body_v99.wasm prototype/native_armed_body_v99.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_keyed_underlay_v106.wasm prototype/native_keyed_underlay_v106.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -DPHM_EXACT_DRACULA_HIGHLIGHT -DPHM_PROTECT_SMALL_BACKPACK -DPHM_REQUIRE_SELECTED_ITEM -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_underlay_v106.wasm prototype/native_underlay_v89.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_pose_tails_v109.wasm prototype/native_pose_tails_v109.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_pose_hands_v111.wasm prototype/native_pose_hands_v111.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_pose_gear_v112.wasm prototype/native_pose_gear_v112.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_slash_v114.wasm prototype/native_slash_v114.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_pistol_roll_v115.wasm prototype/native_pistol_roll_v115.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_climb_weapons_v116.wasm prototype/native_climb_weapons_v116.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_stels_block_v117.wasm prototype/native_stels_block_v117.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_space_back_v118.wasm prototype/native_space_back_v118.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_death_firearms_v119.wasm prototype/native_death_firearms_v119.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_revolver_fire_v121.wasm prototype/native_revolver_fire_v121.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_shot_block_v123.wasm prototype/native_shot_block_v123.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_unarmed_poses_v124.wasm prototype/native_unarmed_poses_v124.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_alien_shot_glove_v125.wasm prototype/native_alien_shot_glove_v125.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_armor_shot_glove_v126.wasm prototype/native_armor_shot_glove_v126.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_elf_block_arm_v127.wasm prototype/native_elf_block_arm_v127.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_arm_details_v128.wasm prototype/native_arm_details_v128.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_jump_wrist_v129.wasm prototype/native_jump_wrist_v129.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_block_mask_v130.wasm prototype/native_block_mask_v130.c
zig cc --target=wasm32-freestanding -O2 -fno-builtin -nostdlib -Wl,--no-entry -Wl,--import-memory -Wl,--strip-all -o prototype/native_slash_v135.wasm prototype/native_slash_v135.c
python scripts/patch_native_player_v136.py
python scripts/verify_repository.py
python scripts/run_tests.py --full
```

The v.97 patcher reconstructs the pinned v.96 module and inserts the fallback between the original hand-color pass and the firearm underlay. When some equipment combinations make Unity append a copy of the firearm, the fallback finds the unique rendered layer by an exact first-idle match outside the hand-marker colors. It reads the current arm and glove from native captures and writes only the matched layer's marker RGB. Use `--output <path>` to write the module elsewhere.

The v.98 patcher replaces the Body tail helper and updates its existing builder call sites. It selects the first-idle tail mask from the same item keys Unity passes to its pixel lookup. The swatch suffix can vary freely. After the firearm and equipment corrections, the mask clears the selected pixels in the private Body copy whenever the selected Armor key is Alien.

The v.99 helper uses the selected Body key for the verified Furry, Merman, and Werewolf firearm templates. It samples the two donor colors in the private Body copy and checks the current firearm pixels before applying each repair. The call runs after the original underlay and before the Alien Armor tail mask.

The v.100 patcher exports Unity's existing `GameObject.SetActive` function. UI initialization calls it on the `Presets` parent to hide the whole grid and disable its input.

The v.101 patcher routes the Reset clone through Unity's existing button press method. The editor records startup selections, colors, and visibility, then restores them in one rebuild. The v.102 preview uses four design pixels per texel and the default Human's bounds for the fixed shadow anchor.

The v.103 patcher exposes Unity's child count and deferred object destruction. At startup the editor finds Export by name and destroys the optional legacy preset grid. The original serialized Unity scene is preserved in `WebGL.data`.

In v.104 the loading screen stays visible while Unity initializes the editor and removes the grid. The page reveals the canvas after Unity has had a frame to redraw.

The v.105 patcher routes the Unity Export button to the local PNG exporter before Unity invokes the legacy Save callback. Mouse, touch, and keyboard submit use the same Unity button path. With the canvas focused, Up and Down select an action button, and Enter or Space activates it.

The v.106 builder supplies the selected item keys and private pixel arrays to the first-idle underlay. The new pass accepts Unity's rendered firearm copy when it matches the source outside the hand-marker RGB and uses that rendered layer to guard each repair site. The compatibility pass requires the selected item, and Apache's erase is confined to its private Armor and verified shadow arrays. The Hellsing and Snow Rider fallback uses the verified Human Body template.

In v.107 the startup code compacts the Armor and Helmet dropdowns. Unity keeps the compacted index for the displayed selection and passes the original item ID to its selection callback. This keeps each remaining item's swatches and layer corrections associated with the original asset.

The guarded Apache Armor underlay preserves the Small Backpack pixel. The preview and PNG export both read the combined first idle tile. Randomize and Reset inherit Export's styling and apply changes using the native controls in one editor rebuild.

The v.110 patcher reads the reviewed pose masks in `prototype/alien_tail_masks_v110.json`. To reproduce those masks from the extracted original Unity bundle, run `python scripts/generate_alien_masks_v110.py path/to/sharedassets0.assets`. The generator checks the SHA-256 of each input texture. Each placement lists the animation row, frame, local x and local y. Rows and frames start at one. Coordinates start at zero.

The v.111 builder follows the firearm array through Unity’s two clone sites. Its helper accepts the first-idle pass or its shield fallback only after verifying the rendered copy’s seven or nine markers against the current donor. The separate firearm texture uses the same verified color when Unity copies an alpha-254 pixel into its output. The hand helper was built with Zig 0.14.1.

The v.112 patcher extends the three keyed Cape, Armor and Helmet calls. Its pose helper was built with Zig 0.14.1. The regression checks use the reviewed placements in `diagnostics/animation/v112-gear-poses.json` and the accepted v.82 idle colors. They compare complete native arrays, including the rendered firearm and an unrelated rear layer.

The v.113 patcher generates its native function from `prototype/armor_pose_sites_v113.json`. Coordinates are top-down and relative to the 64-pixel tile. Each entry names the live swatch donor for that Armor. The native test checks independent coordinate and color-role digests from the pose review.

The v.114 patcher checks the selected Weapon and its original tile silhouette before cloning the layer. The helper writes white into the reviewed effect spans on the clone. The regression test uses an independent transcription of the original art in `tests/v114-weapon-tiles.json`.

The v.115 helper runs on the private Firearm clone before shield composition and hand recoloring. Its fixture checks the frame 8 Pistol silhouette, the five grip sites, the reconstructed frame 7 placement, and byte identity outside the target.

The v.116 helper shares the v.114 private Weapon clone. Its fixtures check each selected inventory icon, both climbing frames, the swatch colors and byte identity outside the carried artwork.

The v.117 helper was built with Zig 0.14.1. It checks the complete Stels Pistol Block 1 and separate firearm rectangles before clearing the duplicate artwork on the private firearm clone. The regression fixture checks hand markers, material mismatches, invalid and shared arrays, unrelated firearms, and pixels outside the repair.

The v.118 helper was built with Zig 0.14.1. It checks the complete first and second Die tiles on the selected Space Back layer before copying the verified artwork down one pixel onto the private Back clone. The regression fixture covers the source silhouette, empty destination, swatches, aliasing and unrelated items.

The v.119 helper runs on the private firearm clone before shield composition and hand recoloring. Its fixtures cover the two pistol poses, the marked Shotgun and its stock marker, the late hand silhouette, mismatched input and preservation of the source arrays. It was built with Zig 0.14.1.

The v.120 patch adds an early return to the editor character's firing action when its builder has an empty firearm key. The firing guard test exercises Empty, hidden, equipped and unrelated-character cases in an isolated WASM function.

The v.121 helper copies the verified Revolver Ready pixels to its two empty Fire poses when CharacterBuilder keeps the firearm in the atlas. The v.119 and v.121 helpers share `prototype/native_firearm_atlas.h`. Recompiling the v.119 source with Zig 0.14.1 produces its original helper byte for byte.

The v.122 regression test executes the Stels Block call condition from the shipped builder for both renderer settings and both values of forceMerge.

The v.123 helper shares the merged firearm call site with v.121. Its native fixture covers source and clone validation, original and partially populated destination tiles, and all six tile coordinates.

The v.124 regression fixture compares all six unarmed tiles against independently composed layers, including transparent and partially opaque pixels, unchanged source arrays and invalid inputs. The Unity playback findings are in `diagnostics/animation/README.md`.

The v.125 and v.126 glove helpers share the same pixel movement. Compiling the v.125 source with Zig 0.14.1 reproduces the original helper byte for byte. The fixture exercises all seven native armor keys and look-alike rejection in v.126.

The v.125 Alien glove fixture checks donor placement, transparent pixels, overlapping buffers, changed silhouettes, incorrect item keys and source integrity.

The v.127 fixture checks all 19 moved Elf arm texels, overlapping source and destination positions in Block 2, immutable source pixels and unsupported keys or changed artwork.

The v.128 fixture checks all seven removed arm pixels across five poses, source integrity, color independence, and separate validation of each pose.

The v.129 fixture checks the four wrists, original reptilian heads, hidden head, mixed head, source integrity, per-frame validation and swatch donors.

The v.130 fixture checks all eight original mask silhouettes, swatched colors, immutable source textures, changed clones and controls.

The v.131 test executes both optional arm-copy guards taken from the current builder. The private composition routine accepts an empty managed list and uploads the transparent atlas through its existing path.

The v.132 patch exposes the existing Unity Animator and dropdown methods and captures CharacterControls at startup. The player enables the scene Animators after editor initialization. The viewport scales Unity's character, detached firearm and effects draws together. Export reads the first idle tile independently. Run `python tests/test_preview_browser.py` with Playwright Chromium and Pillow installed to exercise the preview controls, mouse and touch input, Reset, Randomize, visibility and PNG downloads. Use `--chromium` to select an installed Chromium executable or `--url` to run against Pages.

The v.133 input bridge feeds held, pressed and released keys to the editor character's original Update, Move and Attack methods. FixedUpdate retains direction and vertical physics and suppresses horizontal displacement for this character. The browser test exercises shortcut input and PNG exports with desktop and touch input.

In v.134, FixedUpdate bounds horizontal travel using the projected camera scale. Reset restores the original transform and clears the rigidbody velocity. Export Animation captures the forced-merge CharacterBuilder.Texture before Unity clears the auxiliary firearm tile and restores ordinary playback in the same callback. The PNG stores native straight-alpha RGBA and original frame geometry.

The v.135 helper was compiled with Zig 0.14.1. Its Slash 3 mask catalogue uses original 64 × 64 frame coordinates. Each cropped tile records the effect (`*`), remaining item art (`#`), and transparency (`.`). The builder checks the selected item, occupied silhouette, and swatched effect pixels before modifying its private layer.

## Native tests are not gameplay tests

The imported native test fixtures model managed arrays, selected inputs, framebuffer, palettes, and weapon alpha. Synthetic test success is useful for safety, **not** proof of the real Unity builder's complete equipment and sprite export behavior. Required live checks include Cape/Back-selected arm overlays, the four new v.89 geometry cases, and regression cases with other weapons and palettes.

## Large binary management

The active checkout keeps the pinned v.87 and v.88 WASM files in `baselines/` and the current `WebGL.data` in `game/Build/` as byte-for-byte development inputs. The `archive/v103-pre-cleanup` tag preserves the v.80–v.86 snapshots, historical patchers and packagers, and original reference ZIP. The same reference PNGs are available directly under `references/`. [Imported source hashes](IMPORTED_SOURCE_SHA256.json) record the original import paths.

```sh
git worktree add --detach ../mutts-v103-archive archive/v103-pre-cleanup
```

In v.108 the loading bar stays up until the Unity player draws the character after editor initialization. Check a fresh launch on desktop and mobile for a direct transition to the editor.

## v.136 catalog and native corrections

The player loads `Build/WebGL-v136.data`. Its source is the pinned `Build/WebGL.data` plus 80 reviewed Texture2D objects and an expanded SpriteCollection. Each source sheet has a bottom-up RGBA32 digest in `prototype/catalog_v136.json`. The generator copies just those image pixels from a privately supplied v4 package. The original player’s other Unity files and existing texture references keep their contents.

To reproduce the compiled data, use Python with Pillow and the system LZ4 library. The helper rebuild uses Zig 0.14.1.

```sh
python scripts/build_catalog_v136.py "/path/to/Pixel Hero Maker v.4.0.unitypackage"
python scripts/patch_native_player_v136.py --zig /path/to/zig
python scripts/verify_repository.py
python scripts/run_tests.py --full
python tests/test_preview_browser.py --chromium /path/to/chromium
```

The Body repair targets are cells where the v4 Body artwork supplies an opaque pixel, the original Body is transparent and the original Arms cover it. The helper uses a matching color from the selected Body after swatching. The builder runs it after the earlier repairs, on its private Body copy with a firearm equipped and the non-Alien armor gate active. Drakosha has a separate Alien mask. Its spans mark the tail extending beyond the corresponding Human, Orc, Teddy and Froggy body silhouettes. Weapon masks protect only the third Slash frame. Loon Stuff keeps both white weapon highlights outside its 92-pixel effect.

A source-built replacement still needs the 21 firearms absent from this package, the remaining MUTTS-only equipment, native correction parity, WebGL downloads and the custom controls. The package targets Unity 2022.3 and the existing player assets identify Unity 2021.3.45f1. A migration can use these exported atlases and the browser tests as reference outputs.

## v.137 item order

Add `--alphabetize` to the v4 catalog build command to generate `Build/WebGL-v137.data`. The builder sorts Texture2D references within each category using Unity's display names and numeric ordering. Unity adds Empty and builds the dropdown labels and icons from these references. The v.136 WebAssembly and sprite pixels are shared by both versions.
