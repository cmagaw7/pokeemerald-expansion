# Catch Them All: Emerald Expansion Design Doc

Dec 6, 2026 · @Charlie

## Context

No official Pokemon game lets one save catch all 1,025 species. This project builds a personal Emerald ROM hack, on pokeemerald-expansion, where every species is obtainable in Hoenn with modern battle mechanics. Setup steps live in the Setup checklist tab.

## Goals and non-goals

**Goals**

- Every species (Gens 1 to 9) obtainable in one save, no outside trading
- Modern mechanics: Fairy type, physical/special split, modern Exp Share (smarter trainer AI in phase 2)
- One-click launch from a desktop icon
- A custom Pokedex app outside the game (see Pokedex app)

**Phase 2** (after phase 1 ships; designed separately)

- Battle revamp: trainer teams rebuilt with other-gen Pokemon, including the rival's team to fit the new starters
- Trainer AI tiers by trainer importance (below)
- More wild variety: time-of-day encounter tables (built into the expansion) or more slots per table. This also fixes the grass shortage: about 80 grassland families (Rattata, Meowth, Patrat...) only fit in 1 or 2 areas because Hoenn has 228 suitable grass slots
- Early Exp Share from an NPC: in phase 1 the party-wide Exp Share is on from the start. Phase 2 starts it off and has the rival, who gives you 5 Poke Balls in Birch's lab, give you the Exp Share once you have caught 5 Pokemon, to encourage catching and filling the party. Open: what Mr. Stone gives instead of the Exp Share
- Fossil rework: non-Hoenn fossil Pokemon (Omanyte, Kabuto, Aerodactyl, Cranidos, Shieldon, Tirtouga, Archen, Tyrunt, Amaura, and Galar's Dracozolt, Arctozolt, Dracovish, Arctovish) come from revived fossils instead of the wild. Phase 1 places them as wild Pokemon

**Trainer AI tiers.** The expansion ships about 38 individual AI flags, each one behavior, plus a few preset bundles. Its "Smart" preset already includes knowing your moves, abilities and items, so phase 2 defines its own tiers from the flags:

| Tier | For | Flags | Behavior |
| --- | --- | --- | --- |
| 1 | Route trainers | AI\_FLAG\_BASIC\_TRAINER (preset) | Avoids useless moves, goes for KOs, picks sensible moves |
| 2 | Mini bosses, rivals | Tier 1 + SMART\_SWITCHING, SMART\_MON\_CHOICES | Switches out of bad matchups, picks good replacements |
| 3 | Gym leaders | Tier 2 + KNOW\_OPPONENT\_PARTY, ASSUME\_STAB | Knows your team's species and likely attack types |
| 4 | Elite Four, Champion | Tier 3 + OMNISCIENT + AI\_FLAG\_PREDICTION (preset) | Knows your full sets and predicts your switches and moves |

**Non-goals** (things this project deliberately will not do; listing them stops scope creep and tells Claude Code what to leave alone)

- No changes to the existing story or regions. New NPCs, dialogue and events are fine when a feature needs them (see New content log)
- No trainer team or difficulty rebalance (This may be in a phase 2)
- No public release

  ---

**Base decisions**

| Item | Decision |
| --- | --- |
| Base repo | rh-hideout/pokeemerald-expansion (version: \_\_\_) |
| Region | Hoenn (Emerald) |
| Species scope | All 1,025 enabled |
| Platform | mGBA on PC; optional Raspberry Pi player later |

## Requirements

Each requirement is testable; the Testing section says how.

- [ ] Coverage checker reports 1,025 / 1,025 obtainable
- [ ] Every milestone: the ROM builds and the coverage checker runs; if the branch touches the ROM (see Testing), the expansion's test suite passes (`make check`) and the changed feature works in a targeted in-game check
- [ ] Before calling the project done: one normal playthrough to the Champion

## Design

The design splits species by how the player gets them, then covers each method, then the battle config.

### Acquisition methods

Exact counts from PokeAPI species data. Every evolution family needs at least one member in the wild, at the stage that fits the area's level; earlier stages, down to the first form, come from breeding.

| Method | Species | What counts |
| --- | --- | --- |
| First forms, wild or bred | 455 | Every non-legendary first form, including the 27 starters and the 21 species babies evolve into (Pikachu, Togetic, Snorlax and others) |
| Evolution | 457 | Everything that evolves from a first form |
| Breeding only | 19 | Babies: Azurill, Bonsly, Budew, Chingling, Cleffa, Elekid, Happiny, Igglybuff, Magby, Mantyke, Mime Jr., Munchlax, Pichu, Riolu, Smoochum, Togepi, Toxel, Tyrogue, Wynaut |
| Legendary and mythical | 94 | 71 legendary + 23 mythical |
| **Total** | **1,025** |  |

### Wild placement plan

Vanilla Emerald has 124 encounter tables on 116 maps: 95 land (12 slots), 55 surf (5), 53 fishing (10), 6 rock smash (5), 1,975 slots total.

Slot rates and the full area list live in the Placement table tab.

**Approach** (pick one, note why)

| Option | Code change | Pros | Cons |
| --- | --- | --- | --- |
| A. Keep 12/5/10 slots, fill densely | None | Simplest | Crowded areas, some 1% hunts |
| B. Rotating tables (time of day, weekday, story flag) | Moderate | More species per area | Time-of-day tables already built in (OW\_TIME\_OF\_DAY\_ENCOUNTERS) |
| C. More slots per table | Rate tables, selection code, dex area screen | Most capacity | Touches several systems |
| D. New maps / post-game zones | Porymap work | Room to theme | Most content work |

**Chosen:** A for phase 1, because it needs no code changes. Phase 2, alongside a battle revamp that uses other-gen trainer teams: B or C.

**Placement rules**

- Theme: types that fit the environment (Bug and Grass in forests, Fire on Fiery Path, Water types at sea)
- Strength by rarity: common slots hold weaker species; the rare slots (5% and under) hold the strongest, like predators in a real ecosystem
- Wild level = the area's level band (vanilla levels in the Placement table tab)
- Stage by level: each species appears at the stage it would normally be at that level. Example: before Gym 7 (levels about 25 to 35), Litten (evolves at 17) appears as Torracat at about 28; Litten itself comes from breeding Torracat
- Every family appears in the wild at least once; breeding covers earlier stages
- Starters are wild: one generation's set reachable before each gym (8 gyms + post-game = 9 sets), at the stage that fits the level. Hoenn's set (Treecko, Torchic, Mudkip) is no longer a gift, so it must be placed too
- Eevee and Emolga need wild spots: as Birch starters they are only one-of-three per save
- Late-gen species spread across the whole game, not held back, but early areas lean toward Gen 1 to 4 (a score bonus up to Badge 6, strongest at the start). Start to Badge 2 went from 23% to 11% Gen 5 and later; what is left there are families with nowhere else to fit, such as Water types and Gen 6's starter set (feature/pseudo-legendary-placement-CM)
- Minimum rate for any family's only wild source: **4%** (one 4% land slot, or better)

**Placement model (decided).** Built from an analysis of vanilla Emerald's encounters, so new families feel like vanilla ones. Strength is base stat total (BST).

- Vanilla families stay as anchors, in at most 4 areas each, spread over the game (the first area, the last, and evenly between). In each of those areas a vanilla species keeps its most common slot; its other slots go to new families. Example: Route 101 had Wurmple in 5 slots; it keeps one 20% slot. Zubat no longer fills every cave (it was in 23 areas)
- A vanilla family whose best chance anywhere is under 4% (the 1% hunts) keeps that spot and gets a second spot at 4% or more
- Strength ceiling by unlock point: Start 300, Badges 1 to 2: 405, Badge 3 on: 505. Vanilla never puts anything above 505 in the wild; above 505 is allowed only in rare slots (5% and under) from Badge 8 on
- Target strength by unlock point (median of what is placed): Start 230, Badge 1 280, Badge 2 320, Badge 3 330, Badge 4 335, Badge 5 360, Badge 6 370, Badge 7 380, Badge 8 420, post-game 430. Rarer slots aim higher: common +0, uncommon (10%) +20, rare (5%) +80, very rare (4% and under) +130
- Stage by level counts only pure level-up evolutions (gender, time of day or weather splits are fine; friendship, moves or items are not)
- Type fits the area's biome (forest, cave, sea and so on; Fire also fits grassland). Water types go in water slots unless the area suits them; surf and fishing take Water types only, Rock Smash only Rock, Ground or Steel
- Starter sets: in generation order, Kanto before Gym 1 through Paldea before the Elite Four. Set k sits in a rare slot reachable after gym k-2 and before gym k. Starters stop at their middle stage, at the area's level: Sprigatito appears as a level 38 Floragato and evolves on its next level-up. Starters may sit outside their biome (Mudkip in grass is fine)
- Every family gets 3 to 4 areas where there is room: first one spot of 4% or more for each family that needs it, then leftover slots go to families under 3 areas, then up to 4. Extra spots must fit the area's type and stay at 505 or under; any rate is fine, since they are not a family's only source. Slots nothing fits stay vanilla, so seas keep Tentacool and Wingull (there are not enough Water families for every surf and rod slot)
- Not used as an only source: Mirage Tower (it disappears) and Route 130's grass (Mirage Island, a rare daily roll)
- Pseudo-legendaries (three stages ending at 600: Dratini, Larvitar, Bagon, Beldum, Gible, Deino, Goomy, Jangmo-o, Dreepy, Frigibax) only in slots of 5% or less, from Badge 6 on, like the main games, where they are late or rare finds. The one exception is Bagon's vanilla anchor in Meteor Falls (Badge 8, 10%)
- 1% surprises (`FIXED_SLOTS`): Riolu on Route 101, Ditto on Route 103 (early breeding for the lucky), Dreepy in Granite Cave B2F (a dark cave), Gible on Fiery Path (warm caves, like Garchomp's home), Goomy on Route 120 (always raining)
- Hand-placed: Dhelmise on Mt. Pyre 6F (517, over the ceiling but it fits a graveyard), Skwovet line on Route 120, Riolu in Route 101's last 1% slot (a rare surprise on the first route; Lucario's main spot is elsewhere)
- Altering Cave: only its first table (Zubat) is active in the game; the other 8 need Mystery Events, so they are left alone
- Paradox Pokemon and Ultra Beasts are not wild (see Special encounters)

**Placer:** `tools/placement/place_families.py` applies these rules and writes the Placement table; `generate_encounters.py` then writes the JSON. It starts from a snapshot of vanilla's tables (`tools/placement/data/vanilla_wild_encounters.json`), so it can be rerun after a rule change. Hand edits to the table are lost on a rerun: put them in the script's `PINNED_PLACEMENTS` or `FIXED_SLOTS` instead.

Result (feature/wild-placement-CM): all 330 families that needed a spot are placed; 310 of 396 non-starter families are in 3 or 4 areas. Vanilla is about 27% of grass encounters. Outside their biome: Snorlax (accepted) and Riolu (hand-placed). Above 505: 16, all in rare slots from Badge 8 on, plus Dhelmise.

### In-game Pokedex (in progress: feature/hgss-pokedex-CM)

The expansion's HeartGold/SoulSilver-style Pokedex, one config switch (`POKEDEX_PLUS_HGSS` in `include/config/pokedex_plus_hgss.h`): pages for stats, moves (level, egg, TM, tutor) and evolutions with their methods, next to the usual area map. National Dex order (1 to 1,025) from the start instead of the Hoenn list, which hid every non-Hoenn species: `EnableNationalPokedex` runs on a new game and when an older save loads (`src/new_game.c`, `src/overworld.c`). It uses save fields that already exist, so saves stay compatible; Birch's post-game upgrade scene still plays, with nothing left to upgrade. No new save data. Rates, type matchups and route tables are left to the Pokedex app below. Decided: route tables fill in from the Pokedex's seen flag (seen anywhere, wild or trainer battle), not per route, so no new save data; spawn rates are shown.

**Dex upgrades (feature/dex-upgrades-CM, decided 2027-01-01).** One shared entry viewer: Select on a party or PC summary (hinted as "SELECT POKéDEX" on the Info page's PROFILE bar) opens the same entry screen (Info, Area, Stats, Evo, Forms) as picking that Pokemon from the Pokedex list, and B returns to the summary on the same page. Right on the after-catch Pokedex page opens that screen for the new catch, and B goes on to the nickname prompt. Both work for any species, seen or not (a Pokemon in front of you counts as scanned). Up and down between entries is left as the expansion has it. No new save data.

### Pokedex app (in progress: feature/pokedex-app-CM)

A Pokedex that runs outside the game (on the PC or phone, next to the emulator), built from this repo's data so it always matches the ROM. Built as one HTML file: `python3 tools/pokedex_app/build_pokedex.py` writes `build/pokedex/index.html` (see `tools/pokedex_app/README.md`). It lists every species whatever the save has seen (a cheat sheet and a debugging tool), plus every area's spawn table and a Debug tab with the coverage checker's results. Reading the save file to mark seen and caught species is a later option. For each species:

- Where to catch it: areas, method (grass, surf, rod, rock smash), rate and levels, from `wild_encounters.json`; plus gifts, trades and special encounters as they are added
- Evolutions: how and at what level (or item, friendship, trade)
- Moves learned by level, and by TM, tutor and egg
- Types, with weaknesses, resistances and immunities worked out from the type chart
- Base stats and total, abilities (including hidden), egg groups, gender ratio, catch rate, held items

Like a Bulbapedia page, but for this hack's data. Format: a single web page.

### Starter choices (done: feature/starter-choices-CM)

Birch's bag on Route 101 offers **Emolga, Eevee and Pikachu** (left, middle, right) instead of Treecko, Torchic and Mudkip. My pick: Emolga.

- Where: `src/starter_choose.c`, the Emerald side of the `GRASS_STARTER`, `FIRE_STARTER` and `WATER_STARTER` defines (the FireRed side stays as is). The coverage checker already reads these defines
- Treecko, Torchic and Mudkip are not lost: they come back through the wild starter sets (Placement rules) like every other generation's starters
- Rival (changed 2027-01-01): the rival's team is picked from which bag slot you chose (VAR\_STARTER\_MON = 0, 1 or 2), and its starter is one your starter is never super effective against: Emolga gives Swampert, Eevee gives Sceptile, Pikachu gives Blaziken. No story or dialogue change
- Rival team: starter, Manectric (Lightning Rod, joins Route 110 as Electrike), one Kanto and one Johto starter whose types are the two the rival's starter doesn't have (Swampert: Bulbasaur and Cyndaquil lines; Sceptile: Charmander and Totodile lines; Blaziken: Squirtle and Chikorita lines), Geodude early and Trapinch in its place from Route 119 (after the desert opens; Vibrava at 38, Flygon at 45), and Skarmory at Lilycove. Teams grow 1, 3, 5, 5, 6; Lilycove is 43 to 46 so Flygon is at a real level
- Level: same as vanilla (5). Each has an attacking move by then (Emolga: Thunder Shock, Quick Attack), so the first Zigzagoon battle works
- One save gets only one starter, so all three also need another source. Pikachu is already wild (Safari Zone); Eevee and Emolga need wild spots in the placement table. The coverage checker currently counts all three starters (and Eevee's evolutions), so it overstates by up to 8 for whichever two you skip
- If I share the hack later, the three species may change; keep them in one place so that is a three-line edit

**Starter forms (feature/starter-boost-CM).** Birch's bag gives starter forms, like Let's Go's starter Pikachu and Eevee: Starter Emolga, Starter Eevee and Starter Pikachu (`src/starter_choose.c`). Personal choice for my own save; a shared version would drop this.

| | HP | Atk | Def | SpA | SpD | Spe | Total | Ability | Nature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Starter Emolga (new, `SPECIES_EMOLGA_STARTER`) | 55 | 75 | 60 | 75 | 60 | 110 | 435 | Transistor (Electric moves x1.3, stacks with STAB for x1.95); hidden: Motor Drive | Timid |
| Starter Pikachu (expansion) | 45 | 80 | 50 | 75 | 60 | 120 | 430 | Transistor (changed from Static; hidden: Lightning Rod) | Random |
| Starter Eevee (expansion) | 65 | 75 | 70 | 65 | 85 | 75 | 435 | Always Adaptability (STAB x2.0 instead of x1.5); hidden: Anticipation | Random |

- All three are shiny, with 31 IVs in every stat (`GiveBoostedStarter` in `src/battle_setup.c`; the forms also set `perfectIVCount`). The starter-pick screen still shows the normal colors
- Like Let's Go's starters they cannot evolve, breed or be traded. They count as their species in the Pokedex. Wild Pikachu and Eevee still exist, so Raichu and the Eeveelutions stay obtainable
- Starter Emolga's total matches the other two (435), a small step up from Emolga's 428: Speed 103 to 110, and Transistor in place of Static. Normal Emolga keeps Static, including its overworld effect (an Emolga with Static leading the party makes Electric-type encounters more likely)
- Growth rate: Medium Slow, like the real starters (Pikachu, Eevee and Emolga are normally Medium Fast). It needs less exp than Medium Fast until level 68, so the starter levels a bit faster through the story
- Adding the species does not change the save layout: the only save array sized by species count (DexNav search levels) is turned off
- Balance: each starter's own-type moves hit at about x2: Transistor plus STAB is x1.95 (Emolga, Pikachu), Adaptability is x2.0 (Eevee). Wild Pikachu and Eevee are unchanged
- Partner moves (from Let's Go), in three groups that follow Let's Go's three partner tutors (Cerulean, Celadon, Fuchsia), placed at Emerald's Gym 2, 4 and 5 levels (`src/data/pokemon/level_up_learnsets/catch_them_all.h`), added to each species' Gen 9 list:
  - Starter Pikachu: Zippy Zap 18, Floaty Fall 26, Splishy Splash 30
  - Starter Eevee: Bouncy Bubble 18, Buzzy Buzz 18, Sizzly Slide 19; Glitzy Glow 26, Baddy Bad 27; Sappy Seed 30, Freezy Frost 31, Sparkly Swirl 31 (one type each, like Eevee's evolutions)
- Starter Emolga's moves: Emolga's Gen 9 list plus, at Starter Pikachu's levels for the special Electric moves: Thunder Shock 1 (was 15), Electro Ball 12, Pika Papow 20, Splishy Splash 30, Discharge 32 (was 50), Thunderbolt 36, Thunder 44; special Flying moves Air Slash 26 and Hurricane 46; and moved: Acrobatics 16 (was 25), Charge 18 (was 20), Spark 19 (was 30). Starter Pikachu's Spark is at 19 (was 20)
- Friendship moves at level 20 for all three: Pika Papow (Pikachu, Emolga), Veevee Volley (Eevee)

**Decided:** the rival keeps vanilla teams. The new trio has no type triangle to counter, and Emolga does not evolve, so a matching rival would be a weak final fight. Revisit with the phase 2 battle revamp.

### Special encounters

**Legendaries and mythicals (94)**

| Species | Location | Method (static, gift, event NPC) | Unlock condition | Level |
| --- | --- | --- | --- | --- |
| Rayquaza | Sky Pillar | static (vanilla) | Story | 70 |
|  |  |  |  |  |

**Post-game legendaries:** undecided. One option: static encounters that respawn after beating the Elite Four.

**Paradox Pokemon and Ultra Beasts (31 species)** are not wild; they belong to the legendaries milestone. In their own games, Ultra Beasts are one-time post-game encounters (Ultra Sun and Ultra Moon add repeatable ones through Ultra Wormholes; Poipole is a gift), and paradox Pokemon live only in Area Zero, the endgame crater (the six DLC ones are one-time encounters). Species: Nihilego, Buzzwole, Pheromosa, Xurkitree, Celesteela, Kartana, Guzzlord, Poipole, Naganadel, Stakataka, Blacephalon, Great Tusk, Scream Tail, Brute Bonnet, Flutter Mane, Slither Wing, Sandy Shocks, Iron Treads, Iron Bundle, Iron Hands, Iron Jugulis, Iron Moth, Iron Thorns, Roaring Moon, Iron Valiant, Walking Wake, Iron Leaves, Gouging Fire, Raging Bolt, Iron Boulder, Iron Crown.

**Legendaries plan (feature/legendaries-CM), decided so far (2026-12-30):** each group appears its own way.

- **Roamers:** the legendaries that roamed in their own games roam Hoenn like Latias and Latios, plus Uxie and Azelf to keep the lake trio together: Articuno, Zapdos, Moltres, Raikou, Entei, Suicune, Uxie, Mesprit, Azelf, Cresselia, Tornadus, Thundurus. Released in waves by generation (Gen 1 birds, Gen 2 beasts, Gen 4 lake trio and Cresselia, Gen 5 Tornadus and Thundurus); the next wave appears once every roamer of the current wave is caught. Encounter chance stays vanilla (1 in 4 wild encounters on the roamer's route). The first wave starts in phase 2 (see Post-game phases); each wave comes with a POKéNAV news flash. A knocked-out roamer heals and keeps roaming (decided 2026-12-30), so only catching moves the waves on; Raikou and Entei are also never met while surfing. Only those that fly or walk on water roam sea routes; Raikou and Entei stay on land. Needs more concurrent roamers (`ROAMER_COUNT`), a save layout change that is accepted; `FREE_MYSTERY_GIFT` frees the room (real Mystery Gift is not used).
- **Ultra Beasts:** Ultra Wormholes in phase 2. One wormhole is open at a time on a route; entering it meets an uncaught Ultra Beast; when it is caught or defeated the next opens on another route at once, and a Mossdeep Space Center scientist says where. After all are caught, wormholes keep giving random Ultra Beasts. Poipole is a level 40 gift from the Space Center scientist the first time you come back from a wormhole (in Ultra Sun and Ultra Moon the Ultra Recon Squad gives it after Ultra Necrozma).
- **Mythicals:** gifts from the Mystery Gift deliveryman on the 2nd floor of any Pokemon Center, who appears when a gift is waiting. First idea, superseded by Mythical slots below: each gym badge and each Elite Four battle (4 members plus Champion Wallace) gives a mythical matching that trainer's type, at the level of that trainer's strongest Pokemon; Pokedex milestones (every 100) give the rest, the weak ones first (Meltan at 100, Manaphy Egg at 200). Meltan evolves into Melmetal at level 40 (new; in the main games only through Pokemon GO). Phione comes from breeding Manaphy. Mew, Deoxys, Ho-Oh and Lugia: a Lilycove Harbor sailor gives the Old Sea Map, Aurora Ticket and Mystic Ticket after the Champion, for Faraway Island, Birth Island and Navel Rock (existing Emerald maps). Slot table: proposed, to confirm.
- **Paradox Pokemon:** time rifts, the same system as the Ultra Wormholes: a rift gives one uncaught ancient or future paradox Pokemon, then the next opens elsewhere. Filling a post-game route's table with them was rejected (it would crowd out what lives there).
- **Mythical slots (decided):** Pokedex milestones 100 Meltan, 200 Manaphy Egg, 300 Diancie, 400 Darkrai, 500 Hoopa, 600 Genesect, 700 Magearna, 800 Zarude, 900 Pecharunt, 1000 Arceus. First win of each post-game gym leader rematch, type-matched: Roxanne Jirachi (so the Shiny Charm needs only one rematch), Brawly Marshadow, Wattson Zeraora, Flannery Victini, Norman Meloetta, Winona Shaymin (with Gracidea), Tate and Liza Celebi, Juan Keldeo; first Champion win: Volcanion. Gift level: that trainer's strongest Pokemon in the battle won; a Pokedex milestone gift comes at the level of the player's strongest party Pokemon. The Shiny Charm also comes from the deliveryman. The Elite Four members give none. No mythical before the Elite Four except through Pokedex milestones.
- **Gym rematches in order (decided):** after the Champion, Roxanne is ready for a rematch; each rematch win makes the next leader ready (Brawly, Wattson, ... Juan), instead of vanilla's random Match Call timing.
- **Shiny Charm (decided):** given when every Gen 3 species (#252-386, all 135, legendaries and mythicals included) is caught. The latest are Kyogre and Groudon (Marine and Terra Cave, post-game), the two Latis, Deoxys (Aurora Ticket) and Jirachi (Roxanne rematch).
- **Latias and Latios:** vanilla Emerald gives only one: the TV report after the Champion starts the one you name roaming, and the other waits on Southern Island, reached only with the Eon Ticket (a real-event item). Decided: the Lilycove Harbor sailor also gives the Eon Ticket, so the sailor gives four tickets after the Champion (Eon Ticket, Old Sea Map, Aurora Ticket, Mystic Ticket). The coverage checker wrongly counts both Latis from `src/roamer.c` today; fix it to count one roamer plus Southern Island.
- **Post-game phases (decided 2026-12-30):** each kind of legendary gets its own stage, not mixed together.
  - Phase 1, after the first Champion win: the Emerald legendaries (event tickets, Lati, Kyogre, Groudon, Regis), the gym rematches in order with their mythical gifts, the Shiny Charm.
  - Phase 2 (`FLAG_LEGENDS_PHASE_2`), set at the Hall of Fame on a Champion win once all 8 first gym rematches are won: the roamer waves (news flash after the first wild battle), Ultra Wormholes, time rifts, the Space Center rift scientist, the Type: Null gift, the Dewford Kubfu master and the static legendaries below.
  - From the moment all 8 first gym rematches are won, the Elite Four and Champion are 12 levels higher (Sidney 58-61 up to Wallace 67-70); same Pokemon. Volcanion still comes at the first win's level (58).
  - Pokedex milestone mythicals stay tied to the catch count.
- **Remaining 49 legendaries (decided 2026-12-30):** extend the existing systems where they fit; the rest are static encounters in empty post-game rooms, one group per place. A rotating shrine was rejected.
  - Existing systems: Enamorus joins roamer wave 4 with Tornadus and Thundurus. Landorus appears in the Desert Underpass once all three are caught. The Ultra Wormhole gives Necrozma (level 70) once every Ultra Beast is caught, then two Cosmog (level 5; Solgaleo by day, Lunala by night at 53). The time rift gives Koraidon and Miraidon once every paradox Pokemon is caught, then Terapagos (level 70). The deliveryman gives Type: Null (Silvally by friendship). A Dewford black belt gives two Kubfu and shows the Scroll of Darkness or Scroll of Waters (Single or Rapid Strike Urshifu).
  - Static encounters, level 70, one-time; a knocked-out one stays until caught: Mewtwo in Altering Cave; Dialga and Palkia at the Mt. Chimney summit (a mountaintop like Spear Pillar); Giratina at the Mt. Pyre summit; Heatran in Magma Hideout 4F; Regigigas in the Sealed Chamber once Regirock, Regice and Registeel are caught, then Regieleki and Regidrago there; Kyurem in the Shoal Cave ice room; Reshiram in Scorched Slab; Zekrom in New Mauville; Cobalion in Artisan Cave, Terrakion in Victory Road, Virizion in Safari Zone Northeast; Xerneas in Petalburg Woods, Yveltal in Seafloor Cavern (Kyogre's old room), Zygarde in Cave of Origin B1F; Tapu Koko at the Battle Frontier, Tapu Lele in Mossdeep, Tapu Bulu in Sootopolis, Tapu Fini in Pacifidlog (a village on rafts, not an island; kept for the Water type); Ting-Lu in Granite Cave, Wo-Chien in Rusturf Tunnel, Chi-Yu in Fiery Path, Chien-Pao in the Abandoned Ship hidden rooms; Zacian and Zamazenta on Route 120; Eternatus in Meteor Falls (it came on a meteor); Calyrex, Glastrier and Spectrier on Route 113 (ash like Crown Tundra snow); Okidogi, Munkidori and Fezandipiti on Route 119, then Ogerpon there.
  - Table: `sStaticLegends` in `src/catch_them_all_legends.c`; each has its own hide flag (`FLAG_HIDE_LEGEND_*`), refreshed on every map load.
  - Reached 1025/1025 in the coverage checker.
- **No repeat legendaries (decided 2026-12-31):** each legendary can be caught once per save, as in the main series. A post-1025 device that spawns legendaries again was dropped: shiny hunting was its only use, and soft resets cover that.

**Shinies:** every species has shiny sprites. **Decided:** base odds raised from 8 in 65,536 (1 in 8,192, vanilla Gen 3) to 64 in 65,536 (**1 in 1,024**) so shinies show up in normal play; `SHINY_ODDS` in `include/constants/pokemon.h` (no config switch exists). May be tuned later. Applies to wild Pokemon, eggs, gifts and starters; trainer Pokemon are never randomly shiny (only if their party entry says `Shiny: Yes`). The Shiny Charm adds 2 extra rolls on top. Changing the odds mid-save does not change the save layout, but flips the shininess of a few existing Pokemon (about 7 in 1,024 when going from 8 to 64), because each Pokemon stores shininess relative to the threshold. The starter preview shows normal colors; a shiny starter only shows when it is sent out. Static legendaries can be shiny hunted by resetting to a save state before the encounter, so hunting never blocks catching.

**Breeding.** The Day Care breeds any two compatible Pokemon, or one with Ditto, into an egg of the family's first form. It supplies every first form not placed in the wild, plus the 19 babies. Babies need no incense (P\_INCENSE\_BREEDING is Gen 9). Ditto stays where vanilla has it (Desert Underpass, post-game): of the 86 species that come only from breeding, only Tyrogue needs Ditto (the Hitmon family is male-only), so Tyrogue waits until after the Champion.

- Babies: no incense needed. The expansion's default (P\_INCENSE\_BREEDING, Gen 9 rule) hatches the baby from any family member's egg
- Ditto must be catchable: genderless species can only breed with it
- Species that cannot breed (legendaries, mythicals, a few others) need a direct source

**Hatching.** An egg in the party loses one cycle every 128 steps (Gen 8+ setting, already the default); it hatches at zero. Steps to hatch = egg cycles x 128. Example: a Litten egg has 15 cycles, so 1,920 steps. A party Pokemon with Flame Body or Magma Armor removes 2 cycles per 128 steps, halving that.

**Egg incubator (decided 2026-12-31, feature/egg-incubator-CM).** A key item (Egg Incubator) that holds 3 Eggs outside the party, so hatching does not cost party slots. The Day-Care Man on Route 117 gives it right after your first Egg from him. Use it from the bag (or Select) to put a party Egg in or take one out; each slot shows the summary screen's hatch hint. When your party is full, the Day-Care Man puts a new Egg straight into a free slot. Incubator Eggs hatch at the same pace as party Eggs (one cycle per 128 steps; a Flame Body or Magma Armor Pokemon in the party doubles it for both). A ready Egg plays the normal hatch scene and joins the party; if the party is full it goes to the PC after the scene (with a message), and if the PC is full too it waits, ready, in the incubator. Save data: 3 BoxPokemon (240 bytes) in SaveBlock3, which goes from 4 to 244 bytes; existing saves need a new game. Code: `src/catch_them_all_incubator.c`, scripts in `data/scripts/catch_them_all_items.inc`, tests in `test/catch_them_all_incubator.c`.

### Evolutions and trading

All 457 evolved species, grouped by their easiest evolution method (PokeAPI data). Most need nothing new.

| Method | Species | Examples | Plan | New code? |
| --- | --- | --- | --- | --- |
| Level up | 320 | Most | Works as is | No |
| Stone or item, used from the bag | 74 | Ice Stone, Dawn Stone, Linking Cord | Make every item obtainable (shop or item ball) | Data only |
| Knows a move | 12 | Mamoswine, Tangrowth | Make sure the move is learnable | Data only |
| Time of day | 10 | Espeon, Umbreon, Lycanroc | Built in (real-time clock + time conditions) | No |
| Trade with held item | 9 | Kingdra, Politoed, Milotic | Use the item from the bag (I\_USE\_EVO\_HELD\_ITEMS\_FROM\_BAG); item obtainable | No (config) |
| Level + condition | 9 | Goodra (rain), Pangoro (Dark type in party); Malamar is a plain level 30 evolution in the expansion | Check each in the expansion | Check |
| Friendship | 6 | Crobat, Blissey, Sylveon | Built in | No |
| Trade | 4 | Conkeldurr, Gigalith, Escavalier, Accelgor | Linking Cord from the bag; Karrablast and Shelmet only by the trade NPC | Linking Cord: data only. NPC: yes |
| Location | 1 | Runerigus | Point its map condition at a Hoenn map | Data only |
| One-off special | 12 | Shedinja, Kingambit, Gholdengo, Annihilape | Check each in the expansion | Check |

**Decided:** every item evolution is used from the bag, like a stone. Held-item trade evolutions (Metal Coat on Onix, Dragon Scale on Seadra) use I\_USE\_EVO\_HELD\_ITEMS\_FROM\_BAG; the expansion's species data already lists an item-use evolution next to each trade one. Classic trade evolutions (Kadabra, Machoke, Graveler, Haunter, Boldore, Gurdurr, Phantump, Pumpkaboo) use the Linking Cord, which the expansion already supports; it only needs a source in Hoenn. Level-based replacements were considered and rejected: they would mean editing expansion species data, while the Linking Cord needs no code.

**Trade NPC (decided, built):** only Karrablast and Shelmet need it, because they evolve only when traded for each other and no item covers them. A bug catcher in the Route 111 rest house (next to where both spawn, Badge 3) evolves every Karrablast and Shelmet in your party once you have at least one of each: your exact Pokemon, with the normal evolution scene, no real swap. Built as a new script trigger, `EVO_TRIGGER_SHELL_SWAP`, added to both species next to the trade evolution.

**Backup:** self-trading over mGBA link.

### Difficulty (decided 2026-12-31, feature/difficulty-CM)

Why: the party-wide Exp. Share gives every Pokemon that battled full Exp. and every other party Pokemon 50% (`B_SPLIT_EXP` Gen 6+, so it is not split), plus catch Exp., so the party out-levels vanilla trainers (a level 33 starter before Wattson's 24).

- **One level scale, k = 1.14.** Every level becomes round(1.14 x vanilla): all trainers in `src/data/trainers.party`, all wild slots (the generator applies `LEVEL_SCALE` to the frozen vanilla levels), and scripted encounters (Kyogre, Groudon, Rayquaza, Lugia, Ho-Oh 80; Regis 46; Latios and Latias 57 on Southern Island, 46 roaming; Mew, Deoxys 34; Sudowoodo 46; Kecleon, Electrode 34; Voltorb 29). Gift Pokemon keep their levels. Top levels: Roxanne 17, Brawly 22, Wattson 27, Flannery 33, Norman 35, Winona 38, Tate & Liza 48, Juan 52, Elite Four 52-66, phase 2 rerun 64-78.
- **Phase 2 encounters above the rerun:** static legendaries and rift finales 80 (`LEGEND_LEVEL`), Ultra Beast and paradox rifts 70 (`RIFT_LEVEL`), roamer waves 60 (`ROAMER_WAVE_LEVEL`).
- **Soft level cap** (`include/config/caps.h`: `EXP_CAP_SOFT`, `LEVEL_CAP_FLAG_LIST`). The cap is exactly the top level among the big fights before the next badge (gym leader, rival, Aqua and Magma leaders): 17, 22, 27, 33, 35, 40 (the Route 119 rival, fixed 2027-01-01; it was 38, Winona, which put players under the rival), 48, 52, then the Champion (66), then the phase 2 rerun (78) until phase 2 opens, then none. At the cap a Pokemon gets 1/4 Exp., then 1/8, 1/16, 1/32, and 1/64 at 4 or more levels over. Caps live in `sLevelCapFlagMap` (`src/caps.c`); `python3 tools/difficulty/check_level_caps.py` checks them against the teams.
- **Teams:** only big fights change (gym leaders, Elite Four, Champion, rival, Aqua and Magma admins and bosses); route trainers keep their teams with the new levels. Gen 1-3 species only. Light edits, not new teams: replace duplicates, swap a weak Pokemon for a stronger one of the same type, add Pokemon to reach 5-6 on leaders. A Pokemon added to a team is never above that team's ace. The rival's team is built around one final team and grows over the game: Pokemon stay and evolve, and one is swapped only where a real player would swap it. Teams reviewed and built 2026-12-31 (gym leaders 4-6 Pokemon, Elite Four and Champion 6, rival adds Taillow and Shroomish and grows to 6 by Lilycove, Aqua and Magma leaders +1-2). Big fights (all gym leader battles and rematches, Elite Four, Champion, Steven, rival, Wally, Aqua and Magma leaders and admins) use the `Smart Trainer` AI: it switches out of bad matchups (mostly a 50% chance, never for matchups in doubles), picks its next Pokemon by matchup and knows the player's moves. Route trainers keep their AI. Switch chances: `include/config/ai.h`.

### Battle mechanics config

The expansion already defaults every mechanic to the latest generation's behavior. There is no single damage-formula switch: crit rate, crit damage, burn damage and so on are each their own setting, over 200 in `battle.h`, all set to GEN\_LATEST. Plan: keep the defaults and record only what changes.

| Mechanic | Setting | Default | Decision |
| --- | --- | --- | --- |
| Fairy type | Always on in the expansion | On | Keep |
| Physical/special split | B\_PHYSICAL\_SPECIAL\_SPLIT | Latest (split on) | Keep |
| Damage mechanics | Many B\_\* settings | Latest | Keep |
| Exp for every Pokemon sent out | B\_SPLIT\_EXP | Latest (each gets full exp) | Keep |
| Exp Share as a key item (benched Pokemon get a share, battlers get more) | I\_EXP\_SHARE\_ITEM, I\_EXP\_SHARE\_FLAG | GEN\_5 (old held item) | **Done:** GEN\_6, on/off stored in FLAG\_UNUSED\_0x264. The flag is set at new game (`src/new_game.c`), so the whole party gets exp from the first battle; Mr. Stone's Exp. Share (Rustboro, after Steven's letter) becomes the off/on switch (feature/exp-share-default-on-CM). Saves started before this keep the flag off until the Exp. Share is used |
| Exp on catch | B\_EXP\_CATCH | Latest (on) | Keep |
| Day/night and time of day | OW\_TIMES\_OF\_DAY, OW\_ENABLE\_DNS | On | Keep |
| Held-item evolutions from the bag | I\_USE\_EVO\_HELD\_ITEMS\_FROM\_BAG | Off | **Done:** on (Metal Coat, Electirizer and the like work like stones) |
| Trainer AI | Per-trainer AI flags | Vanilla trainers | Keep until phase 2 |
| Shiny odds | SHINY\_ODDS (constant, not a config) | 8 (1 in 8,192) | **Done:** 64 (1 in 1,024) |
| Forget HMs (as in Gen 7 on: an HM move can be replaced like any other move) | P\_CAN\_FORGET\_HIDDEN\_MOVE (`include/config/pokemon.h`) | FALSE | **Done:** TRUE (feature/dex-upgrades-CM) |
| Battle status screen (L on the battle menu) shows the opponent's exact ability and held item | B\_INFO\_OPPOSING\_INFORMATION | FALSE | Keep FALSE (that would be a cheat). Instead it lists the species' possible abilities, and Select switches the right panel to a scan: base stats and total, and the types that hit it for 4x, 2x, 1/2x, 1/4x and 0x from its current types (feature/dex-upgrades-CM) |
| Reusable TMs (a TM is not used up, as in Gens 5 to 8) | I\_REUSABLE\_TMS (`include/config/item.h`) | FALSE | **Done:** TRUE (feature/reusable-tms-CM). With hundreds of species, one TM should teach every one of them. Only item data changes, not the save layout. Side effects: the Move Relearner can also reteach TM moves; a shop will not sell a TM you already own, and TMs cannot be sold or tossed |

Trainer AI tiers are defined under Phase 2.

**Flags and vars claimed** (spare save flags this hack uses; check here before taking another)

| Flag | Used for |
| --- | --- |
| FLAG\_UNUSED\_0x264 | Exp Share on/off (I\_EXP\_SHARE\_FLAG) |

Using a spare flag does not change the save layout: the flag array is already in the save.

### New content log

Every NPC, item source, event or line of dialogue the hack adds. Add a row whenever a feature needs one.

| Content | Why | Status |
| --- | --- | --- |
| Trade NPC | Karrablast and Shelmet only (every other trade evolution uses an item from the bag) | Done (feature/trades-and-tourists-CM): Route 111 rest house bug catcher |
| Starter choices | Birch's bag offers Emolga, Eevee and Pikachu instead of Treecko, Torchic and Mudkip | Done (feature/starter-choices-CM) |
| Linking Cord source | Classic trade evolutions without trading; single use. One item ball in Fiery Path (behind the Strength boulders, near TM Toxic) | Done (feature/item-sources-CM) |
| Riolu hint NPC | New Bug Catcher near the top of Route 101 (10,8; at 7,2 he popped in on screen as you entered from Oldale, at 3,8 he trapped you in the pocket below the ledge): describes a little blue pup with a black mask that stands on two legs, without naming Riolu (the route's 1% slot) | Done (feature/riolu-hint-CM) |
| Stronger trainers and soft cap | All levels x1.14, soft cap at each big fight's top level; big-fight teams strengthened (see Difficulty) | Done (feature/difficulty-CM) |
| Egg Incubator | New key item (3 Egg slots, menu from the bag). The Day-Care Man gives it with your first Egg ("Oh, and take this along, too..."), and puts new Eggs in it when your party is full. A hatched Pokemon that does not fit goes to the PC with a message | Done (feature/egg-incubator-CM) |
| Legendary and mythical encounters | Most of the 94 have no Hoenn encounter; each needs a spot, event or story hook | Done (feature/legendaries-CM): see Legendaries plan |
| Regional-form sources | 10 Pokedex entries evolve only from a regional form: Perrserker, Sirfetch'd, Mr. Rime, Cursola, Obstagoon, Runerigus (Galarian), Overqwil, Sneasler, Basculegion (Hisuian / White-Striped), Clodsire (Paldean). Decided: three tourists at Lilycove Harbor change your own Pokemon into the regional form in place (Item and form sources tab) | Done (feature/trades-and-tourists-CM) |
| Script-trigger evolutions | Kubfu (scroll towers) and similar need a trigger object placed on a map | Open |
| Item sources | Evolution items missing in vanilla Hoenn: 39 missing, with a proposed Hoenn spot for each in the Item and form sources tab | Done (feature/item-sources-CM) |
| Evolution stones at Lilycove | The 3F vitamin clerk of the Lilycove Department Store also sells Fire, Water, Leaf, Thunder, Moon, Sun, Ice, Shiny, Dusk and Dawn Stones (Badge 6) | Done (feature/item-sources-CM) |
| Linking Cord description | Bag text now says what it does: "Use on a Pokémon that evolves by trade to evolve it." | Done (feature/item-sources-CM) |
| Winstrate Sweet | Vicky in the Winstrate house gives a Strawberry Sweet once | Done (feature/item-sources-CM) |
| Devon Upgrade scientist | New scientist on Devon 3F: "almost done" with an evolution device before the Exp. Share, gives the Upgrade after | Done (feature/item-sources-CM) |
| Flower shop perfume maker | New NPC in the Pretty Petal Flower Shop gives a Sachet | Done (feature/item-sources-CM) |
| Post-game evolution item clerk | New clerk on Lilycove Department Store 3F; after the Elite Four she sells more of each one-copy evolution item the player has already found | Done (feature/item-sources-CM) |
| Mt. Pyre old women | Two new old women visiting graves: 2F gives an Unremarkable Teacup, 3F a Cracked Pot | Done (feature/item-sources-CM) |
| Berry Master's apples | The Berry Master gives Tart, Sweet and Syrupy Apples once | Done (feature/item-sources-CM) |
| Victory Road hiker | New hiker on Victory Road B1F gives a Metal Alloy after the player is Champion | Done (feature/item-sources-CM) |
| Gimmighoul coins | Five coin piles on Mt. Pyre; wild Gimmighoul drop 30 to 60 coins (1 in 10: 100) when beaten or caught, with a message after the battle | Done (feature/item-sources-CM) |
| Early stone balls | Six new item balls give one early stone each (Water, Leaf, Sun, Dawn, Shiny, Dusk); see Item and form sources | Done (feature/item-sources-CM) |
| Starter forms | Birch's bag gives Starter Emolga (new species: Speed 110, Transistor), Starter Eevee and Starter Pikachu; all shiny with perfect IVs, Emolga Timid | Done (feature/starter-boost-CM) |
| National Dex from the start | The Pokedex lists all 1,025 species in National order from the beginning; older saves switch on load | Done (feature/hgss-pokedex-CM) |
| Route 111 bug trader | New bug catcher in the Route 111 rest house evolves Karrablast and Shelmet when you bring one of each | Done (feature/trades-and-tourists-CM) |
| Regional tourists | Three new tourists at Lilycove Harbor (Galar gentleman, Hisui expert, Paldea student) change your own Pokemon into its regional form, as often as you like | Done (feature/trades-and-tourists-CM) |
| Desert Ruins cursed tablet | New tablet on the Desert Ruins entrance wall evolves a Galarian Yamask that has taken 49+ damage into Runerigus | Done (feature/trades-and-tourists-CM) |
| Starter follower | Only the starter follows the player in the overworld (HGSS-style followers, `OW_FOLLOWERS_ENABLED`), whenever it is in the party and not fainted, even if it is not the lead. Shiny like the starter. Species kept in VAR_STARTER_FOLLOWER_SPECIES (was VAR_UNUSED_0x404E); older saves fill it on load | Done (feature/starter-follower-CM) |
| Bigger Items pocket | Items pocket holds 100 kinds of item instead of 30. Changes the save layout: needs a new save. With the legendaries branch's FREE_MYSTERY_GIFT, SaveBlock1 is 15,084 of 15,872 bytes | Done (feature/bigger-bag-CM) |
| Exp Share on at new game | Party-wide exp from the first battle; Mr. Stone's Exp. Share turns it off and on | Done (feature/exp-share-default-on-CM) |
| Roamer waves | Thirteen legendaries (Enamorus added) roam in four waves in phase 2 (see Legendaries plan), with a POKéNAV news flash when a wave starts | Done (feature/legendaries-CM) |
| Mythical deliveryman | The Pokemon Center 2F Mystery Gift deliveryman appears whenever a mythical gift or the Shiny Charm is waiting, and hands them over | Done (feature/legendaries-CM) |
| Ordered gym rematches | After the Champion the gym leaders are ready for rematches one at a time, in gym order | Done (feature/legendaries-CM) |
| Melmetal by level | Meltan evolves into Melmetal at level 40 | Done (feature/legendaries-CM) |
| Ticket sailor | New sailor at Lilycove Harbor gives the Eon Ticket, Old Sea Map, Aurora Ticket and Mystic Ticket after the Champion | Done (feature/legendaries-CM) |
| Ultra Wormholes and time rifts | One of each open at a time on eight routes (103, 110, 113, 114, 116, 119, 120, 123), level 60 Ultra Beasts and paradox Pokemon | Done (feature/legendaries-CM) |
| Phase 2 legendaries | 36 static legendaries on post-game maps (see Legendaries plan), shown with their overworld sprites | Done (feature/legendaries-CM) |
| Dewford Kubfu master | New black belt in Dewford gives two Kubfu in phase 2 and shows the Scroll of Darkness or Waters | Done (feature/legendaries-CM) |
| Stronger Elite Four rerun | Elite Four and Champion +12 levels once all first gym rematches are won | Done (feature/legendaries-CM) |
| Space Center rift scientist | New scientist on Mossdeep Space Center 1F says where the rifts are, gives Poipole (level 40) after the first wormhole, sells Beast Balls | Done (feature/legendaries-CM) |
| Galarian Meowth Pokedex entry | The entry reads "Looks like Keithen." (a joke for a friend; asked for by the owner) | Done |
| Pokedex entry from the summary and after a catch | Select on a summary, or Right on the catch page, opens the full Pokedex entry (see In-game Pokedex) | Done (feature/dex-upgrades-CM) |
| Battle status scan | Possible abilities of the opposing Pokemon; Select shows base stats and damage taken (see Battle mechanics config) | Done (feature/dex-upgrades-CM) |
| Upside-down trick for Malamar | Not needed: the expansion already evolves Inkay at level 30, no flip. Optional joke item that flips the screen | Optional |

## Alternatives considered

| Option | Why not chosen |
| --- | --- |
| Plain pret pokeemerald | Only Gens 1 to 3 and old mechanics |
| FireRed base | Expansion's FRLG support is newer; Emerald has more spots for legendaries (can build FRLG later from the same repo) |
| Play Emerald Imperium | Difficulty-focused hack; no control over placement, trades or events |
| Wild slot approach | See the approach table in Wild placement plan |

## Testing

Nothing guarantees zero crashes; the goal is to catch breakage early and cheaply. Three layers, cheapest first:

1. Every change: build succeeds and the coverage checker runs. If the change touches the ROM, the expansion's built-in test suite also passes (`make check`, thousands of automated battle and engine tests; slow).
2. Every feature that touches the ROM: a targeted in-game check. Load a save state near the change, or use the expansion's debug menu to warp and give items, and test only that feature (for example, walk Route 101 and see the new encounters).
3. Once at the end: a normal playthrough, which is just playing the game.

**Does a branch touch the ROM?** It does not only when every changed file is in this list; anything else counts as touching the ROM. Check with `git diff --name-only master...HEAD`.

- `docs/`, and Markdown files anywhere (`*.md`)
- Our own Python tools: `tools/coverage_checker/`, `tools/placement/` (the generator script itself; the `wild_encounters.json` it writes is ROM)
- `play.sh`, `.gitignore`, `.claude/`

Why a list of safe files rather than a list of ROM folders: most of the repo ends up in the ROM (`src/`, `include/`, `data/`, `graphics/`, `sound/`, the Makefile, and even C tools in `tools/` such as `gbagfx` that convert assets during the build). If in doubt, run the tests. Example: a branch that only edits `coverage_checker.py` and `Design.md` skips `make check`; a branch that changes one line in `include/config/item.h` runs it.

**Coverage checker** (Python script, proves every species is obtainable)

Built: `tools/coverage_checker/coverage_checker.py`. Baseline on vanilla expansion: **239 / 1,025** obtainable (242 with trade evolutions, 246 adding event-ticket islands). The first version reported 256: it counted FireRed's item balls and in-game trades, which share files with Emerald (fixed in bugfix/coverage-checker-sources-CM). It also counts items held by catchable wild Pokemon (Metal Coat from Magnemite) and lists the items whose only source is a held item. Flags: `--allow-trade-evolutions`, `--include-event-maps`, `--starter <name>`, `--json <file>`.

After wild placement (feature/wild-placement-CM): **826 / 1,025**. That undercounted macro-built species and overcounted starters and evolution stones; fixed in bugfix/coverage-checker-forms-CM, now **850 / 1,025** (860 with trade evolutions):

- Macro-built species and forms are parsed (Scatterbug, Flabébé, Minior, Mimikyu, Basculin, Unown and others): +30
- Only the chosen starter counts (`--starter`, default Emolga); Pikachu and Eevee are wild anyway
- Hoenn location evolutions count (Leafeon in Petalburg Woods, Glaceon and Crabominable in Shoal Cave's Ice Room, Magnezone, Probopass and Vikavolt in New Mauville)
- Item supply is counted: an evolution uses up its item, so two species cannot share one stone. Fire, Water, Thunder and Leaf Stones exist 3 times each (an item ball plus two shards for the Route 124 treasure hunter); 8 species go without: Vaporeon, Ludicolo, Simipour (Water), Shiftry, Simisage (Leaf), Simisear, Scovillain (Fire), Bellibolt (Thunder). Moon and Sun Stones are unlimited through Pickup. See Item and form sources

**Inputs**

- `src/data/wild_encounters.json` (wild species)
- Map scripts: gifts, static encounters, in-game trades
- Species evolution data in the repo
- PokeAPI species CSV (the 1,025 checklist)
- Items: Hoenn map items, gifts and marts, shared scripts (not `*_frlg.inc` or `debug.inc`), the Route 124 shard trader, Pickup, and wild Pokemon held items; finite sources are counted (one per item ball, hidden item or gift)

**Logic**

1. Seed set S = species from wild, gift, static and trade sources.
2. Repeat: add every species whose pre-evolution is in S and whose evolution method is marked reachable. Evolutions that use up a limited item wait until nothing else grows S, then take one copy each.
3. Breeding: for every family with a breedable member in S, add the earlier stages and the family's baby (if its incense is obtainable).
4. Stop when S stops growing.

**Output:** count obtainable / 1,025, list of missing species, list of species whose only source is a 1% slot (evolving or breeding from a species at 4% or more counts as another route, since breeding-only is accepted).

**Open:** how to parse map scripts (`.inc` / `.pory`) reliably: \_\_\_

**Planned: automatic checks at review time** (feature request)

When I approve a branch ("looks good to me"), Claude runs the checks on its own, cheapest first, and stops at the first failure:

1. Build (`make`)
2. Coverage checker, and report the count
3. Only if the branch touches the ROM (Testing: "Does a branch touch the ROM?") and 1 and 2 passed: `make check` (slow, thousands of tests). A broken build or a docs-only branch doesn't cost a full test run

Then report pass/fail, and push and merge only if everything passed.

Blocker: `make check` can't run inside Claude's sandbox. The test runner (`tools/mgba-rom-test-hydra`) writes temp ROMs to a hard-coded `/tmp` path, and `/tmp` is read-only there. Options: allow `/tmp` writes in the sandbox settings, or patch the runner to use `$TMPDIR` (has to be re-checked on each expansion update). Until this is resolved, I run `make check` myself.

## Risks and open questions

**Risks**

- Config changes that alter save structure can break existing saves: back up the .sav first
- Crowded encounter tables make rare species tedious to find
- Expansion updates may conflict with local edits: pin a version, update deliberately

**Open questions**


**Decided**

- Post-game legendaries: one-time static encounters, roamer waves, rifts and gifts (see Special encounters); no respawning, no repeat device
- Species with no home: every species now has a source (1025/1025), so no extra spawn method is needed

- Regional forms: out of scope for now (same Pokedex entry)
- Late-gen species: spread through the whole game
- Time-of-day encounter tables: built into the expansion (phase 2)
- Trade evolutions: held items and the Linking Cord used from the bag; the trade NPC only for Karrablast and Shelmet
- Rival: keeps vanilla teams with the new starters; revisit in phase 2
- Wild placement model: see Placement model (vanilla anchors keep 1 grass slot, 4% minimum, generation-order starters at their middle stage, one spot per family)
- Paradox Pokemon and Ultra Beasts: special encounters, not wild
- Evolution stones: Fire, Water, Thunder and Leaf Stones are sold in a shop, so every species that needs one can get one (vanilla has only 3 of each). Which shop and from when: see Item and form sources
- TMs: reusable (I\_REUSABLE\_TMS), see Battle mechanics config
- Ditto: a 1% surprise on Route 103, and its main spot stays post-game in the Desert Underpass; only Tyrogue depends on it
- Exp Share: party-wide exp on from the start; the key item is the switch. Early NPC gift in phase 2

**How much rework each feature needs**

| Feature | Rework |
| --- | --- |
| Exp Share as key item | Config change |
| Reusable TMs | Config change |
| Evolution stones in a shop | Data only (mart list) |
| Day/night, time-of-day evolutions | Built in |
| Friendship evolutions | Built in |
| Time-of-day encounter tables | Config change + data |
| Location evolutions | Data only |
| Trainer AI tiers | Data only (flags per trainer) |
| Trade NPC (Karrablast and Shelmet only) | New script (small) |
| Egg incubator | New feature (moderate): new save data, hatch hook, menu (built) |

## Milestones

Each milestone is one feature branch.

1. Environment builds vanilla expansion ROM and boots in mGBA (no branch)
2. Config toggles set (feature/battle-config-CM)
3. Coverage checker reports the vanilla baseline (feature/coverage-checker-CM)
4. Starter choices: Emolga, Eevee, Pikachu (feature/starter-choices-CM)
5. Placement table to JSON generator (feature/encounter-generator-CM): `tools/placement/generate_encounters.py`; the table now holds vanilla species and regenerates the JSON unchanged
6. Wild placement: every family placed at its level-appropriate stage (feature/wild-placement-CM): `tools/placement/place_families.py`, see Placement model
7. Breeding: nothing to build (vanilla Day Care, no incense needed, Ditto's main spot stays post-game, with a 1% early surprise on Route 103; see Breeding). Breeding and hatching get checked in normal play, no branch
7a. Exp Share on from the start (feature/exp-share-default-on-CM)
8. Egg incubator: 3 slots, from the Day-Care Man (feature/egg-incubator-CM)
9. Item sources: every evolution item obtainable, Linking Cord included, and the four evolution stones sold in a shop; locations still to decide, starting from the Item and form sources tab (feature/item-sources-CM)
10. Trade NPC (Karrablast and Shelmet) and regional tourists, in one branch (feature/trades-and-tourists-CM)
11. Legendaries and mythicals, plus the 31 paradox Pokemon and Ultra Beasts, and possibly the new spawn method (feature/legendaries-CM); checker now reports 1,025 / 1,025
12. Revisit wild spawns: add more second and third stages on later routes as stronger encounters (feature/wild-evolved-stages-CM)
13. Pokedex app outside the game (feature/pokedex-app-CM), see Pokedex app; moved ahead of 8 to 12 because it helps testing
13a. Difficulty (feature/difficulty-CM), decided 2026-12-31: see Difficulty. Found in playtesting: starter at level 33 before Gym 4, while trainers there were 18 to 26
13b. Dex upgrades (feature/dex-upgrades-CM): forgettable HMs, shared Pokedex entry viewer, battle status scan
14. Final playthrough

Small config changes, any time: reusable TMs (feature/reusable-tms-CM, done), see Battle mechanics config

Dev tooling, any time: automatic checks at review time (feature/review-checks-CM), see Testing
