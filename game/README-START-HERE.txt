MUTTS Pixel Generator [v.137]

Click the character to use the animation keys shown at the left. Press and
hold Left or Right to walk, add Shift to run, or hold Down and a direction
to crawl. Up jumps. Movement stays inside the preview panel. H plays Hit,
E plays Heal and releasing L plays Blink. On narrow
screens the shortcuts appear below the editor as touch buttons. Hold two
buttons together for combined movement. I returns to Idle and R to Ready.

Use Randomize above Export to roll items and color swatches for all visible
categories. A roll can equip either a melee weapon or a firearm.
Use Reset above Randomize to restore the starting Human and its default
equipment, colors, layer visibility, and position over the shadow.
With an action button focused, use Up and Down to select an action button and
Enter or Space to activate it.

Play on GitHub Pages at https://chad-bearsmith.github.io/MUTTS-Pixel-Generator/.

Export Animation saves the full 576 x 928 transparent animation atlas as
SpriteSheet-Animation.png. Slash arcs stay white when you recolor the item.
Export saves the first idle frame as SpriteSheet.png.

Alien Armor hides conflicting Body tail pixels for Fire Lizard, Lizard, Merman, Furry,
and Werewolf with or without a firearm. With a firearm equipped, the hand
color comes from the arm or glove in the current outfit. The first idle
frame restores the verified Body repair pixels for Werewolf, Furry, Merman,
Lizard, and Fire Lizard when a firearm is equipped. The Armor correction
also uses the current item and swatch when Unity renders a firearm copy.
Some other gear combinations still skip automatic underlay correction.

The player reads the bundled game files and saves sprite PNGs locally.
