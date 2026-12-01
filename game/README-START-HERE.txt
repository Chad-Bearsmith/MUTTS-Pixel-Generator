MUTTS Pixel Generator [v.132]

Choose a pose from the animation menu above the character. The preview plays
in place. With the menu focused, Left and Right change animations.

Use Randomize above Export to roll items and color swatches for all visible
categories. A roll can equip either a melee weapon or a firearm.
Use Reset above Randomize to restore the starting Human and its default
equipment, colors, and layer visibility.
With the canvas focused, use Up and Down to select an action button and
Enter or Space to activate it.

Play on GitHub Pages at https://chad-bearsmith.github.io/MUTTS-Pixel-Generator/.

Export saves the first idle frame as SpriteSheet.png by default. Alien Armor
hides conflicting Body tail pixels for Fire Lizard, Lizard, Merman, Furry,
and Werewolf with or without a firearm. With a firearm equipped, the hand
color comes from the arm or glove in the current outfit. The first idle
frame restores the verified Body repair pixels for Werewolf, Furry, Merman,
Lizard, and Fire Lizard when a firearm is equipped. The Armor correction
also uses the current item and swatch when Unity renders a firearm copy.
Some other gear combinations still skip automatic underlay correction.

The player reads the bundled game files and saves sprite PNGs locally.
