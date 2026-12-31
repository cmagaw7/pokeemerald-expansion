# Placement table

One row per wild area, in the order the player reaches it: 113 areas from vanilla Emerald's encounter data. In each cell, list species in slot order, most common first, separated by commas. "none" means the area has no table of that kind; an empty cell leaves that table as it is. Fishing lists the three rods separated by " / " (old 2 / good 3 / super 5). Names are English species names; a form can be written as its constant (SPECIES\_...). Levels are vanilla Emerald's times 1.14, rounded (the difficulty scale, `LEVEL_SCALE` in the generator; vanilla levels are frozen in `tools/placement/data/vanilla_levels.json`).

Generate the JSON after editing: `python3 tools/placement/generate_encounters.py` (`--check` reports whether the JSON is out of date; `--fill-table` copies the JSON's species back into this table).

**Slot rates (percent, most common first)**

- Land (12): 20, 20, 10, 10, 10, 10, 5, 5, 4, 4, 1, 1
- Surf (5): 60, 30, 5, 4, 1
- Fishing: Old Rod 70, 30 · Good Rod 60, 20, 20 · Super Rod 40, 40, 15, 4, 1
- Rock Smash (5): 60, 30, 5, 4, 1

**Unlocks at** is the first point the player can reach the area's land encounters. Surf tables need Surf (Badge 5); underwater needs Dive (Badge 7). Rods: Old Rod in Dewford (Badge 1), Good Rod on Route 118 (Badge 5), Super Rod in Mossdeep (Badge 6). Vanilla levels are the original encounter levels, before the 1.14 scale (Route 101's 2-3 stays 2-3; Victory Road's 40 becomes 46).

| Area | Unlocks at | Vanilla levels | Land (12, by rate) | Surf (5) | Fishing (old 2 / good 3 / super 5) | Rock Smash (5) |
| --- | --- | --- | --- | --- | --- | --- |
| Route 101 | Start | 2-3 | Wurmple, Poochyena, Shinx, Starly, Combee, Petilil, Charmander, Rattata, Zigzagoon, Jigglypuff, Meowth, Riolu | none | none | none |
| Route 102 | Start | 3-4 | Burmy, Wurmple, Smoliv, Nidoran♀, Lotad, Bellsprout, Zigzagoon, Bulbasaur, Jigglypuff, Ralts, Pidgey, Seedot | Marill, Marill, Frogadier, Marill, Goldeen | Magikarp, Goldeen / Magikarp, Goldeen, Corphish / Corphish, Palpitoad, Corphish, Swanna, Corphish | none |
| Route 103 | Start | 2-4 | Kricketot, Pidgey, Skitty, Cherubi, Wingull, Milcery, Squirtle, Helioptile, Hoppip, Snubbull, Rattata, Ditto | Tentacool, Wingull, Bibarel, Pelipper, Pelipper | Surskit, Tentacool / Panpour, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Barraskewda, Wailmer | none |
| Route 104 | Start | 3-5 | Poochyena, Wurmple, Impidimp, Nidoran♂, Meowth, Fomantis, Taillow, Totodile, Slakoth, Hoothoot, Spearow, Electrike | Krabby, Wingull, Wingull, Veluza, Pelipper | Slowpoke, Feebas / Frillish, Magikarp, Magikarp / Quagsire, Bibarel, Magikarp, Magikarp, Magikarp | none |
| Petalburg City | Start | 5-35 | none | Lombre, Marill, Marill, Marill, Marill | Krabby, Poliwag / Surskit, Goldeen, Corphish / Corphish, Corphish, Corphish, Corphish, Corphish | none |
| Petalburg Woods | Start | 5-6 | Scatterbug, Wurmple, Shroomish, Seedot, Silcoon, Cascoon, Paras, Cottonee, Taillow, Slakoth, Snubbull, Cherubi | none | none | none |
| Route 106 | Badge 1 | 5-35 | none | Finneon, Wingull, Wingull, Pelipper, Pelipper | Seel, Omanyte / Tirtouga, Tentacool, Wailmer / Wimpod, Wishiwashi, Wailmer, Wailmer, Wailmer | none |
| Route 116 | Badge 1 | 6-8 | Exeggcute, Whismur, Nincada, Abra, Sizzlipede, Taillow, Chikorita, Cyndaquil, Plusle, Growlithe, Skitty, Lickitung | none | none | none |
| Dewford Town | Badge 1 | 5-35 | none | Poliwag, Wingull, Wingull, Pelipper, Pelipper | Shellder, Kabuto / Remoraid, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Granite Cave 1F | Badge 1 | 6-10 | Zubat, Makuhita, Skorupi, Croagunk, Venonat, Abra, Glimmet, Gulpin, Geodude, Murkrow, Clobbopus, Onix | none | none | none |
| Granite Cave B1F | Badge 1 | 9-11 | Applin, Aron, Mankey, Cubone, Ekans, Meditite, Makuhita, Tyrunt, Sableye, Pancham, Rhyhorn, Mawile | none | none | none |
| Granite Cave B2F | Badge 1 | 10-12 | Diglett, Rhyhorn, Grimer, Nincada, Gastly, Abra, Cranidos, Hippopotas, Roselia, Beedrill, Murkrow, Dreepy | none | none | Swinub, Nosepass, Lileep, Onix, Anorith |
| Granite Cave Stevens Room | Badge 1 | 6-10 | Ekans, Diglett, Venonat, Gastly, Koffing, Abra, Shieldon, Skorupi, Aron, Stufful, Nosepass, Lileep | none | none | none |
| Rusturf Tunnel | Badge 1 | 5-8 | Whismur, Meditite, Hippopotas, Stunky, Clobbopus, Gulpin, Grimer, Ekans, Bronzor, Mienfoo, Applin, Noibat | none | none | none |
| Route 109 | Badge 2 | 5-35 | none | Arrokuda, Wingull, Wingull, Pelipper, Pelipper | Shellder, Mudkip / Frillish, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 110 | Badge 2 | 12-13 | Joltik, Electrike, Gulpin, Drifloon, Minun, Oddish, Treecko, Torchic, Porygon, Farfetch’d, Plusle, Eevee | Mareanie, Wingull, Wingull, Pelipper, Pelipper | Buizel, Tentacool / Finizen, Tentacool, Wailmer / Binacle, Ducklett, Wailmer, Wailmer, Wailmer | none |
| Route 117 | Badge 2 | 13-14 | Poochyena, Clefairy, Buneary, Glameow, Marill, Spritzee, Illumise, Lickitung, Porygon, Spinda, Volbeat, Seedot | Marill, Marill, Marill, Marill, Goldeen | Finneon, Goldeen / Tympole, Goldeen, Corphish / Corphish, Bruxish, Corphish, Corphish, Corphish | none |
| Slateport City | Badge 2 | 5-35 | none | Shellder, Wingull, Wingull, Pelipper, Pelipper | Shellos, Tentacool / Horsea, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 111 | Badge 3 | 19-22 | Sandshrew, Trapinch, Karrablast, Shelmet, Baltoy, Rellor, Sudowoodo, Spidops, Stonjourner, Cacnea, Noibat, Sizzlipede | Tirtouga, Marill, Marill, Marill, Goldeen | Seel, Goldeen / Binacle, Goldeen, Barboach / Barboach, Mareanie, Barboach, Barboach, Barboach | Anorith, Dwebble, Nincada, Durant, Shuckle |
| Route 112 | Badge 3 | 14-16 | Numel, Delibird, Marill, Cubone, Mankey, Gligar, Chatot, Togetic, Eiscue, Tropius, Emolga, Squawkabilly | none | none | none |
| Route 113 | Badge 3 | 14-16 | Spinda, Tandemaus, Slugma, Litleo, Eevee, Houndour, Dunsparce, Furret, Chansey, Skarmory, Zangoose, Stantler | none | none | none |
| Route 114 | Badge 3 | 15-18 | Swablu, Lotad, Rufflet, Togetic, Butterfree, Lombre, Prinplup, Servine, Seviper, Zangoose, Tangela, Nuzleaf | Wishiwashi, Marill, Marill, Marill, Goldeen | Krabby, Goldeen / Slowpoke, Goldeen, Barboach / Araquanid, Alomomola, Barboach, Barboach, Barboach | Ferroseed, Anorith, Togedemaru, Klefki, Skarmory |
| Route 115 | Badge 3 | 23-26 | Swablu, Taillow, Farfetch’d, Trumbeak, Skiploom, Swellow, Jigglypuff, Dewott, Grotle, Tangela, Castform, Furret | Dewpider, Wingull, Wingull, Pelipper, Pelipper | Poliwag, Tentacool / Clauncher, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Fiery Path | Badge 3 | 14-16 | Numel, Koffing, Growlithe, Machop, Torkoal, Slugma, Ponyta, Vulpix, Magmar, Oricorio, Grimer, Gible | none | none | none |
| Jagged Pass | Badge 3 | 20-22 | Numel, Snover, Machop, Delibird, Spoink, Pidgeotto, Pignite, Monferno, Fearow, Vespiquen, Chatot, Rufflet | none | none | none |
| Meteor Falls 1F 1R | Badge 3 | 14-20 | Drowzee, Unown, Meditite, Lileep, Hippopotas, Solrock, Seviper, Spoink, Hitmonlee, Lunatone, Munna, Gothita | Luvdisc, Zubat, Solrock, Solrock, Solrock | Chinchou, Goldeen / Seel, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| New Mauville Entrance | Badge 3 | 22-26 | Voltorb, Magnemite, Tynamo, Tadbulb, Luxio, Flaaffy, Pachirisu, Plusle, Electabuzz, Minun, Pincurchin, Dedenne | none | none | none |
| New Mauville Inside | Badge 3 | 22-26 | Voltorb, Magnemite, Blitzle, Flaaffy, Yamper, Minun, Pincurchin, Togedemaru, Electabuzz, Pachirisu, Electrode, Magneton | none | none | none |
| Mirage Tower 1F | Badge 4 | 20-24 | Sandshrew, Trapinch, Phanpy, Illumise, Kricketune, Ledian, Pinsir, Spidops, Vivillon, Charjabug, Rellor, Karrablast | none | none | none |
| Mirage Tower 2F | Badge 4 | 20-24 | Phanpy, Anorith, Yanma, Butterfree, Venonat, Dwebble, Charjabug, Wormadam, Spidops, Swadloon, Shelmet, Cutiefly | none | none | none |
| Mirage Tower 3F | Badge 4 | 20-24 | Sandshrew, Trapinch, Wormadam, Swadloon, Pineco, Paras, Kricketune, Scyther, Karrablast, Shelmet, Rellor, Ninjask | none | none | none |
| Mirage Tower 4F | Badge 4 | 20-24 | Sandshrew, Trapinch, Joltik, Shuckle, Volbeat, Illumise, Pinsir, Heracross, Sizzlipede, Toedscool, Vespiquen, Parasect | none | none | none |
| Route 105 | Badge 5 | 5-35 | none | Psyduck, Wingull, Qwilfish, Pelipper, Pelipper | Skrelp, Tentacool / Clauncher, Tentacool, Wailmer / Relicanth, Finizen, Wailmer, Wailmer, Wailmer | none |
| Route 107 | Badge 5 | 5-35 | none | Feebas, Wingull, Wingull, Pelipper, Pelipper | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 108 | Badge 5 | 5-35 | none | Shellos, Wingull, Wingull, Pelipper, Pelipper | Slowpoke, Tentacool / Chewtle, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 118 | Badge 5 | 24-27 | Zigzagoon, Electrike, Fletchinder, Skiploom, Linoone, Manectric, Quilladin, Braixen, Oricorio, Kangaskhan, Tauros, Kecleon | Poliwag, Wingull, Wingull, Drednaw, Pelipper | Omanyte, Tentacool / Wooper, Tentacool, Carvanha / Cramorant, Tatsugiri, Carvanha, Carvanha, Carvanha | none |
| Route 119 | Badge 5 | 24-27 | Zigzagoon, Linoone, Floette, Charjabug, Ariados, Parasect, Volbeat, Dedenne, Tropius, Comfey, Boltund, Kecleon | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Surskit, Tentacool / Skrelp, Tentacool, Carvanha / Carvanha, Carvanha, Carvanha, Carvanha, Carvanha | none |
| Route 120 | Badge 5 | 25-27 | Deerling, Swirlix, Yanma, Oddish, Ledian, Butterfree, Greedent, Castform, Absol, Toxtricity, Kangaskhan, Goomy | Lombre, Marill, Marill, Marill, Goldeen | Buizel, Goldeen / Panpour, Goldeen, Barboach / Barboach, Barboach, Barboach, Barboach, Barboach | none |
| Abandoned Ship Rooms B1F | Badge 5 | 5-35 | none | Surskit, Tentacool, Tentacool, Mantine, Tentacruel | Staryu, Tentacool / Buizel, Tentacool, Tentacool / Arrokuda, Drednaw, Tentacruel, Tentacruel, Tentacruel | none |
| Route 121 | Badge 6 | 25-28 | Vullaby, Farfetch’d, Shiinotic, Yanma, Togetic, Fletchinder, Dartrix, Rotom, Mimikyu, Ribombee, Dedenne, Kecleon | Pyukumuku, Wingull, Wingull, Pelipper, Pelipper | Tirtouga, Tentacool / Veluza, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 122 | Badge 6 | 5-35 | none | Relicanth, Wingull, Wingull, Pelipper, Pelipper | Qwilfish, Tentacool / Finizen, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 123 | Badge 6 | 25-28 | Poochyena, Larvesta, Mightyena, Emolga, Oinkologne, Oddish, Torracat, Gloom, Scyther, Dachsbun, Toucannon, Kecleon | Wiglett, Wingull, Wingull, Pelipper, Pelipper | Finneon, Tentacool / Binacle, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 124 | Badge 6 | 5-35 | none | Shellder, Wingull, Wingull, Pelipper, Pelipper | Kabuto, Tentacool / Remoraid, Tentacool, Wailmer / Feebas, Veluza, Wailmer, Wailmer, Wailmer | none |
| Route 125 | Badge 6 | 5-35 | none | Mantine, Wingull, Wingull, Pelipper, Pelipper | Remoraid, Tentacool / Ducklett, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 126 | Badge 6 | 5-35 | none | Mareanie, Wingull, Wingull, Pelipper, Pelipper | Omanyte, Tentacool / Tympole, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 127 | Badge 6 | 5-35 | none | Wimpod, Wingull, Wingull, Pelipper, Pelipper | Kabuto, Tentacool / Chewtle, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 128 | Badge 6 | 5-35 | none | Basculin, Wingull, Wingull, Pelipper, Pelipper | Clamperl, Tentacool / Arrokuda, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Wailmer, Wailmer | none |
| Lilycove City | Badge 6 | 5-35 | none | Slowpoke, Wingull, Wingull, Pelipper, Pelipper | Luvdisc, Tentacool / Corphish, Tentacool, Wailmer / Wailmer, Wailmer, Staryu, Wailmer, Wailmer | none |
| Magma Hideout 1F | Badge 6 | 27-33 | Charcadet, Rhyhorn, Carkol, Ponyta, Turtonator, Litleo, Raboot, Shelgon, Heatmor, Crabrawler, Pansear, Darumaka | none | none | none |
| Magma Hideout 2F 1R | Badge 6 | 27-33 | Pansear, Naclstack, Carkol, Larvesta, Houndoom, Magmar, Pupitar, Metang, Litwick, Trubbish, Charcadet, Camerupt | none | none | none |
| Magma Hideout 2F 2R | Badge 6 | 27-33 | Darumaka, Torkoal, Shuckle, Ponyta, Salandit, Primeape, Magmar, Lokix, Heatmor, Honedge, Litwick, Turtonator | none | none | none |
| Magma Hideout 2F 3R | Badge 6 | 27-33 | Nidorino, Torkoal, Klink, Orthworm, Cranidos, Larvesta, Klawf, Morpeko, Mudsdale, Charcadet, Marowak, Lycanroc | none | none | none |
| Magma Hideout 3F 1R | Badge 6 | 27-33 | Crabrawler, Carkol, Magnemite, Vulpix, Fletchinder, Pansear, Heatmor, Klawf, Turtonator, Applin, Magmar, Salazzle | none | none | none |
| Magma Hideout 3F 2R | Badge 6 | 27-33 | Geodude, Torkoal, Absol, Darumaka, Growlithe, Varoom, Liepard, Graveler, Drampa, Bewear, Primeape, Piloswine | none | none | none |
| Magma Hideout 3F 3R | Badge 6 | 27-33 | Pawniard, Salandit, Heracross, Ferroseed, Golett, Koffing, Minior, Deino, Carbink, Sandygast, Passimian, Dugtrio | none | none | none |
| Magma Hideout 4F | Badge 6 | 27-33 | Salandit, Nidorina, Clobbopus, Vullaby, Turtonator, Litleo, Dragonair, Thievul, Cyclizar, Axew, Absol, Forretress | none | none | none |
| Mossdeep City | Badge 6 | 5-35 | none | Finneon, Wingull, Wingull, Pelipper, Pelipper | Seel, Tentacool / Shellos, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Mt. Pyre 1F | Badge 6 | 22-29 | Shuppet, Elgyem, Gimmighoul, Murkrow, Jynx, Spiritomb, Dreepy, Metang, Drifblim, Oranguru, Phantump, Sinistea | none | none | none |
| Mt. Pyre 2F | Badge 6 | 22-29 | Phantump, Munna, Mr. Mime, Misdreavus, Unown, Drifloon, Mimikyu, Girafarig, Spiritomb, Bombirdier, Poltchageist, Yamask | none | none | none |
| Mt. Pyre 3F | Badge 6 | 22-29 | Shuppet, Pumpkaboo, Spoink, Drowzee, Rotom, Espurr, Mr. Mime, Spiritomb, Mimikyu, Indeedee, Gimmighoul, Unown | none | none | none |
| Mt. Pyre 4F | Badge 6 | 22-29 | Sinistea, Litwick, Exeggcute, Kirlia, Absol, Maschiff, Misdreavus, Mr. Mime, Duskull, Hypno, Munna, Greavard | none | none | none |
| Mt. Pyre 5F | Badge 6 | 22-29 | Yamask, Poltchageist, Murkrow, Elgyem, Pumpkaboo, Dottler, Misdreavus, Chimecho, Duskull, Meowstic, Exeggcute, Kirlia | none | none | none |
| Mt. Pyre 6F | Badge 6 | 22-29 | Bramblin, Vullaby, Zorua, Lokix, Jynx, Honedge, Liepard, Rotom, Duskull, Dhelmise, Elgyem, Pumpkaboo | none | none | none |
| Mt. Pyre Exterior | Badge 6 | 25-29 | Shuppet, Sandygast, Archen, Amaura, Vulpix, Fearow, Metang, Jynx, Hawlucha, Flamigo, Woobat, Rufflet | none | none | none |
| Mt. Pyre Summit | Badge 6 | 24-30 | Delibird, Gligar, Archen, Woobat, Sandygast, Boldore, Sneasel, Duskull, Arctozolt, Houndstone, Chimecho, Snover | none | none | none |
| Safari Zone North | Badge 6 | 27-31 | Phanpy, Swadloon, Minccino, Dubwool, Natu, Lickitung, Kecleon, Furfrou, Xatu, Heracross, Ursaring, Tauros | none | none | Geodude, Golett, Stunfisk, Diggersby, Durant |
| Safari Zone Northwest | Badge 6 | 27-31 | Rhyhorn, Oddish, Capsakid, Gumshoos, Doduo, Gloom, Chimecho, Oranguru, Dodrio, Pinsir, Miltank, Oinkologne | Psyduck, Psyduck, Psyduck, Golduck, Golduck | Binacle, Goldeen / Chinchou, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Safari Zone South | Badge 6 | 25-29 | Pansage, Steenee, Girafarig, Watchog, Natu, Doduo, Thwackey, Wobbuffet, Pikachu, Bouffalant, Kangaskhan, Miltank | none | none | none |
| Safari Zone Southwest | Badge 6 | 25-29 | Skiddo, Herdier, Girafarig, Eldegoss, Natu, Doduo, Maractus, Wobbuffet, Pikachu, Tauros, Bouffalant, Dubwool | Psyduck, Psyduck, Brionne, Psyduck, Psyduck | Finizen, Goldeen / Staryu, Goldeen, Goldeen / Goldeen, Goldeen, Seaking, Seaking, Seaking | none |
| Shoal Cave Low Tide Entrance Room | Badge 6 | 26-32 | Mienfoo, Spheal, Croagunk, Dwebble, Axew, Sudowoodo, Bewear, Dracozolt, Druddigon, Bergmite, Spiritomb, Gabite | Psyduck, Zubat, Spheal, Spheal, Spheal | Arctovish, Tentacool / Buizel, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Ice Room | Badge 6 | 26-32 | Pancham, Spheal, Mudbray, Marowak, Tinkatuff, Silicobra, Snorunt, Arctozolt, Passimian, Pawmo, Swalot, Magneton | none | none | none |
| Shoal Cave Low Tide Inner Room | Badge 6 | 26-32 | Cubchoo, Cetoddle, Drilbur, Nidorina, Nidorino, Boldore, Gabite, Breloom, Morgrem, Vanillite, Snom, Cacturne | Tirtouga, Zubat, Spheal, Arctovish, Spheal | Ducklett, Tentacool / Krabby, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Shoal Cave Low Tide Lower Room | Badge 6 | 26-32 | Vanillite, Spheal, Amaura, Snover, Cetoddle, Cufant, Dragonair, Hitmonlee, Eiscue, Deino, Snom, Sneasel | none | none | none |
| Shoal Cave Low Tide Stairs Room | Badge 6 | 26-32 | Amaura, Spheal, Snom, Sneasel, Snorunt, Weepinbell, Deino, Eiscue, Arctozolt, Frigibax, Bergmite, Pupitar | none | none | none |
| Route 129 | Badge 7 | 5-35 | none | Tentacool, Wingull, Basculin, Pelipper, Wailord | Magikarp, Tentacool / Magikarp, Tentacool, Wailmer / Sharpedo, Wailmer, Pyukumuku, Wailmer, Wailmer | none |
| Route 130 | Badge 7 | 5-50 | Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut, Wynaut | Bruxish, Wingull, Alomomola, Pelipper, Pelipper | Frillish, Tentacool / Cramorant, Tentacool, Wailmer / Sharpedo, Palpitoad, Wailmer, Wailmer, Wailmer | none |
| Route 131 | Badge 7 | 5-35 | none | Alomomola, Wingull, Bruxish, Pelipper, Pelipper | Clauncher, Tentacool / Tatsugiri, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Route 132 | Badge 7 | 5-35 | none | Veluza, Wingull, Cramorant, Pelipper, Pelipper | Corsola, Tentacool / Dewpider, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 133 | Badge 7 | 5-35 | none | Dracovish, Wingull, Wingull, Pelipper, Pelipper | Shellos, Tentacool / Arctovish, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Route 134 | Badge 7 | 5-35 | none | Wooper, Wingull, Wingull, Pelipper, Pelipper | Skrelp, Tentacool / Wiglett, Tentacool, Wailmer / Sharpedo, Wailmer, Horsea, Wailmer, Wailmer | none |
| Abandoned Ship Hidden Floor Corridors | Badge 7 | 5-35 | none | Wishiwashi, Tentacool, Tentacool, Tentacool, Tentacruel | Panpour, Tentacool / Feebas, Tentacool, Tentacool / Tentacool, Tentacool, Tentacruel, Tentacruel, Tentacruel | none |
| Cave Of Origin 1F | Badge 7 | 30-36 | Boldore, Beedrill, Machoke, Sableye, Gurdurr, Klefki, Orthworm, Shelgon, Throh, Sawk, Rampardos, Hakamo-o | none | none | none |
| Cave Of Origin Entrance | Badge 7 | 28-36 | Tyrunt, Weepinbell, Forretress, Sawk, Toedscool, Beedrill, Stonjourner, Dragonair, Bronzong, Falinks, Flamigo, Lunatone | none | none | none |
| Pacifidlog Town | Badge 7 | 5-35 | none | Frillish, Wingull, Wingull, Pelipper, Pelipper | Mantine, Tentacool / Clauncher, Tentacool, Wailmer / Sharpedo, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Entrance | Badge 7 | 5-35 | none | Corsola, Zubat, Araquanid, Golbat, Golbat | Staryu, Tentacool / Clamperl, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room1 | Badge 7 | 28-36 | Zubat, Tyrunt, Gurdurr, Roselia, Sudowoodo, Mudbray, Pupitar, Hakamo-o, Golbat, Mabosstiff, Dreepy, Bastiodon | none | none | none |
| Seafloor Cavern Room2 | Badge 7 | 28-36 | Krokorok, Onix, Gurdurr, Diggersby, Shieldon, Glimmet, Pupitar, Arctibax, Mabosstiff, Toxtricity, Dracozolt, Skuntank | none | none | none |
| Seafloor Cavern Room3 | Badge 7 | 28-36 | Glimmet, Scraggy, Morgrem, Krokorok, Whirlipede, Mawile, Throh, Doublade, Cyclizar, Carbink, Mabosstiff, Toxtricity | none | none | none |
| Seafloor Cavern Room4 | Badge 7 | 28-36 | Pawniard, Nosepass, Scraggy, Naclstack, Dugtrio, Cranidos, Sawk, Hakamo-o, Copperajah, Lycanroc, Cyclizar, Heracross | none | none | none |
| Seafloor Cavern Room5 | Badge 7 | 28-36 | Tinkatuff, Stunky, Pawniard, Nosepass, Mienfoo, Pawmo, Falinks, Hakamo-o, Copperajah, Scolipede, Houndoom, Donphan | none | none | none |
| Seafloor Cavern Room6 | Badge 7 | 28-36 | Haunter, Lileep, Klawf, Pancham, Hitmonlee, Seviper, Thievul, Arctibax, Dracozolt, Druddigon, Bronzong, Hawlucha | Wimpod, Zubat, Zubat, Dracovish, Golbat | Tatsugiri, Tentacool / Wishiwashi, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room7 | Badge 7 | 28-36 | Pawmo, Tinkatuff, Thievul, Stunky, Breloom, Crabrawler, Stunfisk, Gabite, Drampa, Grafaiai, Carbink, Mudsdale | Omanyte, Zubat, Tatsugiri, Golbat, Golbat | Dracovish, Tentacool / Kabuto, Tentacool, Wailmer / Wailmer, Wailmer, Wailmer, Wailmer, Wailmer | none |
| Seafloor Cavern Room8 | Badge 7 | 28-36 | Croagunk, Varoom, Ariados, Roselia, Archen, Throh, Klefki, Grafaiai, Orthworm, Cacturne, Bewear, Copperajah | none | none | none |
| Sootopolis City | Badge 7 | 5-35 | none | Skrelp, Magikarp, Magikarp, Magikarp, Magikarp | Mareanie, Tentacool / Panpour, Magikarp, Magikarp / Magikarp, Magikarp, Gyarados, Gyarados, Gyarados | none |
| Underwater Route 124 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Clamperl, Relicanth, Relicanth | none | none |
| Underwater Route 126 | Badge 7 | 20-35 | none | Clamperl, Chinchou, Drizzile, Relicanth, Relicanth | none | none |
| Meteor Falls 1F 2R | Badge 8 | 33-40 | Lunatone, Bastiodon, Morpeko, Falinks, Stonjourner, Stunfisk, Malamar, Garbodor, Orbeetle, Garganacl, Espathra, Duosion | Bibarel, Golbat, Solrock, Solrock, Solrock | Alomomola, Goldeen / Qwilfish, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 1R | Badge 8 | 33-40 | Hattrem, Malamar, Cacturne, Solrock, Indeedee, Garbodor, Orbeetle, Sandaconda, Corviknight, Ferrothorn, Toxicroak, Drapion | Wugtrio, Golbat, Solrock, Solrock, Solrock | Bruxish, Goldeen / Basculin, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Meteor Falls B1F 2R | Badge 8 | 25-40 | Onix, Lunatone, Bagon, Solrock, Minior, Liepard, Crocalor, Scrafty, Espathra, Revavroom, Duosion, Hattrem | Wugtrio, Golbat, Solrock, Solrock, Solrock | Pyukumuku, Goldeen / Cramorant, Goldeen, Barboach / Dracovish, Arctovish, Whiscash, Golisopod, Whiscash | none |
| Ever Grande City | Badge 8 | 5-35 | none | Tentacool, Wingull, Wingull, Pelipper, Pelipper | Qwilfish, Tentacool / Mantine, Luvdisc, Wailmer / Luvdisc, Wailmer, Corsola, Lapras, Wailmer | none |
| Sky Pillar 1F | Badge 8 | 33-38 | Sableye, Squawkabilly, Emolga, Tropius, Claydol, Chatot, Sigilyph, Unfezant, Kilowattrel, Staraptor, Hattrem, Altaria | none | none | none |
| Sky Pillar 3F | Badge 8 | 33-38 | Squawkabilly, Gothorita, Sigilyph, Vivillon, Claydol, Vespiquen, Corviknight, Scyther, Unfezant, Toucannon, Xatu, Grumpig | none | none | none |
| Sky Pillar 5F | Badge 8 | 33-39 | Sableye, Woobat, Duosion, Oricorio, Claydol, Banette, Kilowattrel, Sigilyph, Unfezant, Altaria, Orbeetle, Scyther | none | none | none |
| Victory Road 1F | Badge 8 | 36-40 | Golbat, Hariyama, Lairon, Loudred, Zubat, Makuhita, Floragato, Aerodactyl, Aron, Whismur, Kilowattrel, Staraptor | none | none | none |
| Victory Road B1F | Badge 8 | 38-42 | Piloswine, Hariyama, Minior, Klang, Skarmory, Corviknight, Cryogonal, Bombirdier, Beartic, Mawile, Glalie, Vanillish | none | none | Graveler, Geodude, Lycanroc, Duraludon, Gligar |
| Victory Road B2F | Badge 8 | 40-44 | Skarmory, Sneasel, Lairon, Piloswine, Bombirdier, Hawlucha, Flamigo, Avalugg, Snorlax, Mawile, Beartic, Cetoddle | Bibarel, Golbat, Quaxwell, Golbat, Golbat | Basculin, Goldeen / Pyukumuku, Goldeen, Barboach / Barboach, Barboach, Whiscash, Whiscash, Whiscash | none |
| Altering Cave | Post-game | 6-16 | Togedemaru, Morpeko, Carbink, Flamigo, Cyclizar, Toxtricity, Hawlucha, Passimian, Zorua, Silicobra, Druddigon, Drampa | none | none | none |
| Artisan Cave 1F | Post-game | 40-50 | Smeargle, Drapion, Amoonguss, Grafaiai, Lycanroc, Passimian, Zoroark, Krookodile, Noivern, Sliggoo, Zweilous, Corviknight | none | none | none |
| Artisan Cave B1F | Post-game | 40-50 | Smeargle, Fraxure, Amoonguss, Durant, Druddigon, Drampa, Sliggoo, Dracozolt, Klang, Magcargo, Muk, Garganacl | none | none | none |
| Desert Underpass | Post-game | 35-45 | Ditto, Whismur, Scolipede, Loudred, Lokix, Ribombee, Lucario, Durant, Galvantula, Golurk, Revavroom, Scrafty | none | none | none |
| Meteor Falls Stevens Cave | Post-game | 33-40 | Golbat, Bronzong, Meowstic, Solrock, Malamar, Oranguru, Excadrill, Espathra, Gothorita, Amoonguss, Metang, Weezing | none | none | none |
| Safari Zone Northeast | Post-game | 33-40 | Aipom, Teddiursa, Audino, Indeedee, Sunkern, Ledyba, Hoothoot, Pineco, Houndour, Miltank, Sawsbuck, Lurantis | none | none | Shuckle, Diggersby, Toedscruel, Drilbur, Crustle |
| Safari Zone Southeast | Post-game | 33-40 | Sunkern, Mareep, Carnivine, Komala, Aipom, Spinarak, Hoothoot, Snubbull, Stantler, Gligar, Sawsbuck, Stoutland | Wooper, Marill, Dondozo, Marill, Quagsire | Magikarp, Goldeen / Magikarp, Goldeen, Remoraid / Goldeen, Remoraid, Remoraid, Remoraid, Octillery | none |
