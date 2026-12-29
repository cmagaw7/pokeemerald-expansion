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
| Route 101 | Start | 2-3 | Wurmple, Poochyena, Smoliv, Combee, Cherubi, Milcery, Charmander, Minccino, Zigzagoon, Jigglypuff, Hoppip, Riolu | none | none | none |
| Route 102 | Start | 3-4 | Bounsweet, Wurmple, Impidimp, Nidoran♂, Lotad, Patrat, Zigzagoon, Bulbasaur, Paras, Ralts, Pidgey, Seedot | Marill, Surskit, Frogadier, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Corphish / Corphish, Palpitoad, Corphish, Swanna, Corphish | none |
| Route 103 | Start | 2-4 | Kricketot, Hoppip, Starly, Helioptile, Wingull, Lechonk, Squirtle, Meowth, Jigglypuff, Snubbull, Rattata, Spearow | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Surskit, Tentacool / Panpour, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Barraskewda, Wailmer | none |
| Route 104 | Start | 3-5 | Poochyena, Wurmple, Nidoran♀, Skitty, Cottonee, Fomantis, Taillow, Totodile, Slakoth, Hoothoot, Meowth, Electrike | Krabby, Wingull, Wingull, Veluza, Pelipper | Slowpoke, Poliwag / Frillish, Magikarp, Magikarp / Quagsire, Bibarel, Magikarp, Magikarp, Magikarp | none |
| Petalburg City | Start | 5-35 | none | Lombre, Marill, Marill, Marill, Marill | Feebas, Goldeen / Shellos, Goldeen, Corphish / Corphish, Corphish, Corphish, Corphish, Corphish | none |
| Petalburg Woods | Start | 5-6 | Scatterbug, Wurmple, Shroomish, Seedot, Silcoon, Cascoon, Paras, Petilil, Taillow, Slakoth, Morelull, Cottonee | none | none | none |
| Route 106 | Badge 1 | 5-35 | none | Remoraid, Wingull, Wingull, Pelipper, Pelipper | Shellder, Wishiwashi / Buizel, Tentacool, Wailmer / Wimpod, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 116 | Badge 1 | 6-8 | Bellsprout, Whismur, Nincada, Abra, Sizzlipede, Taillow, Chikorita, Cyndaquil, Plusle, Farfetch’d, Skitty, Minun | none | none | none |
| Dewford Town | Badge 1 | 5-35 | none | Psyduck, Wingull, Wingull, Pelipper, Pelipper | Krabby, Tentacool / Slowpoke, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Granite Cave 1F | Badge 1 | 6-10 | Zubat, Makuhita, Silicobra, Axew, Clobbopus, Abra, Grimer, Venonat, Geodude, Bronzor, Noibat, Rhyhorn | none | none | none |
| Granite Cave B1F | Badge 1 | 9-11 | Applin, Aron, Grimer, Venonat, Mankey, Ekans, Makuhita, Tyrunt, Sableye, Murkrow, Mawile, Nosepass | none | none | none |
| Granite Cave B2F | Badge 1 | 10-12 | Ekans, Rhyhorn, Venonat, Cubone, Meditite, Abra, Mienfoo, Gulpin, Pancham, Stufful, Murkrow, Dreepy | none | none | Diglett, Nosepass, Lileep, Onix, Shieldon |
| Granite Cave Stevens Room | Badge 1 | 6-10 | Meditite, Gastly, Stunky, Varoom, Nincada, Abra, Pancham, Ekans, Aron, Mienfoo, Lileep, Anorith | none | none | none |
| Rusturf Tunnel | Badge 1 | 5-8 | Whismur, Diglett, Mankey, Gastly, Croagunk, Gulpin, Glimmet, Koffing, Hippopotas, Skorupi, Clobbopus, Applin | none | none | none |
| Route 109 | Badge 2 | 5-35 | none | Frillish, Wingull, Wingull, Pelipper, Pelipper | Slowpoke, Mudkip / Surskit, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 110 | Badge 2 | 12-13 | Glameow, Electrike, Gulpin, Joltik, Minun, Oddish, Treecko, Torchic, Porygon, Farfetch’d, Plusle, Lickitung | Mareanie, Wingull, Wingull, Pelipper, Pelipper | Buizel, Tentacool / Finizen, Tentacool, Wailmer / Ducklett, Araquanid, Wailmer, Wailmer, Wailmer | none |
| Route 117 | Badge 2 | 13-14 | Poochyena, Clefairy, Buneary, Snover, Marill, Spritzee, Illumise, Lickitung, Spinda, Exeggcute, Volbeat, Seedot | Marill, Marill, Marill, Marill, Goldeen | Finneon, Goldeen / Tympole, Goldeen, Corphish / Corphish, Bruxish, Corphish, Corphish, Corphish | none |
| Slateport City | Badge 2 | 5-35 | none | Corphish, Wingull, Wingull, Pelipper, Pelipper | Seel, Tentacool / Shellder, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 111 | Badge 3 | 19-22 | Sandshrew, Trapinch, Karrablast, Shelmet, Baltoy, Rellor, Sudowoodo, Spidops, Scyther, Cacnea, Noibat, Sizzlipede | Tirtouga, Marill, Marill, Marill, Goldeen | Seel, Goldeen / Binacle, Goldeen, Barboach / Barboach, Mareanie, Barboach, Barboach, Barboach | Hippopotas, Anorith, Shuckle, Durant, Onix |
| Route 112 | Badge 3 | 14-16 | Numel, Bergmite, Marill, Delibird, Amaura, Cubone, Togetic, Butterfree, Eiscue, Tropius, Chatot, Emolga | none | none | none |
| Route 113 | Badge 3 | 14-16 | Spinda, Tandemaus, Slugma, Litleo, Houndour, Growlithe, Dunsparce, Furret, Chansey, Skarmory, Zangoose, Stantler | none | none | none |
| Route 114 | Badge 3 | 15-18 | Swablu, Lotad, Swirlix, Trumbeak, Yanma, Lombre, Prinplup, Servine, Seviper, Kecleon, Tangela, Nuzleaf | Quagsire, Marill, Marill, Marill, Goldeen | Krabby, Goldeen / Psyduck, Goldeen, Barboach / Arrokuda, Alomomola, Barboach, Barboach, Barboach | Dwebble, Anorith, Togedemaru, Carbink, Skarmory |
| Route 115 | Badge 3 | 23-26 | Swablu, Taillow, Eevee, Tadbulb, Pidgeotto, Swellow, Jigglypuff, Dewott, Grotle, Tangela, Castform, Furret | Dewpider, Wingull, Wingull, Pelipper, Pelipper | Poliwag, Tentacool / Clauncher, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Fiery Path | Badge 3 | 14-16 | Numel, Koffing, Growlithe, Machop, Torkoal, Slugma, Ponyta, Magmar, Vulpix, Litwick, Grimer, Gible | none | none | none |
| Jagged Pass | Badge 3 | 20-22 | Numel, Delibird, Machop, Fletchinder, Spoink, Skiploom, Pignite, Monferno, Fearow, Hawlucha, Squawkabilly, Rufflet | none | none | none |
| Meteor Falls 1F 1R | Badge 3 | 14-20 | Drowzee, Unown, Hippopotas, Meditite, Stufful, Solrock, Seviper, Absol, Hitmonlee, Lunatone, Munna, Kirlia | Staryu, Zubat, Solrock, Solrock, Solrock | Surskit, Goldeen / Chinchou, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| New Mauville Entrance | Badge 3 | 22-26 | Voltorb, Magnemite, Blitzle, Luxio, Yamper, Minun, Pincurchin, Togedemaru, Electabuzz, Dedenne, Pachirisu, Flaaffy | none | none | none |
| New Mauville Inside | Badge 3 | 22-26 | Voltorb, Magnemite, Luxio, Tynamo, Flaaffy, Pawmo, Pachirisu, Plusle, Electabuzz, Pincurchin, Electrode, Magneton | none | none | none |
| Mirage Tower 1F | Badge 4 | 20-24 | Sandshrew, Trapinch, Anorith, Phanpy, Kricketune, Lileep, Volbeat, Illumise, Vespiquen, Pinsir, Karrablast, Shelmet | none | none | none |
| Mirage Tower 2F | Badge 4 | 20-24 | Phanpy, Dwebble, Illumise, Joltik, Karrablast, Cranidos, Scyther, Pinsir, Spidops, Charjabug, Rellor, Ninjask | none | none | none |
| Mirage Tower 3F | Badge 4 | 20-24 | Sandshrew, Trapinch, Dwebble, Wormadam, Charjabug, Ledian, Ninjask, Vivillon, Swadloon, Cutiefly, Vespiquen, Pinsir | none | none | none |
| Mirage Tower 4F | Badge 4 | 20-24 | Sandshrew, Trapinch, Yanma, Spidops, Shelmet, Sizzlipede, Wormadam, Kricketune, Rellor, Joltik, Gligar, Volbeat | none | none | none |
| Route 105 | Badge 5 | 5-35 | none | Seel, Wingull, Qwilfish, Pelipper, Pelipper | Skrelp, Tentacool / Clauncher, Tentacool, Wailmer / Finizen, Binacle, Wailmer, Wailmer, Wailmer | none |
| Route 107 | Badge 5 | 5-35 | none | Finneon, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wishiwashi, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 108 | Badge 5 | 5-35 | none | Arrokuda, Wingull, Wingull, Pelipper, Pelipper | Staryu, Tentacool / Shellos, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 118 | Badge 5 | 24-27 | Zigzagoon, Electrike, Fletchinder, Raticate, Linoone, Manectric, Quilladin, Braixen, Oricorio, Kangaskhan, Tauros, Kecleon | Slowpoke, Wingull, Wingull, Drednaw, Pelipper | Omanyte, Tentacool / Poliwag, Tentacool, Carvanha / Cramorant, Tatsugiri, Carvanha, Carvanha, Carvanha | none |
| Route 119 | Badge 5 | 24-27 | Zigzagoon, Linoone, Floette, Charjabug, Beedrill, Ariados, Volbeat, Dedenne, Tropius, Comfey, Boltund, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Tirtouga, Tentacool / Feebas, Tentacool, Carvanha / Carvanha, Carvanha, Carvanha, Carvanha, Carvanha | none |
| Route 120 | Badge 5 | 25-27 | Deerling, Pidgeotto, Togetic, Oddish, Yanma, Butterfree, Greedent, Castform, Absol, Toxtricity, Kangaskhan, Goomy | Lombre, Marill, Marill, Marill, Goldeen | Buizel, Goldeen / Skrelp, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| Abandoned Ship Rooms B1F | Badge 5 | 5-35 | none | Shellder, Tentacool, Tentacool, Mantine, Tentacruel | Omanyte, Tentacool / Kabuto, Tentacool, Tentacool / Drednaw, Feebas, Tentacruel, Tentacruel, Tentacruel | none |
| Route 121 | Badge 6 | 25-28 | Rufflet, Farfetch’d, Chatot, Shiinotic, Ledian, Butterfree, Dartrix, Rotom, Ribombee, Dubwool, Toucannon, Kecleon | Pyukumuku, Wingull, Wingull, Pelipper, Pelipper | Frillish, Tentacool / Veluza, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 122 | Badge 6 | 5-35 | none | Panpour, Wingull, Wingull, Pelipper, Pelipper | Shellder, Tentacool / Finizen, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 123 | Badge 6 | 25-28 | Poochyena, Larvesta, Mightyena, Emolga, Swadloon, Oddish, Torracat, Gloom, Scyther, Dachsbun, Zebstrika, Kecleon | Wiglett, Wingull, Wingull, Pelipper, Pelipper | Finneon, Tentacool / Binacle, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 124 | Badge 6 | 5-35 | none | Tirtouga, Wingull, Wingull, Pelipper, Pelipper | Kabuto, Tentacool / Chewtle, Tentacool, Wailmer / Relicanth, Veluza, Wailmer, Wailmer, Wailmer | none |
| Route 125 | Badge 6 | 5-35 | none | Ducklett, Wingull, Wingull, Pelipper, Pelipper | Qwilfish, Tentacool / Mareanie, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 126 | Badge 6 | 5-35 | none | Tympole, Wingull, Wingull, Pelipper, Pelipper | Remoraid, Tentacool / Mantine, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 127 | Badge 6 | 5-35 | none | Relicanth, Wingull, Wingull, Pelipper, Pelipper | Omanyte, Tentacool / Wimpod, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 128 | Badge 6 | 5-35 | none | Chewtle, Wingull, Wingull, Pelipper, Pelipper | Kabuto, Tentacool / Basculin, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Wailmer, Wailmer | none |
| Lilycove City | Badge 6 | 5-35 | none | Seel, Wingull, Wingull, Pelipper, Pelipper | Chinchou, Tentacool / Krabby, Tentacool, Wailmer / Wailmer, Wailmer, Staryu, Wailmer, Wailmer | none |
| Magma Hideout 1F | Badge 6 | 27-33 | Charcadet, Rhyhorn, Carkol, Ponyta, Turtonator, Larvesta, Raboot, Shelgon, Growlithe, Trubbish, Darumaka, Litwick | none | none | none |
| Magma Hideout 2F 1R | Badge 6 | 27-33 | Pansear, Carkol, Salandit, Marowak, Houndoom, Magmar, Pupitar, Metang, Applin, Axew, Charcadet, Camerupt | none | none | none |
| Magma Hideout 2F 2R | Badge 6 | 27-33 | Darumaka, Torkoal, Carkol, Fletchinder, Pansear, Shuckle, Morpeko, Throh, Heatmor, Sandygast, Turtonator, Salazzle | none | none | none |
| Magma Hideout 2F 3R | Badge 6 | 27-33 | Shieldon, Torkoal, Durant, Druddigon, Drampa, Grafaiai, Orthworm, Heatmor, Carbink, Mudsdale, Carkol, Bombirdier | none | none | none |
| Magma Hideout 3F 1R | Badge 6 | 27-33 | Salandit, Litleo, Darumaka, Ponyta, Ferroseed, Oricorio, Sawk, Klefki, Turtonator, Charcadet, Magmar, Cacturne | none | none | none |
| Magma Hideout 3F 2R | Badge 6 | 27-33 | Geodude, Torkoal, Turtonator, Litleo, Nidorina, Nidorino, Falinks, Graveler, Drampa, Rampardos, Magneton, Absol | none | none | none |
| Magma Hideout 3F 3R | Badge 6 | 27-33 | Pawniard, Nidorino, Vulpix, Larvesta, Whirlipede, Heatmor, Diggersby, Dragonair, Magmar, Pansear, Primeape, Druddigon | none | none | none |
| Magma Hideout 4F | Badge 6 | 27-33 | Salandit, Nidorina, Primeape, Klink, Magnemite, Orthworm, Stonjourner, Oricorio, Cyclizar, Bastiodon, Scolipede, Piloswine | none | none | none |
| Mossdeep City | Badge 6 | 5-35 | none | Poliwag, Wingull, Wingull, Pelipper, Pelipper | Luvdisc, Tentacool / Remoraid, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Mt. Pyre 1F | Badge 6 | 22-29 | Shuppet, Yamask, Murkrow, Spiritomb, Jynx, Mr. Mime, Dreepy, Mimikyu, Drifblim, Oranguru, Rotom, Misdreavus | none | none | none |
| Mt. Pyre 2F | Badge 6 | 22-29 | Elgyem, Munna, Drifloon, Misdreavus, Rotom, Espurr, Jynx, Metang, Spiritomb, Bombirdier, Phantump, Sinistea | none | none | none |
| Mt. Pyre 3F | Badge 6 | 22-29 | Shuppet, Phantump, Maschiff, Unown, Elgyem, Pumpkaboo, Spiritomb, Mr. Mime, Mimikyu, Indeedee, Poltchageist, Yamask | none | none | none |
| Mt. Pyre 4F | Badge 6 | 22-29 | Pumpkaboo, Litwick, Dottler, Liepard, Spoink, Zorua, Mr. Mime, Oranguru, Duskull, Hypno, Gimmighoul, Munna | none | none | none |
| Mt. Pyre 5F | Badge 6 | 22-29 | Sinistea, Bramblin, Lokix, Drowzee, Exeggcute, Honedge, Misdreavus, Liepard, Duskull, Mimikyu, Solosis, Greavard | none | none | none |
| Mt. Pyre 6F | Badge 6 | 22-29 | Poltchageist, Gimmighoul, Thievul, Woobat, Sandygast, Kirlia, Girafarig, Chimecho, Duskull, Dhelmise, Bramblin, Unown | none | none | none |
| Mt. Pyre Exterior | Badge 6 | 25-29 | Shuppet, Vullaby, Archen, Gligar, Vulpix, Murkrow, Metang, Jynx, Hawlucha, Flamigo, Woobat, Rufflet | none | none | none |
| Mt. Pyre Summit | Badge 6 | 24-30 | Sandygast, Vullaby, Archen, Mudbray, Delibird, Golett, Sneasel, Duskull, Arctozolt, Houndstone, Chimecho, Elgyem | none | none | none |
| Safari Zone North | Badge 6 | 27-31 | Phanpy, Pansage, Porygon, Eldegoss, Natu, Parasect, Zangoose, Furfrou, Xatu, Heracross, Ursaring, Oinkologne | none | none | Geodude, Golett, Stunfisk, Toedscool, Diggersby |
| Safari Zone Northwest | Badge 6 | 27-31 | Rhyhorn, Oddish, Swadloon, Wormadam, Doduo, Gloom, Chimecho, Oranguru, Dodrio, Pinsir, Komala, Furfrou | Psyduck, Psyduck, Psyduck, Golduck, Golduck | Binacle, Goldeen / Clamperl, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Safari Zone South | Badge 6 | 25-29 | Exeggcute, Herdier, Girafarig, Roselia, Natu, Doduo, Thwackey, Wobbuffet, Pikachu, Bouffalant, Kangaskhan, Miltank | none | none | none |
| Safari Zone Southwest | Badge 6 | 25-29 | Skiddo, Capsakid, Girafarig, Gumshoos, Natu, Doduo, Maractus, Wobbuffet, Pikachu, Tauros, Bouffalant, Dubwool | Psyduck, Psyduck, Brionne, Psyduck, Psyduck | Finizen, Goldeen / Tirtouga, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Shoal Cave Low Tide Entrance Room | Badge 6 | 26-32 | Naclstack, Spheal, Mudbray, Silicobra, Croagunk, Varoom, Thievul, Breloom, Druddigon, Bewear, Snom, Lycanroc | Buizel, Zubat, Spheal, Spheal, Spheal | Arctovish, Tentacool / Finneon, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Ice Room | Badge 6 | 26-32 | Cetoddle, Spheal, Clobbopus, Eiscue, Sudowoodo, Vullaby, Snorunt, Deino, Passimian, Crabrawler, Spiritomb, Gabite | none | none | none |
| Shoal Cave Low Tide Inner Room | Badge 6 | 26-32 | Crabrawler, Snom, Weepinbell, Boldore, Axew, Tinkatuff, Gabite, Lokix, Cubchoo, Bergmite, Arctozolt, Passimian | Frillish, Zubat, Spheal, Arctovish, Spheal | Ducklett, Tentacool / Luvdisc, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Lower Room | Badge 6 | 26-32 | Cubchoo, Spheal, Amaura, Cetoddle, Cufant, Drilbur, Dragonair, Arctozolt, Lycanroc, Vanillite, Snom, Sneasel | none | none | none |
| Shoal Cave Low Tide Stairs Room | Badge 6 | 26-32 | Amaura, Spheal, Boldore, Sneasel, Snorunt, Snover, Deino, Shelgon, Arctozolt, Eiscue, Vanillite, Bergmite | none | none | none |
| Route 129 | Badge 7 | 5-35 | none | Tentacool, Wingull, Basculin, Pelipper, Wailord | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Bibarel, Wailmer, Wailmer | none |
| Route 130 | Badge 7 | 5-50 | Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut | Bruxish, Wingull, Alomomola, Pelipper, Pelipper | Clauncher, Tentacool / Cramorant, Tentacool, Wailmer / Sharpedo, Wailmer, Pyukumuku, Wailmer, Wailmer | none |
| Route 131 | Badge 7 | 5-35 | none | Alomomola, Wingull, Bruxish, Pelipper, Pelipper | Corsola, Tentacool / Tatsugiri, Tentacool, Wailmer / Palpitoad, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 132 | Badge 7 | 5-35 | none | Veluza, Wingull, Cramorant, Pelipper, Pelipper | Shellos, Tentacool / Arrokuda, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 133 | Badge 7 | 5-35 | none | Dewpider, Wingull, Wingull, Pelipper, Pelipper | Clamperl, Tentacool / Dracovish, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 134 | Badge 7 | 5-35 | none | Arctovish, Wingull, Wingull, Pelipper, Pelipper | Skrelp, Tentacool / Wooper, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Abandoned Ship Hidden Floor Corridors | Badge 7 | 5-35 | none | Wiglett, Tentacool, Tentacool, Tentacool, Tentacruel | Panpour, Tentacool / Wishiwashi, Tentacool, Tentacool / Tentacool, Tentacool, Tentacruel, Tentacruel, Tentacruel | none |
| Cave Of Origin 1F | Badge 7 | 30-36 | Boldore, Beedrill, Machoke, Sableye, Gurdurr, Klefki, Klawf, Grafaiai, Naclstack, Pawmo, Rampardos, Hakamo-o | none | none | none |
| Cave Of Origin Entrance | Badge 7 | 28-36 | Pawmo, Weepinbell, Throh, Sawk, Toedscool, Beedrill, Stonjourner, Dragonair, Morgrem, Arctibax, Flamigo, Lunatone | none | none | none |
| Pacifidlog Town | Badge 7 | 5-35 | none | Horsea, Wingull, Wingull, Pelipper, Pelipper | Mantine, Tentacool / Clauncher, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Entrance | Badge 7 | 5-35 | none | Kabuto, Zubat, Gastrodon, Golbat, Golbat | Staryu, Tentacool / Corsola, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room1 | Badge 7 | 28-36 | Zubat, Tyrunt, Gurdurr, Roselia, Sudowoodo, Diggersby, Pupitar, Hakamo-o, Golbat, Mabosstiff, Dreepy, Skuntank | none | none | none |
| Seafloor Cavern Room2 | Badge 7 | 28-36 | Krokorok, Onix, Gurdurr, Haunter, Glimmet, Scraggy, Pupitar, Arctibax, Mabosstiff, Toxtricity, Shuckle, Dracozolt | none | none | none |
| Seafloor Cavern Room3 | Badge 7 | 28-36 | Glimmet, Scraggy, Morgrem, Krokorok, Whirlipede, Mawile, Throh, Doublade, Copperajah, Passimian, Mabosstiff, Toxtricity | none | none | none |
| Seafloor Cavern Room4 | Badge 7 | 28-36 | Pawniard, Nosepass, Naclstack, Dugtrio, Cranidos, Mienfoo, Sawk, Hakamo-o, Copperajah, Lycanroc, Cyclizar, Heracross | none | none | none |
| Seafloor Cavern Room5 | Badge 7 | 28-36 | Tinkatuff, Stunky, Pawniard, Nosepass, Klawf, Pancham, Falinks, Hakamo-o, Druddigon, Drampa, Houndoom, Donphan | none | none | none |
| Seafloor Cavern Room6 | Badge 7 | 28-36 | Krokorok, Lileep, Hitmonlee, Seviper, Stunky, Koffing, Gabite, Arctibax, Dracozolt, Grafaiai, Bronzong, Hawlucha | Wimpod, Zubat, Zubat, Dracovish, Golbat | Tatsugiri, Tentacool / Feebas, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room7 | Badge 7 | 28-36 | Tinkatuff, Croagunk, Breloom, Crabrawler, Ariados, Roselia, Stunfisk, Liepard, Cacturne, Forretress, Carbink, Mudsdale | Wishiwashi, Zubat, Tatsugiri, Golbat, Golbat | Dracovish, Tentacool / Omanyte, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room8 | Badge 7 | 28-36 | Varoom, Tyrunt, Archen, Forretress, Skarmory, Absol, Klefki, Thievul, Deino, Doublade, Bewear, Copperajah | none | none | none |
| Sootopolis City | Badge 7 | 5-35 | none | Skrelp, Magikarp, Magikarp, Magikarp, Magikarp | Mareanie, Tentacool / Panpour, Magikarp, Magikarp / Magikarp, Magikarp, Gyarados, Gyarados, Gyarados | none |
| Underwater Route 124 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Araquanid, Relicanth, Relicanth | none | none |
| Underwater Route 126 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Drizzile, Relicanth, Relicanth | none | none |
| Meteor Falls 1F 2R | Badge 8 | 33-40 | Lunatone, Bastiodon, Morpeko, Falinks, Stonjourner, Stunfisk, Malamar, Garbodor, Espathra, Ferrothorn, Duosion, Hattrem | Bibarel, Golbat, Solrock, Solrock, Solrock | Alomomola, Goldeen / Qwilfish, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 1R | Badge 8 | 33-40 | Hattrem, Malamar, Cacturne, Solrock, Piloswine, Garbodor, Orthworm, Orbeetle, Grumpig, Meowstic, Toxicroak, Drapion | Wugtrio, Golbat, Solrock, Solrock, Solrock | Bruxish, Goldeen / Basculin, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 2R | Badge 8 | 25-40 | Duosion, Onix, Bagon, Solrock, Bronzong, Minior, Crocalor, Scrafty, Orbeetle, Dracozolt, Hattrem, Gothorita | Wugtrio, Golbat, Solrock, Solrock, Solrock | Pyukumuku, Goldeen / Cramorant, Goldeen, Barboach / Dracovish, Arctovish, Whiscash, Golisopod, Whiscash | none |
| Ever Grande City | Badge 8 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Qwilfish, Tentacool / Mantine, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Lapras, Wailmer | none |
| Sky Pillar 1F | Badge 8 | 33-38 | Sableye, Woobat, Emolga, Tropius, Claydol, Squawkabilly, Sigilyph, Kilowattrel, Unfezant, Staraptor, Altaria, Xatu | none | none | none |
| Sky Pillar 3F | Badge 8 | 33-38 | Squawkabilly, Sigilyph, Chatot, Vivillon, Claydol, Vespiquen, Unfezant, Espathra, Kilowattrel, Toucannon, Grumpig, Orbeetle | none | none | none |
| Sky Pillar 5F | Badge 8 | 33-39 | Sableye, Gothorita, Togetic, Indeedee, Claydol, Banette, Drifblim, Sigilyph, Kilowattrel, Altaria, Scyther, Talonflame | none | none | none |
| Victory Road 1F | Badge 8 | 36-40 | Golbat, Hariyama, Lairon, Loudred, Zubat, Makuhita, Floragato, Aerodactyl, Aron, Whismur, Unfezant, Staraptor | none | none | none |
| Victory Road B1F | Badge 8 | 38-42 | Gligar, Hariyama, Minior, Klang, Fearow, Skarmory, Cryogonal, Bombirdier, Corviknight, Mawile, Glalie, Beartic | none | none | Graveler, Geodude, Piloswine, Duraludon, Pupitar |
| Victory Road B2F | Badge 8 | 40-44 | Vanillish, Piloswine, Lairon, Bombirdier, Hawlucha, Minior, Flamigo, Corviknight, Snorlax, Mawile, Abomasnow, Cetoddle | Bibarel, Golbat, Quaxwell, Golbat, Golbat | Basculin, Goldeen / Pyukumuku, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Altering Cave | Post-game | 6-16 | Togedemaru, Morpeko, Toxtricity, Dracozolt, Klawf, Hitmonlee, Cyclizar, Heracross, Zorua, Silicobra, Drampa, Durant | none | none | none |
| Artisan Cave 1F | Post-game | 40-50 | Smeargle, Drapion, Amoonguss, Carbink, Flamigo, Cyclizar, Zoroark, Ferrothorn, Noivern, Sliggoo, Zweilous, Corviknight | none | none | none |
| Artisan Cave B1F | Post-game | 40-50 | Smeargle, Sneasel, Amoonguss, Lycanroc, Passimian, Corviknight, Sliggoo, Drapion, Klang, Magcargo, Muk, Garganacl | none | none | none |
| Desert Underpass | Post-game | 35-45 | Ditto, Whismur, Scolipede, Loudred, Lokix, Heracross, Lucario, Durant, Ribombee, Golurk, Revavroom, Scrafty | none | none | none |
| Meteor Falls Stevens Cave | Post-game | 33-40 | Golbat, Lunatone, Meowstic, Solrock, Malamar, Espathra, Excadrill, Bronzong, Gothorita, Amoonguss, Metang, Weezing | none | none | none |
| Safari Zone Northeast | Post-game | 33-40 | Aipom, Teddiursa, Audino, Indeedee, Sunkern, Ledyba, Hoothoot, Pineco, Houndour, Miltank, Sawsbuck, Lurantis | none | none | Shuckle, Diggersby, Toedscruel, Drilbur, Crustle |
| Safari Zone Southeast | Post-game | 33-40 | Sunkern, Mareep, Carnivine, Komala, Aipom, Spinarak, Hoothoot, Snubbull, Stantler, Gligar, Sawsbuck, Stoutland | Wooper, Marill, Dondozo, Marill, Quagsire | Magikarp, Goldeen / Magikarp, Goldeen, Remoraid / Goldeen, Remoraid, Remoraid, Remoraid, Octillery | none |
