# MUTTS Pixel Generator release rules

## Distribution

GitHub Pages is the sole official distribution. Push tested changes directly to `main`. The **Deploy public playtest** workflow verifies the build, stages the browser player, and deploys it to [the official site](https://chad-bearsmith.github.io/MUTTS-Pixel-Generator/). Its Pages artifact is for deployment. The Windows launcher and standalone player archives are retired.

## Player and export

Use `MUTTS Pixel Generator` for the browser tab title and `MUTTS Pixel Generator [v.N]` for the Unity product name. Keep the build key, current manifest, README, player instructions and changelog consistent when changing the player. Use `SpriteSheet.png` as the default sprite export filename and preserve user-selected filenames where supported.

Keep the same-origin asset restrictions and local PNG export. Stage only the player files specified by the Pages workflow. Store development tools and diagnostic evidence outside the published site.

## Verification

Run the checks in [Build and test notes](BUILD_AND_TEST.md). Native changes require the full suite, pinned input hashes, and a function-level comparison. For animation and layer repairs, check the actual Unity result with matched outfits, foreground occlusion, and appropriate swatch controls. Preserve accepted reference images and historical results.

Verify the deployment workflow succeeded for the pushed commit. Check the official URL, expected title and changed behavior. For export changes, verify the downloaded PNG and its suggested filename in a browser.
