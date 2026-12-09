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
| Route 101 | Start | 2-3 | Wurmple, Poochyena, Smoliv, Combee, Patrat, Milcery, Charmander, Minccino, Zigzagoon, Jigglypuff, Helioptile, Riolu | none | none | none |
| Route 102 | Start | 3-4 | Scatterbug, Wurmple, Nidoran♀, Skitty, Lotad, Cottonee, Zigzagoon, Bulbasaur, Helioptile, Ralts, Paras, Seedot | Marill, Surskit, Frogadier, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Corphish / Corphish, Palpitoad, Corphish, Floatzel, Corphish | none |
| Route 103 | Start | 2-4 | Lechonk, Hoppip, Starly, Cherubi, Wingull, Fomantis, Squirtle, Blitzle, Morelull, Cottonee, Smoliv, Jigglypuff | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Surskit, Tentacool / Finneon, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Swanna, Wailmer | none |
| Route 104 | Start | 3-5 | Poochyena, Wurmple, Nidoran♂, Meowth, Petilil, Yamper, Taillow, Totodile, Pidgey, Wattrel, Slakoth, Hoothoot | Psyduck, Wingull, Wingull, Veluza, Pelipper | Mareanie, Magikarp / Frillish, Magikarp, Magikarp / Bibarel, Binacle, Magikarp, Kingler, Magikarp | none |
| Petalburg City | Start | 5-35 | none | Lombre, Marill, Marill, Marill, Marill | Wishiwashi, Goldeen / Panpour, Goldeen, Corphish / Corphish, Corphish, Corphish, Corphish, Corphish | none |
| Petalburg Woods | Start | 5-6 | Seedot, Wurmple, Shroomish, Impidimp, Silcoon, Cascoon, Paras, Foongus, Taillow, Slakoth, Snubbull, Morelull | none | none | none |
| Route 106 | Badge 1 | 5-35 | none | Remoraid, Wingull, Wingull, Pelipper, Pelipper | Shellder, Tentacool / Frillish, Tentacool, Wailmer / Wimpod, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 116 | Badge 1 | 6-8 | Joltik, Whismur, Nincada, Abra, Sizzlipede, Taillow, Chikorita, Cyndaquil, Togetic, Minun, Skitty, Pachirisu | none | none | none |
| Dewford Town | Badge 1 | 5-35 | none | Slowpoke, Wingull, Wingull, Pelipper, Pelipper | Feebas, Tentacool / Corphish, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Granite Cave 1F | Badge 1 | 6-10 | Zubat, Makuhita, Deino, Gible, Croagunk, Abra, Tyrunt, Mienfoo, Geodude, Maschiff, Mawile, Nosepass | none | none | none |
| Granite Cave B1F | Badge 1 | 9-11 | Applin, Aron, Timburr, Deino, Varoom, Sandile, Makuhita, Pancham, Sableye, Crabrawler, Murkrow, Archen | none | none | none |
| Granite Cave B2F | Badge 1 | 10-12 | Dreepy, Larvitar, Dratini, Bagon, Bronzor, Abra, Scraggy, Crabrawler, Toedscool, Hippopotas, Roselia, Beedrill | none | none | Golett, Nosepass, Cranidos, Cufant, Mudbray |
| Granite Cave Stevens Room | Badge 1 | 6-10 | Gible, Croagunk, Trubbish, Clobbopus, Klink, Abra, Pancham, Rockruff, Aron, Dreepy, Vullaby, Amaura | none | none | none |
| Rusturf Tunnel | Badge 1 | 5-8 | Whismur, Sandile, Axew, Croagunk, Varoom, Larvitar, Glimmet, Mienfoo, Koffing, Stufful, Onix, Tyrunt | none | none | none |
| Route 109 | Badge 2 | 5-35 | none | Clauncher, Wingull, Wingull, Pelipper, Pelipper | Slowpoke, Mudkip / Shellos, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 110 | Badge 2 | 12-13 | Glameow, Electrike, Gulpin, Flabébé, Minun, Oddish, Treecko, Torchic, Porygon, Farfetch’d, Plusle, Togetic | Tirtouga, Wingull, Wingull, Pelipper, Pelipper | Panpour, Tentacool / Binacle, Tentacool, Wailmer / Araquanid, Alomomola, Wailmer, Wailmer, Wailmer | none |
| Route 117 | Badge 2 | 13-14 | Poochyena, Clefairy, Buneary, Pansage, Marill, Spritzee, Illumise, Lickitung, Deerling, Spinda, Volbeat, Seedot | Marill, Marill, Marill, Marill, Goldeen | Skrelp, Goldeen / Chewtle, Goldeen, Corphish / Corphish, Tatsugiri, Corphish, Corphish, Corphish | none |
| Slateport City | Badge 2 | 5-35 | none | Shellder, Wingull, Wingull, Pelipper, Pelipper | Slowpoke, Tentacool / Poliwag, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 111 | Badge 3 | 19-22 | Sandshrew, Trapinch, Karrablast, Shelmet, Baltoy, Rellor, Kricketune, Spidops, Pinsir, Cacnea, Lunatone, Ninjask | Bibarel, Marill, Wugtrio, Marill, Goldeen | Buizel, Goldeen / Tympole, Goldeen, Barboach / Barboach, Bruxish, Barboach, Barboach, Barboach | Hippopotas, Anorith, Shuckle, Durant, Stonjourner |
| Route 112 | Badge 3 | 14-16 | Numel, Delibird, Marill, Amaura, Archen, Cubone, Trumbeak, Rufflet, Eiscue, Minior, Tropius, Hawlucha | none | none | none |
| Route 113 | Badge 3 | 14-16 | Spinda, Tandemaus, Slugma, Litleo, Eevee, Houndour, Furret, Dunsparce, Furfrou, Skarmory, Zangoose, Stantler | none | none | none |
| Route 114 | Badge 3 | 15-18 | Swablu, Lotad, Rufflet, Helioptile, Yanma, Lombre, Prinplup, Servine, Seviper, Tangela, Kangaskhan, Nuzleaf | Quagsire, Marill, Marill, Marill, Goldeen | Krabby, Goldeen / Tirtouga, Goldeen, Barboach / Arrokuda, Cramorant, Barboach, Barboach, Barboach | Dwebble, Anorith, Togedemaru, Carbink, Skarmory |
| Route 115 | Badge 3 | 23-26 | Swablu, Taillow, Growlithe, Swirlix, Pidgeotto, Swellow, Jigglypuff, Dewott, Grotle, Eldegoss, Ribombee, Greedent | Skrelp, Wingull, Wingull, Pelipper, Pelipper | Poliwag, Tentacool / Panpour, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Fiery Path | Badge 3 | 14-16 | Numel, Koffing, Pansear, Machop, Torkoal, Slugma, Ponyta, Heatmor, Vulpix, Growlithe, Grimer, Magmar | none | none | none |
| Jagged Pass | Badge 3 | 20-22 | Numel, Litwick, Machop, Delibird, Spoink, Fletchinder, Pignite, Monferno, Hawlucha, Flamigo, Oricorio, Tropius | none | none | none |
| Meteor Falls 1F 1R | Badge 3 | 14-20 | Elgyem, Munna, Stufful, Toedscool, Hippopotas, Solrock, Minior, Bronzor, Lunatone, Espurr, Seviper, Hitmonlee | Frillish, Zubat, Solrock, Solrock, Solrock | Ducklett, Goldeen / Luvdisc, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| New Mauville Entrance | Badge 3 | 22-26 | Voltorb, Magnemite, Flaaffy, Cufant, Joltik, Ferroseed, Plusle, Pachirisu, Electabuzz, Pincurchin, Klefki, Stunfisk | none | none | none |
| New Mauville Inside | Badge 3 | 22-26 | Voltorb, Magnemite, Tynamo, Tadbulb, Pawmo, Luxio, Pincurchin, Togedemaru, Dedenne, Electabuzz, Electrode, Magneton | none | none | none |
| Mirage Tower 1F | Badge 4 | 20-24 | Sandshrew, Trapinch, Anorith, Dwebble, Kricketune, Karrablast, Illumise, Wormadam, Ninjask, Vespiquen, Pinsir, Trapinch | none | none | none |
| Mirage Tower 2F | Badge 4 | 20-24 | Dwebble, Phanpy, Charjabug, Spidops, Shelmet, Sizzlipede, Volbeat, Illumise, Pinsir, Ledian, Vespiquen, Trapinch | none | none | none |
| Mirage Tower 3F | Badge 4 | 20-24 | Sandshrew, Trapinch, Phanpy, Cutiefly, Goomy, Lileep, Spidops, Charjabug, Yanma, Kricketune, Sandshrew, Trapinch | none | none | none |
| Mirage Tower 4F | Badge 4 | 20-24 | Sandshrew, Trapinch, Cranidos, Larvesta, Wormadam, Paras, Butterfree, Scyther, Swadloon, Rellor, Sandshrew, Trapinch | none | none | none |
| Route 105 | Badge 5 | 5-35 | none | Seel, Wingull, Qwilfish, Pelipper, Pelipper | Clauncher, Tentacool / Finizen, Tentacool, Wailmer / Ducklett, Mareanie, Wailmer, Barraskewda, Wailmer | none |
| Route 107 | Badge 5 | 5-35 | none | Dewpider, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 108 | Badge 5 | 5-35 | none | Buizel, Wingull, Wingull, Pelipper, Pelipper | Staryu, Tentacool / Finneon, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 118 | Badge 5 | 24-27 | Zigzagoon, Electrike, Farfetch’d, Shiinotic, Linoone, Manectric, Quilladin, Braixen, Oricorio, Tauros, Miltank, Kecleon | Krabby, Wingull, Wingull, Drednaw, Pelipper | Omanyte, Tentacool / Slowpoke, Tentacool, Carvanha / Veluza, Feebas, Carvanha, Carvanha, Carvanha | none |
| Route 119 | Badge 5 | 24-27 | Zigzagoon, Linoone, Luxio, Weepinbell, Beedrill, Ariados, Volbeat, Dedenne, Tropius, Ribombee, Boltund, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Tirtouga, Tentacool / Finizen, Tentacool, Carvanha / Carvanha, Carvanha, Carvanha, Carvanha, Carvanha | none |
| Route 120 | Badge 5 | 25-27 | Deerling, Trumbeak, Yanma, Oddish, Butterfree, Ledian, Greedent, Kecleon, Absol, Comfey, Bouffalant, Seedot | Lombre, Marill, Marill, Marill, Goldeen | Frillish, Goldeen / Pyukumuku, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| Abandoned Ship Rooms B1F | Badge 5 | 5-35 | none | Poliwag, Tentacool, Tentacool, Mantine, Tentacruel | Omanyte, Tentacool / Kabuto, Tentacool, Tentacool / Arctovish, Wishiwashi, Tentacruel, Tentacruel, Tentacruel | none |
| Route 121 | Badge 6 | 25-28 | Skiploom, Farfetch’d, Chatot, Charjabug, Butterfree, Swadloon, Dartrix, Rotom, Scyther, Dachsbun, Zebstrika, Kecleon | Veluza, Wingull, Wingull, Pelipper, Pelipper | Finneon, Tentacool / Binacle, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 122 | Badge 6 | 5-35 | none | Surskit, Wingull, Wingull, Pelipper, Pelipper | Seel, Tentacool / Ducklett, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 123 | Badge 6 | 25-28 | Poochyena, Larvesta, Mightyena, Emolga, Wormadam, Oddish, Torracat, Gloom, Oranguru, Dubwool, Jumpluff, Kecleon | Mareanie, Wingull, Wingull, Pelipper, Pelipper | Clauncher, Tentacool / Tympole, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 124 | Badge 6 | 5-35 | none | Shellder, Wingull, Wingull, Pelipper, Pelipper | Kabuto, Tentacool / Arrokuda, Tentacool, Wailmer / Drednaw, Dracovish, Wailmer, Wailmer, Wailmer | none |
| Route 125 | Badge 6 | 5-35 | none | Feebas, Wingull, Wingull, Pelipper, Pelipper | Shellder, Tentacool / Mantine, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 126 | Badge 6 | 5-35 | none | Relicanth, Wingull, Wingull, Pelipper, Pelipper | Qwilfish, Tentacool / Wimpod, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 127 | Badge 6 | 5-35 | none | Chewtle, Wingull, Wingull, Pelipper, Pelipper | Remoraid, Tentacool / Basculin, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 128 | Badge 6 | 5-35 | none | Arrokuda, Wingull, Wingull, Pelipper, Pelipper | Omanyte, Tentacool / Alomomola, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Wailmer, Wailmer | none |
| Lilycove City | Badge 6 | 5-35 | none | Krabby, Wingull, Wingull, Pelipper, Pelipper | Surskit, Tentacool / Psyduck, Tentacool, Wailmer / Wailmer, Wailmer, Staryu, Wailmer, Wailmer | none |
| Magma Hideout 1F | Badge 6 | 27-33 | Charcadet, Shieldon, Carkol, Ponyta, Turtonator, Larvesta, Raboot, Primeape, Heatmor, Litwick, Absol, Salazzle | none | none | none |
| Magma Hideout 2F 1R | Badge 6 | 27-33 | Darumaka, Carkol, Growlithe, Pupitar, Salandit, Shelgon, Magmar, Throh, Heatmor, Axew, Primeape, Breloom | none | none | none |
| Magma Hideout 2F 2R | Badge 6 | 27-33 | Salandit, Torkoal, Marowak, Houndoom, Magmar, Fletchinder, Sawk, Swalot, Turtonator, Charcadet, Heatmor, Thievul | none | none | none |
| Magma Hideout 2F 3R | Badge 6 | 27-33 | Whirlipede, Torkoal, Carkol, Nidorina, Nidorino, Klink, Diggersby, Dragonair, Noibat, Golett, Graveler, Graveler | none | none | none |
| Magma Hideout 3F 1R | Badge 6 | 27-33 | Rhyhorn, Salandit, Pansear, Darumaka, Shuckle, Klefki, Falinks, Stonjourner, Cyclizar, Bastiodon, Graveler, Graveler | none | none | none |
| Magma Hideout 3F 2R | Badge 6 | 27-33 | Geodude, Torkoal, Clobbopus, Falinks, Stonjourner, Stunfisk, Marowak, Graveler, Magmar, Pansear, Graveler, Graveler | none | none | none |
| Magma Hideout 3F 3R | Badge 6 | 27-33 | Nidorina, Nidorino, Litleo, Oricorio, Golett, Primeape, Klawf, Liepard, Silicobra, Clobbopus, Graveler, Graveler | none | none | none |
| Magma Hideout 4F | Badge 6 | 27-33 | Pawniard, Litleo, Ponyta, Sudowoodo, Vullaby, Turtonator, Klefki, Oricorio, Carbink, Darumaka, Graveler, Graveler | none | none | none |
| Mossdeep City | Badge 6 | 5-35 | none | Remoraid, Wingull, Wingull, Pelipper, Pelipper | Chinchou, Tentacool / Horsea, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Mt. Pyre 1F | Badge 6 | 22-29 | Shuppet, Phantump, Murkrow, Jynx, Mr. Mime, Espurr, Mimikyu, Oranguru, Spiritomb, Bombirdier, Houndoom, Sigilyph | none | none | none |
| Mt. Pyre 2F | Badge 6 | 22-29 | Pumpkaboo, Bramblin, Spiritomb, Drifloon, Misdreavus, Morpeko, Jynx, Mr. Mime, Mimikyu, Oranguru, Bombirdier, Indeedee | none | none | none |
| Mt. Pyre 3F | Badge 6 | 22-29 | Shuppet, Gimmighoul, Rotom, Maschiff, Unown, Elgyem, Mr. Mime, Spiritomb, Hypno, Mimikyu, Drifblim, Jynx | none | none | none |
| Mt. Pyre 4F | Badge 6 | 22-29 | Sinistea, Vullaby, Pumpkaboo, Dottler, Liepard, Spoink, Misdreavus, Girafarig, Duskull, Hypno, Spiritomb, Mr. Mime | none | none | none |
| Mt. Pyre 5F | Badge 6 | 22-29 | Yamask, Poltchageist, Zorua, Lokix, Exeggcute, Drowzee, Liepard, Chimecho, Duskull, Indeedee, Oranguru, Mimikyu | none | none | none |
| Mt. Pyre 6F | Badge 6 | 22-29 | Unown, Inkay, Honedge, Thievul, Woobat, Sandygast, Rotom, Morpeko, Duskull, Dhelmise, Xatu, Hypno | none | none | none |
| Mt. Pyre Exterior | Badge 6 | 25-29 | Shuppet, Vullaby, Gligar, Meditite, Vulpix, Archen, Sneasel, Jynx, Hawlucha, Scyther, Flamigo, Donphan | none | none | none |
| Mt. Pyre Summit | Badge 6 | 24-30 | Sandygast, Rhyhorn, Archen, Boldore, Murkrow, Mudbray, Hitmonlee, Duskull, Sigilyph, Houndstone, Chimecho, Shuckle | none | none | none |
| Safari Zone North | Badge 6 | 27-31 | Phanpy, Capsakid, Dunsparce, Gumshoos, Natu, Raticate, Audino, Chansey, Xatu, Heracross, Ursaring, Furfrou | none | none | Geodude, Mudbray, Stunfisk, Drilbur, Durant |
| Safari Zone Northwest | Badge 6 | 27-31 | Rhyhorn, Oddish, Swadloon, Porygon, Doduo, Gloom, Zangoose, Maractus, Dodrio, Pinsir, Kangaskhan, Tauros | Psyduck, Psyduck, Psyduck, Golduck, Golduck | Binacle, Goldeen / Staryu, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Safari Zone South | Badge 6 | 25-29 | Exeggcute, Herdier, Girafarig, Roselia, Natu, Doduo, Thwackey, Wobbuffet, Pikachu, Bouffalant, Tauros, Dubwool | none | none | none |
| Safari Zone Southwest | Badge 6 | 25-29 | Skiddo, Steenee, Girafarig, Lickitung, Natu, Doduo, Carnivine, Wobbuffet, Pikachu, Kangaskhan, Oinkologne, Komala | Psyduck, Psyduck, Brionne, Psyduck, Psyduck | Finizen, Goldeen / Tirtouga, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Shoal Cave Low Tide Entrance Room | Badge 6 | 26-32 | Naclstack, Spheal, Beedrill, Mudbray, Axew, Tinkatuff, Arbok, Thievul, Toxtricity, Bewear, Swalot, Forretress | Clauncher, Zubat, Spheal, Spheal, Spheal | Arctovish, Tentacool / Seel, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Ice Room | Badge 6 | 26-32 | Cetoddle, Spheal, Silicobra, Swalot, Machoke, Gurdurr, Snorunt, Absol, Arctozolt, Lycanroc, Throh, Sawk | none | none | none |
| Shoal Cave Low Tide Inner Room | Badge 6 | 26-32 | Cubchoo, Snom, Trubbish, Drilbur, Weepinbell, Boldore, Lokix, Klawf, Drampa, Vanillite, Arctozolt, Eiscue | Buizel, Zubat, Spheal, Arctovish, Spheal | Mareanie, Tentacool / Finneon, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Dewgong, Wailmer | none |
| Shoal Cave Low Tide Lower Room | Badge 6 | 26-32 | Snover, Spheal, Boldore, Amaura, Frigibax, Skorupi, Arctozolt, Venomoth, Passimian, Eiscue, Cacturne, Falinks | none | none | none |
| Shoal Cave Low Tide Stairs Room | Badge 6 | 26-32 | Amaura, Spheal, Sneasel, Snorunt, Snover, Cetoddle, Arbok, Eiscue, Druddigon, Arctozolt, Grafaiai, Orthworm | none | none | none |
| Route 129 | Badge 7 | 5-35 | none | Tentacool, Wingull, Basculin, Pelipper, Wailord | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Bibarel, Wailmer, Wailmer | none |
| Route 130 | Badge 7 | 5-50 | Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut | Bruxish, Wingull, Alomomola, Pelipper, Pelipper | Kabuto, Tentacool / Cramorant, Tentacool, Wailmer / Sharpedo, Wailmer, Pyukumuku, Wailmer, Wailmer | none |
| Route 131 | Badge 7 | 5-35 | none | Tatsugiri, Wingull, Bruxish, Pelipper, Pelipper | Corsola, Tentacool / Veluza, Tentacool, Wailmer / Palpitoad, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 132 | Badge 7 | 5-35 | none | Dewpider, Wingull, Cramorant, Pelipper, Pelipper | Shellos, Tentacool / Dracovish, Tentacool, Wailmer / Poliwhirl, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 133 | Badge 7 | 5-35 | none | Arctovish, Wingull, Wingull, Pelipper, Pelipper | Clamperl, Tentacool / Wooper, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 134 | Badge 7 | 5-35 | none | Wiglett, Wingull, Wingull, Pelipper, Pelipper | Skrelp, Tentacool / Wishiwashi, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Abandoned Ship Hidden Floor Corridors | Badge 7 | 5-35 | none | Feebas, Tentacool, Tentacool, Tentacool, Tentacruel | Panpour, Tentacool / Wimpod, Tentacool, Tentacool / Tentacool, Tentacool, Tentacruel, Tentacruel, Tentacruel | none |
| Cave Of Origin 1F | Badge 7 | 30-36 | Dugtrio, Weepinbell, Roselia, Sableye, Forretress, Skarmory, Grafaiai, Skuntank, Pawmo, Applin, Turtonator, Drampa | none | none | none |
| Cave Of Origin Entrance | Badge 7 | 28-36 | Pawmo, Tyrunt, Sudowoodo, Breloom, Crabrawler, Ariados, Hitmonlee, Forretress, Trubbish, Grimer, Druddigon, Crustle | none | none | none |
| Pacifidlog Town | Badge 7 | 5-35 | none | Shellos, Wingull, Wingull, Pelipper, Pelipper | Mantine, Tentacool / Skrelp, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Entrance | Badge 7 | 5-35 | none | Clamperl, Zubat, Gastrodon, Golbat, Golbat | Staryu, Tentacool / Chinchou, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room1 | Badge 7 | 28-36 | Zubat, Tyrunt, Haunter, Dragonair, Roselia, Beedrill, Throh, Cyclizar, Golbat, Heracross, Bastiodon, Skuntank | none | none | none |
| Seafloor Cavern Room2 | Badge 7 | 28-36 | Onix, Glimmet, Gurdurr, Sudowoodo, Diggersby, Haunter, Sawk, Piloswine, Mabosstiff, Cyclizar, Dracozolt, Toxtricity | none | none | none |
| Seafloor Cavern Room3 | Badge 7 | 28-36 | Scraggy, Pawniard, Murkrow, Dugtrio, Shieldon, Glimmet, Falinks, Toxtricity, Passimian, Lycanroc, Mabosstiff, Cyclizar | none | none | none |
| Seafloor Cavern Room4 | Badge 7 | 28-36 | Lileep, Nosepass, Gabite, Morgrem, Scraggy, Whirlipede, Breloom, Seviper, Dracozolt, Druddigon, Heracross, Carbink | none | none | none |
| Seafloor Cavern Room5 | Badge 7 | 28-36 | Stunky, Haunter, Mawile, Naclstack, Pawniard, Arbok, Stunfisk, Doublade, Scolipede, Drampa, Bewear, Copperajah | none | none | none |
| Seafloor Cavern Room6 | Badge 7 | 28-36 | Onix, Lileep, Venomoth, Dugtrio, Nosepass, Cranidos, Klefki, Dracozolt, Grafaiai, Orthworm, Passimian, Weezing | Wishiwashi, Zubat, Zubat, Dracovish, Golbat | Tatsugiri, Tentacool / Omanyte, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room7 | Badge 7 | 28-36 | Tinkatuff, Deino, Mienfoo, Klawf, Pancham, Primeape, Stonjourner, Magneton, Cacturne, Doublade, Rampardos, Altaria | Kabuto, Zubat, Tatsugiri, Golbat, Golbat | Dracovish, Tentacool / Corsola, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room8 | Badge 7 | 28-36 | Tinkatuff, Varoom, Hitmonlee, Seviper, Stunky, Koffing, Orthworm, Thievul, Morgrem, Naclstack, Lycanroc, Scolipede | none | none | none |
| Sootopolis City | Badge 7 | 5-35 | none | Finizen, Magikarp, Magikarp, Magikarp, Magikarp | Luvdisc, Tentacool / Relicanth, Magikarp, Magikarp / Magikarp, Magikarp, Gyarados, Gyarados, Gyarados | none |
| Underwater Route 124 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Araquanid, Relicanth, Relicanth | none | none |
| Underwater Route 126 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Drizzile, Relicanth, Relicanth | none | none |
| Meteor Falls 1F 2R | Badge 8 | 33-40 | Hattrem, Metang, Morpeko, Hakamo-o, Absol, Medicham, Malamar, Bronzong, Espathra, Ferrothorn, Toxicroak, Drapion | Wugtrio, Golbat, Solrock, Solrock, Solrock | Alomomola, Goldeen / Qwilfish, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 1R | Badge 8 | 33-40 | Lunatone, Hakamo-o, Metang, Solrock, Throh, Sawk, Espathra, Corviknight, Grumpig, Drapion, Malamar, Scrafty | Quagsire, Golbat, Solrock, Solrock, Solrock | Bruxish, Goldeen / Basculin, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 2R | Badge 8 | 25-40 | Metang, Onix, Bagon, Solrock, Minior, Medicham, Crocalor, Muk, Orbeetle, Drapion, Bronzong, Revavroom | Wugtrio, Golbat, Solrock, Solrock, Solrock | Pyukumuku, Goldeen / Cramorant, Goldeen, Barboach / Barboach, Barboach, Whiscash, Golisopod, Whiscash | none |
| Ever Grande City | Badge 8 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Qwilfish, Tentacool / Mantine, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Lapras, Wailmer | none |
| Sky Pillar 1F | Badge 8 | 33-38 | Sableye, Squawkabilly, Emolga, Ninjask, Claydol, Tropius, Unfezant, Talonflame, Staraptor, Drifblim, Grumpig, Orbeetle | none | none | none |
| Sky Pillar 3F | Badge 8 | 33-38 | Gothorita, Sigilyph, Squawkabilly, Chatot, Claydol, Vespiquen, Drifblim, Orbeetle, Unfezant, Kilowattrel, Scyther, Talonflame | none | none | none |
| Sky Pillar 5F | Badge 8 | 33-39 | Sableye, Woobat, Duosion, Togetic, Claydol, Banette, Kilowattrel, Sigilyph, Unfezant, Altaria, Corviknight, Staraptor | none | none | none |
| Victory Road 1F | Badge 8 | 36-40 | Golbat, Hariyama, Lairon, Loudred, Zubat, Makuhita, Floragato, Aerodactyl, Aron, Whismur, Staraptor, Toucannon | none | none | none |
| Victory Road B1F | Badge 8 | 38-42 | Vanillish, Hariyama, Fearow, Arctibax, Piloswine, Skarmory, Cryogonal, Bombirdier, Corviknight, Mawile, Beartic, Pidgeot | none | none | Graveler, Geodude, Copperajah, Duraludon, Magneton |
| Victory Road B2F | Badge 8 | 40-44 | Arctibax, Gligar, Lairon, Fearow, Bombirdier, Corviknight, Flamigo, Avalugg, Snorlax, Mawile, Glalie, Beartic | Bibarel, Golbat, Quaxwell, Golbat, Golbat | Basculin, Goldeen / Pyukumuku, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Altering Cave | Post-game | 6-16 | Sneasel, Togedemaru, Passimian, Hawlucha, Carbink, Flamigo, Dracozolt, Toxtricity, Zorua, Dreepy, Zubat, Zubat | none | none | none |
| Artisan Cave 1F | Post-game | 40-50 | Smeargle, Piloswine, Durant, Druddigon, Drampa, Grafaiai, Excadrill, Krookodile, Noivern, Sliggoo, Cradily, Ferrothorn | none | none | none |
| Artisan Cave B1F | Post-game | 40-50 | Smeargle, Hakamo-o, Sliggoo, Amoonguss, Cacturne, Orthworm, Zoroark, Ferrothorn, Klang, Magcargo, Muk, Garganacl | none | none | none |
| Desert Underpass | Post-game | 35-45 | Ditto, Whismur, Venomoth, Loudred, Lokix, Heracross, Lucario, Durant, Galvantula, Amoonguss, Rhydon, Armaldo | none | none | none |
| Meteor Falls Stevens Cave | Post-game | 33-40 | Golbat, Lunatone, Meowstic, Solrock, Malamar, Indeedee, Espathra, Sandaconda, Gothorita, Duosion, Garbodor, Amoonguss | none | none | none |
| Safari Zone Northeast | Post-game | 33-40 | Aipom, Teddiursa, Chimecho, Indeedee, Sunkern, Ledyba, Hoothoot, Pineco, Houndour, Miltank, Lurantis, Maractus | none | none | Shuckle, Diggersby, Toedscruel, Sandygast, Camerupt |
| Safari Zone Southeast | Post-game | 33-40 | Sunkern, Mareep, Castform, Komala, Aipom, Spinarak, Hoothoot, Snubbull, Stantler, Gligar, Stoutland, Sawsbuck | Wooper, Marill, Dondozo, Marill, Quagsire | Magikarp, Goldeen / Magikarp, Goldeen, Remoraid / Goldeen, Remoraid, Remoraid, Remoraid, Octillery | none |
