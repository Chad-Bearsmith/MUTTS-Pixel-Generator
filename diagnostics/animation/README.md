# Armed Body tails during animation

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
