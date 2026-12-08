# Placement table

One row per wild area, in the order the player reaches it: 113 areas from vanilla Emerald's encounter data. In each cell, list species in slot order, most common first, separated by commas. "none" means the area has no table of that kind; an empty cell leaves that table as it is. Fishing lists the three rods separated by " / " (old 2 / good 3 / super 5). Names are English species names; a form can be written as its constant (SPECIES\_...). Levels stay as they are in `wild_encounters.json`.

Generate the JSON after editing: `python3 tools/placement/generate_encounters.py` (`--check` reports whether the JSON is out of date; `--fill-table` copies the JSON's species back into this table).

**Slot rates (percent, most common first)**

- Land (12): 20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1
- Surf (5): 60, 30, 5, 4, 1
- Fishing: Old Rod 70, 30 · Good Rod 60, 20, 20 · Super Rod 40, 40, 15, 4, 1
- Rock Smash (5): 60, 30, 5, 4, 1

**Unlocks at** is the first point the player can reach the area's land encounters. Surf tables need Surf (Badge 5); underwater needs Dive (Badge 7). Rods: Old Rod in Dewford (Badge 1), Good Rod on Route 118 (Badge 5), Super Rod in Mossdeep (Badge 6). Vanilla levels are the original encounter levels, a guide for how strong each area's Pokemon should be.

| Area | Unlocks at | Vanilla levels | Land (12, by rate) | Surf (5) | Fishing (old 2 / good 3 / super 5) | Rock Smash (5) |
| --- | --- | --- | --- | --- | --- | --- |
| Route 101 | Start | 2-3 | Wurmple, Poochyena, Wurmple, Wurmple, Poochyena, Poochyena, Wurmple, Poochyena, Zigzagoon, Zigzagoon, Zigzagoon, Zigzagoon | none | none | none |
| Route 102 | Start | 3-4 | Poochyena, Wurmple, Poochyena, Wurmple, Lotad, Lotad, Zigzagoon, Zigzagoon, Zigzagoon, Ralts, Zigzagoon, Seedot | Marill, Marill, Marill, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Corphish / Corphish, Corphish, Corphish, Corphish, Corphish | none |
| Route 103 | Start | 2-4 | Poochyena, Poochyena, Poochyena, Poochyena, Wingull, Zigzagoon, Zigzagoon, Zigzagoon, Wingull, Wingull, Wingull, Wingull | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 104 | Start | 3-5 | Poochyena, Wurmple, Poochyena, Marill, Marill, Poochyena, Taillow, Taillow, Wingull, Wingull, Wingull, Wingull | Wingull, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Magikarp / Magikarp, Magikarp, Magikarp / Magikarp, Magikarp, Magikarp, Magikarp, Magikarp | none |
| Petalburg City | Start | 5-35 | none | Marill, Marill, Marill, Marill, Marill | Magikarp, Goldeen / Magikarp, Goldeen, Corphish / Corphish, Corphish, Corphish, Corphish, Corphish | none |
| Petalburg Woods | Start | 5-6 | Poochyena, Wurmple, Shroomish, Poochyena, Silcoon, Cascoon, Wurmple, Shroomish, Taillow, Slakoth, Taillow, Slakoth | none | none | none |
| Route 106 | Badge 1 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 116 | Badge 1 | 6-8 | Poochyena, Whismur, Nincada, Abra, Nincada, Taillow, Taillow, Taillow, Poochyena, Poochyena, Skitty, Skitty | none | none | none |
| Dewford Town | Badge 1 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Granite Cave 1F | Badge 1 | 6-10 | Zubat, Makuhita, Makuhita, Zubat, Makuhita, Abra, Makuhita, Makuhita, Geodude, Geodude, Geodude, Geodude | none | none | none |
| Granite Cave B1F | Badge 1 | 9-11 | Zubat, Aron, Aron, Aron, Zubat, Abra, Makuhita, Makuhita, Sableye, Sableye, Sableye, Sableye | none | none | none |
| Granite Cave B2F | Badge 1 | 10-12 | Zubat, Aron, Aron, Zubat, Aron, Abra, Sableye, Sableye, Sableye, Sableye, Sableye, Sableye | none | none | Geodude, Nosepass, Geodude, Geodude, Geodude |
| Granite Cave Stevens Room | Badge 1 | 6-10 | Zubat, Makuhita, Makuhita, Zubat, Makuhita, Abra, Makuhita, Makuhita, Aron, Aron, Aron, Aron | none | none | none |
| Rusturf Tunnel | Badge 1 | 5-8 | Whismur, Whismur, Whismur, Whismur, Whismur, Whismur, Whismur, Whismur, Whismur, Whismur, Whismur, Whismur | none | none | none |
| Route 109 | Badge 2 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 110 | Badge 2 | 12-13 | Poochyena, Electrike, Gulpin, Electrike, Minun, Oddish, Minun, Gulpin, Wingull, Wingull, Plusle, Plusle | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 117 | Badge 2 | 13-14 | Poochyena, Oddish, Poochyena, Oddish, Marill, Oddish, Illumise, Illumise, Illumise, Illumise, Volbeat, Seedot | Marill, Marill, Marill, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Corphish / Corphish, Corphish, Corphish, Corphish, Corphish | none |
| Slateport City | Badge 2 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 111 | Badge 3 | 19-22 | Sandshrew, Trapinch, Sandshrew, Trapinch, Baltoy, Baltoy, Sandshrew, Trapinch, Baltoy, Cacnea, Cacnea, Cacnea | Marill, Marill, Marill, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | Geodude, Geodude, Geodude, Geodude, Geodude |
| Route 112 | Badge 3 | 14-16 | Numel, Numel, Marill, Numel, Numel, Marill, Numel, Marill, Numel, Numel, Numel, Numel | none | none | none |
| Route 113 | Badge 3 | 14-16 | Spinda, Spinda, Slugma, Spinda, Spinda, Slugma, Spinda, Slugma, Spinda, Skarmory, Spinda, Skarmory | none | none | none |
| Route 114 | Badge 3 | 15-18 | Swablu, Lotad, Swablu, Swablu, Lotad, Lombre, Lombre, Lombre, Seviper, Seviper, Seviper, Nuzleaf | Marill, Marill, Marill, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | Geodude, Geodude, Geodude, Geodude, Geodude |
| Route 115 | Badge 3 | 23-26 | Swablu, Taillow, Swablu, Taillow, Taillow, Swellow, Jigglypuff, Jigglypuff, Wingull, Wingull, Wingull, Wingull | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Fiery Path | Badge 3 | 14-16 | Numel, Koffing, Numel, Machop, Torkoal, Slugma, Koffing, Machop, Torkoal, Torkoal, Grimer, Grimer | none | none | none |
| Jagged Pass | Badge 3 | 20-22 | Numel, Numel, Machop, Numel, Spoink, Machop, Spoink, Machop, Numel, Spoink, Numel, Spoink | none | none | none |
| Meteor Falls 1F 1R | Badge 3 | 14-20 | Zubat, Zubat, Zubat, Zubat, Zubat, Solrock, Solrock, Solrock, Zubat, Zubat, Zubat, Zubat | Zubat, Zubat, Solrock, Solrock, Solrock | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| New Mauville Entrance | Badge 3 | 22-26 | Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite | none | none | none |
| New Mauville Inside | Badge 3 | 22-26 | Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite, Voltorb, Magnemite, Electrode, Magneton | none | none | none |
| Mirage Tower 1F | Badge 4 | 20-24 | Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch | none | none | none |
| Mirage Tower 2F | Badge 4 | 20-24 | Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch | none | none | none |
| Mirage Tower 3F | Badge 4 | 20-24 | Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch | none | none | none |
| Mirage Tower 4F | Badge 4 | 20-24 | Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch, Sandshrew, Trapinch | none | none | none |
| Route 105 | Badge 5 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 107 | Badge 5 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 108 | Badge 5 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 118 | Badge 5 | 24-27 | Zigzagoon, Electrike, Zigzagoon, Electrike, Linoone, Manectric, Wingull, Wingull, Wingull, Wingull, Wingull, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Carvanha / Sharpedo, Carvanha, Carvanha, Carvanha, Carvanha | none |
| Route 119 | Badge 5 | 24-27 | Zigzagoon, Linoone, Zigzagoon, Oddish, Linoone, Oddish, Oddish, Oddish, Tropius, Tropius, Tropius, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Carvanha / Carvanha, Carvanha, Carvanha, Carvanha, Carvanha | none |
| Route 120 | Badge 5 | 25-27 | Poochyena, Mightyena, Mightyena, Oddish, Marill, Oddish, Oddish, Marill, Absol, Absol, Kecleon, Seedot | Marill, Marill, Marill, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| Abandoned Ship Rooms B1F | Badge 5 | 5-35 | none | Tentacool, Tentacool, Tentacool, Tentacool, Tentacruel | Magikarp, Tentacool / Magikarp, Tentacool, Tentacool / Tentacool, Tentacool, Tentacruel, Tentacruel, Tentacruel | none |
| Route 121 | Badge 6 | 25-28 | Poochyena, Shuppet, Mightyena, Shuppet, Mightyena, Oddish, Oddish, Gloom, Wingull, Wingull, Wingull, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 122 | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 123 | Badge 6 | 25-28 | Poochyena, Shuppet, Mightyena, Shuppet, Mightyena, Oddish, Oddish, Gloom, Wingull, Wingull, Wingull, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 124 | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 125 | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 126 | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 127 | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 128 | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Wailmer, Wailmer | none |
| Lilycove City | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Staryu, Wailmer, Wailmer | none |
| Magma Hideout 1F | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 2F 1R | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 2F 2R | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 2F 3R | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 3F 1R | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 3F 2R | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 3F 3R | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Magma Hideout 4F | Badge 6 | 27-33 | Geodude, Torkoal, Geodude, Torkoal, Geodude, Geodude, Geodude, Graveler, Graveler, Graveler, Graveler, Graveler | none | none | none |
| Mossdeep City | Badge 6 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Mt. Pyre 1F | Badge 6 | 22-29 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet | none | none | none |
| Mt. Pyre 2F | Badge 6 | 22-29 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet | none | none | none |
| Mt. Pyre 3F | Badge 6 | 22-29 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet | none | none | none |
| Mt. Pyre 4F | Badge 6 | 22-29 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Duskull, Duskull, Duskull, Duskull | none | none | none |
| Mt. Pyre 5F | Badge 6 | 22-29 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Duskull, Duskull, Duskull, Duskull | none | none | none |
| Mt. Pyre 6F | Badge 6 | 22-29 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Duskull, Duskull, Duskull, Duskull | none | none | none |
| Mt. Pyre Exterior | Badge 6 | 25-29 | Shuppet, Shuppet, Shuppet, Shuppet, Vulpix, Vulpix, Vulpix, Vulpix, Wingull, Wingull, Wingull, Wingull | none | none | none |
| Mt. Pyre Summit | Badge 6 | 24-30 | Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Shuppet, Duskull, Duskull, Duskull, Chimecho, Chimecho | none | none | none |
| Safari Zone North | Badge 6 | 27-31 | Phanpy, Oddish, Phanpy, Oddish, Natu, Gloom, Gloom, Natu, Xatu, Heracross, Xatu, Heracross | none | none | Geodude, Geodude, Geodude, Geodude, Geodude |
| Safari Zone Northwest | Badge 6 | 27-31 | Rhyhorn, Oddish, Rhyhorn, Oddish, Doduo, Gloom, Gloom, Doduo, Dodrio, Pinsir, Dodrio, Pinsir | Psyduck, Psyduck, Psyduck, Golduck, Golduck | Magikarp, Goldeen / Magikarp, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Safari Zone South | Badge 6 | 25-29 | Oddish, Oddish, Girafarig, Girafarig, Natu, Doduo, Gloom, Wobbuffet, Pikachu, Wobbuffet, Pikachu, Wobbuffet | none | none | none |
| Safari Zone Southwest | Badge 6 | 25-29 | Oddish, Oddish, Girafarig, Girafarig, Natu, Doduo, Gloom, Wobbuffet, Pikachu, Wobbuffet, Pikachu, Wobbuffet | Psyduck, Psyduck, Psyduck, Psyduck, Psyduck | Magikarp, Goldeen / Magikarp, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Shoal Cave Low Tide Entrance Room | Badge 6 | 26-32 | Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Golbat, Spheal, Golbat, Spheal | Tentacool, Zubat, Spheal, Spheal, Spheal | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Ice Room | Badge 6 | 26-32 | Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Snorunt, Spheal, Golbat, Snorunt, Golbat, Snorunt | none | none | none |
| Shoal Cave Low Tide Inner Room | Badge 6 | 26-32 | Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Golbat, Spheal, Golbat, Spheal | Tentacool, Zubat, Spheal, Spheal, Spheal | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Lower Room | Badge 6 | 26-32 | Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Golbat, Spheal, Golbat, Spheal | none | none | none |
| Shoal Cave Low Tide Stairs Room | Badge 6 | 26-32 | Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Zubat, Spheal, Golbat, Spheal, Golbat, Spheal | none | none | none |
| Route 129 | Badge 7 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Wailord | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 130 | Badge 7 | 5-50 | Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 131 | Badge 7 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 132 | Badge 7 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 133 | Badge 7 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 134 | Badge 7 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Abandoned Ship Hidden Floor Corridors | Badge 7 | 5-35 | none | Tentacool, Tentacool, Tentacool, Tentacool, Tentacruel | Magikarp, Tentacool / Magikarp, Tentacool, Tentacool / Tentacool, Tentacool, Tentacruel, Tentacruel, Tentacruel | none |
| Cave Of Origin 1F | Badge 7 | 30-36 | Zubat, Zubat, Zubat, Sableye, Sableye, Sableye, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Cave Of Origin Entrance | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Pacifidlog Town | Badge 7 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Entrance | Badge 7 | 5-35 | none | Tentacool, Zubat, Zubat, Golbat, Golbat | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room1 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Seafloor Cavern Room2 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Seafloor Cavern Room3 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Seafloor Cavern Room4 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Seafloor Cavern Room5 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Seafloor Cavern Room6 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | Tentacool, Zubat, Zubat, Golbat, Golbat | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room7 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | Tentacool, Zubat, Zubat, Golbat, Golbat | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room8 | Badge 7 | 28-36 | Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Zubat, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Sootopolis City | Badge 7 | 5-35 | none | Magikarp, Magikarp, Magikarp, Magikarp, Magikarp | Magikarp, Tentacool / Magikarp, Magikarp, Magikarp / Magikarp, Magikarp, Gyarados, Gyarados, Gyarados | none |
| Underwater Route 124 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Clamperl, Relicanth, Relicanth | none | none |
| Underwater Route 126 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Clamperl, Relicanth, Relicanth | none | none |
| Meteor Falls 1F 2R | Badge 8 | 33-40 | Golbat, Golbat, Golbat, Solrock, Solrock, Solrock, Golbat, Solrock, Golbat, Golbat, Golbat, Golbat | Golbat, Golbat, Solrock, Solrock, Solrock | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 1R | Badge 8 | 33-40 | Golbat, Golbat, Golbat, Solrock, Solrock, Solrock, Golbat, Solrock, Golbat, Golbat, Golbat, Golbat | Golbat, Golbat, Solrock, Solrock, Solrock | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 2R | Badge 8 | 25-40 | Golbat, Golbat, Bagon, Solrock, Bagon, Solrock, Bagon, Solrock, Golbat, Golbat, Golbat, Golbat | Golbat, Golbat, Solrock, Solrock, Solrock | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Ever Grande City | Badge 8 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Wailmer, Wailmer | none |
| Sky Pillar 1F | Badge 8 | 33-38 | Sableye, Golbat, Golbat, Sableye, Claydol, Banette, Banette, Claydol, Claydol, Claydol, Claydol, Claydol | none | none | none |
| Sky Pillar 3F | Badge 8 | 33-38 | Sableye, Golbat, Golbat, Sableye, Claydol, Banette, Banette, Claydol, Claydol, Claydol, Claydol, Claydol | none | none | none |
| Sky Pillar 5F | Badge 8 | 33-39 | Sableye, Golbat, Golbat, Sableye, Claydol, Banette, Banette, Claydol, Claydol, Altaria, Altaria, Altaria | none | none | none |
| Victory Road 1F | Badge 8 | 36-40 | Golbat, Hariyama, Lairon, Loudred, Zubat, Makuhita, Golbat, Hariyama, Aron, Whismur, Aron, Whismur | none | none | none |
| Victory Road B1F | Badge 8 | 38-42 | Golbat, Hariyama, Lairon, Lairon, Golbat, Hariyama, Golbat, Hariyama, Lairon, Mawile, Lairon, Mawile | none | none | Graveler, Geodude, Graveler, Graveler, Graveler |
| Victory Road B2F | Badge 8 | 40-44 | Golbat, Sableye, Lairon, Lairon, Golbat, Sableye, Golbat, Sableye, Lairon, Mawile, Lairon, Mawile | Golbat, Golbat, Golbat, Golbat, Golbat | Magikarp, Goldeen / Magikarp, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Altering Cave | Post-game | 6-16 | Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle | none | none | none |
| Artisan Cave 1F | Post-game | 40-50 | Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle | none | none | none |
| Artisan Cave B1F | Post-game | 40-50 | Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle, Smeargle | none | none | none |
| Desert Underpass | Post-game | 35-45 | Ditto, Whismur, Ditto, Loudred, Ditto, Whismur, Loudred, Ditto, Whismur, Ditto, Loudred, Ditto | none | none | none |
| Meteor Falls Stevens Cave | Post-game | 33-40 | Golbat, Golbat, Golbat, Solrock, Solrock, Solrock, Golbat, Solrock, Golbat, Golbat, Golbat, Golbat | none | none | none |
| Safari Zone Northeast | Post-game | 33-40 | Aipom, Teddiursa, Aipom, Teddiursa, Sunkern, Ledyba, Hoothoot, Pineco, Houndour, Miltank, Houndour, Miltank | none | none | Shuckle, Shuckle, Shuckle, Shuckle, Shuckle |
| Safari Zone Southeast | Post-game | 33-40 | Sunkern, Mareep, Sunkern, Mareep, Aipom, Spinarak, Hoothoot, Snubbull, Stantler, Gligar, Stantler, Gligar | Wooper, Marill, Marill, Marill, Quagsire | Magikarp, Goldeen / Magikarp, Goldeen, Remoraid / Goldeen, Remoraid, Remoraid, Remoraid, Octillery | none |
