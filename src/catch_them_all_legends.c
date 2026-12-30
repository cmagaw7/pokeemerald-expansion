// Catch Them All: legendary roamer waves, Ultra Wormholes and time rifts, and mythical gifts.
#include "global.h"
#include "battle_setup.h"
#include "data.h"
#include "item.h"
#include "script_pokemon_util.h"
#include "event_data.h"
#include "pokedex.h"
#include "pokemon.h"
#include "random.h"
#include "roamer.h"
#include "string_util.h"
#include "constants/catch_them_all.h"
#include "constants/flags.h"
#include "constants/items.h"
#include "constants/opponents.h"
#include "constants/maps.h"
#include "constants/species.h"
#include "constants/vars.h"
#include "region_map.h"
#include "overworld.h"

// ---------------------------------------------------------------------------
// Roamer waves

struct RoamerWave
{
    u16 species[4];
    const u8 *news;
};

static const u8 sText_WaveBirds[] = _("Reports say three legendary bird\nPOKéMON are flying around HOENN!");
static const u8 sText_WaveBeasts[] = _("Reports say three legendary beasts\nare racing across HOENN!");
static const u8 sText_WaveLake[] = _("Reports say four mysterious POKéMON\nof the lakes and moon roam HOENN!");
static const u8 sText_WaveForces[] = _("Reports say three POKéMON of wind,\nthunder and love storm over HOENN!");

static const struct RoamerWave sRoamerWaves[ROAMER_WAVE_COUNT] =
{
    { { SPECIES_ARTICUNO, SPECIES_ZAPDOS, SPECIES_MOLTRES, SPECIES_NONE }, sText_WaveBirds },
    { { SPECIES_RAIKOU, SPECIES_ENTEI, SPECIES_SUICUNE, SPECIES_NONE }, sText_WaveBeasts },
    { { SPECIES_UXIE, SPECIES_MESPRIT, SPECIES_AZELF, SPECIES_CRESSELIA }, sText_WaveLake },
    { { SPECIES_TORNADUS, SPECIES_THUNDURUS, SPECIES_ENAMORUS, SPECIES_NONE }, sText_WaveForces },
};

EWRAM_DATA static bool8 sRoamerWaveNewsPending = FALSE;

/// Roamers that neither fly nor walk on water stay off sea routes and only meet you on land.
bool32 CatchThemAll_IsLandOnlyRoamer(enum Species species)
{
    return species == SPECIES_RAIKOU || species == SPECIES_ENTEI;
}

/// Routes that are almost all sea: Route 122 and Routes 124 to 134.
bool32 CatchThemAll_IsSeaRoute(u8 mapNum)
{
    return mapNum == MAP_NUM(MAP_ROUTE122)
        || (mapNum >= MAP_NUM(MAP_ROUTE124) && mapNum <= MAP_NUM(MAP_ROUTE134));
}

static bool32 IsCaught(enum Species species)
{
    return GetSetPokedexFlag(SpeciesToNationalPokedexNum(species), FLAG_GET_CAUGHT);
}

static bool32 IsRoaming(enum Species species)
{
    u32 i;
    for (i = 0; i < ROAMER_COUNT; i++)
    {
        if (gSaveBlock1Ptr->roamer[i].active && gSaveBlock1Ptr->roamer[i].species == species)
            return TRUE;
    }
    return FALSE;
}

/// Starts every not-yet-caught roamer of the current wave that is not already roaming.
static void ReleaseCurrentWave(void)
{
    u32 wave = VarGet(VAR_ROAMER_WAVE);
    u32 i;

    if (wave == 0 || wave > ROAMER_WAVE_COUNT)
        return;
    for (i = 0; i < ARRAY_COUNT(sRoamerWaves[0].species); i++)
    {
        enum Species species = sRoamerWaves[wave - 1].species[i];
        if (species != SPECIES_NONE && !IsCaught(species) && !IsRoaming(species))
            TryAddRoamer(species, ROAMER_WAVE_LEVEL);
    }
}

static bool32 IsWaveCaught(u32 wave)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sRoamerWaves[0].species); i++)
    {
        enum Species species = sRoamerWaves[wave - 1].species[i];
        if (species != SPECIES_NONE && !IsCaught(species))
            return FALSE;
    }
    return TRUE;
}

/// Moves on through every wave whose roamers are all caught, then releases the current one.
/// Returns TRUE if a new wave started.
static bool32 AdvanceRoamerWaves(void)
{
    bool32 started = FALSE;
    u32 wave = VarGet(VAR_ROAMER_WAVE);

    while (wave >= 1 && wave <= ROAMER_WAVE_COUNT && IsWaveCaught(wave))
    {
        wave++;
        started = (wave <= ROAMER_WAVE_COUNT);
    }
    VarSet(VAR_ROAMER_WAVE, wave);
    ReleaseCurrentWave();
    return started;
}

/// Called when a roamer battle ends. A knocked-out roamer heals and keeps roaming; a caught one may finish its wave.
void CatchThemAll_OnRoamerBattleEnd(u32 roamerIndex, bool32 caught)
{
    struct Roamer *roamer = &gSaveBlock1Ptr->roamer[roamerIndex];

    if (!caught)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_OPPONENT_A][0];
        CreateMonWithIVsPersonality(mon, roamer->species, roamer->level, roamer->ivs, roamer->personality);
        roamer->hp = GetMonData(mon, MON_DATA_MAX_HP);
        roamer->statusA = 0;
        roamer->statusB = 0;
        roamer->active = TRUE;
        return;
    }
    SetRoamerInactive(roamerIndex);
    if (AdvanceRoamerWaves())
        sRoamerWaveNewsPending = TRUE;
}

/// After a wild battle: TRUE once if a new roamer wave started; its report is left in gStringVar4.
bool32 CatchThemAll_TakeRoamerWaveNews(void)
{
    u32 wave = VarGet(VAR_ROAMER_WAVE);

    if (!sRoamerWaveNewsPending)
        return FALSE;
    sRoamerWaveNewsPending = FALSE;
    if (wave < 1 || wave > ROAMER_WAVE_COUNT)
        return FALSE;
    StringCopy(gStringVar4, sRoamerWaves[wave - 1].news);
    return TRUE;
}

/// On load: saves already past the Champion start the waves, and a wave whose roamers went missing is released again.
void CatchThemAll_CheckRoamerWavesOnLoad(void)
{
    if (VarGet(VAR_ROAMER_WAVE) == 0 && FlagGet(FLAG_LEGENDS_PHASE_2))
    {
        VarSet(VAR_ROAMER_WAVE, 1);
        sRoamerWaveNewsPending = TRUE;
    }
    AdvanceRoamerWaves();
}

// ---------------------------------------------------------------------------
// Post-game phases. Phase 1 (first Champion win): Emerald legendaries and gym rematches.
// Phase 2 (a Champion win after all 8 first gym rematches): roamers, rifts and the other legendaries.

static const u16 sFirstGymRematches[] =
{
    TRAINER_ROXANNE_2, TRAINER_BRAWLY_2, TRAINER_WATTSON_2, TRAINER_FLANNERY_2,
    TRAINER_NORMAN_2, TRAINER_WINONA_2, TRAINER_TATE_AND_LIZA_2, TRAINER_JUAN_2,
};

static bool32 AreFirstGymRematchesWon(void)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sFirstGymRematches); i++)
    {
        if (!HasTrainerBeenFought(sFirstGymRematches[i]))
            return FALSE;
    }
    return TRUE;
}

/// Extra levels for the Elite Four and Champion once all first gym rematches are won (the phase 2 run and later).
u32 CatchThemAll_GetTrainerLevelBoost(u32 trainerClass, bool32 isFrontier)
{
    if (isFrontier || (trainerClass != TRAINER_CLASS_ELITE_FOUR && trainerClass != TRAINER_CLASS_CHAMPION))
        return 0;
    if (!FlagGet(FLAG_SYS_GAME_CLEAR) || !AreFirstGymRematchesWon())
        return 0;
    return ELITE_FOUR_PHASE_2_LEVEL_BOOST;
}

/// special, at the Hall of Fame: a win after all first gym rematches opens phase 2.
void CatchThemAll_OnHallOfFame(void)
{
    if (FlagGet(FLAG_SYS_GAME_CLEAR) && AreFirstGymRematchesWon())
        FlagSet(FLAG_LEGENDS_PHASE_2);
}

// ---------------------------------------------------------------------------
// Mythical gifts from the Pokemon Center 2F deliveryman, and the Shiny Charm

enum GiftTrigger
{
    GIFT_DEX_COUNT, // param: Pokedex caught count
    GIFT_TRAINER,   // param: trainer whose first win earns it (rematch or Champion)
    GIFT_GEN3_DEX,  // every species #252-386 caught
    GIFT_PHASE_2,   // phase 2 has started
};

struct MythicalGift
{
    u8 trigger;
    u16 param;
    u16 species; // SPECIES_NONE for an item-only gift
    u16 item;    // given to the bag with the gift
    bool8 egg;
};

static const struct MythicalGift sMythicalGifts[] =
{
    { GIFT_DEX_COUNT,  100, SPECIES_MELTAN,    ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  200, SPECIES_MANAPHY,   ITEM_NONE,     TRUE },
    { GIFT_DEX_COUNT,  300, SPECIES_DIANCIE,   ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  400, SPECIES_DARKRAI,   ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  500, SPECIES_HOOPA,     ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  600, SPECIES_GENESECT,  ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  700, SPECIES_MAGEARNA,  ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  800, SPECIES_ZARUDE,    ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT,  900, SPECIES_PECHARUNT, ITEM_NONE,     FALSE },
    { GIFT_DEX_COUNT, 1000, SPECIES_ARCEUS,    ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_ROXANNE_2,       SPECIES_JIRACHI,   ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_BRAWLY_2,        SPECIES_MARSHADOW, ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_WATTSON_2,       SPECIES_ZERAORA,   ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_FLANNERY_2,      SPECIES_VICTINI,   ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_NORMAN_2,        SPECIES_MELOETTA,  ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_WINONA_2,        SPECIES_SHAYMIN,   ITEM_GRACIDEA, FALSE },
    { GIFT_TRAINER, TRAINER_TATE_AND_LIZA_2, SPECIES_CELEBI,    ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_JUAN_2,          SPECIES_KELDEO,    ITEM_NONE,     FALSE },
    { GIFT_TRAINER, TRAINER_WALLACE,         SPECIES_VOLCANION, ITEM_NONE,     FALSE },
    { GIFT_GEN3_DEX, 0,                      SPECIES_NONE,      ITEM_SHINY_CHARM, FALSE },
    { GIFT_PHASE_2,  0,                      SPECIES_TYPE_NULL, ITEM_NONE,     FALSE },
};

#define NO_PENDING_GIFT 0xFFFF

static bool32 IsGiftReceived(u32 index)
{
    u16 var = index < 16 ? VAR_MYTHICAL_GIFTS_RECEIVED_1 : VAR_MYTHICAL_GIFTS_RECEIVED_2;
    return (VarGet(var) >> (index % 16)) & 1;
}

static void SetGiftReceived(u32 index)
{
    u16 var = index < 16 ? VAR_MYTHICAL_GIFTS_RECEIVED_1 : VAR_MYTHICAL_GIFTS_RECEIVED_2;
    VarSet(var, VarGet(var) | (1 << (index % 16)));
}

static bool32 IsGen3DexComplete(void)
{
    u32 dexNum;
    for (dexNum = NATIONAL_DEX_TREECKO; dexNum <= NATIONAL_DEX_DEOXYS; dexNum++)
    {
        if (!GetSetPokedexFlag(dexNum, FLAG_GET_CAUGHT))
            return FALSE;
    }
    return TRUE;
}

static bool32 IsGiftEarned(const struct MythicalGift *gift)
{
    switch (gift->trigger)
    {
    case GIFT_DEX_COUNT:
        return GetNationalPokedexCount(FLAG_GET_CAUGHT) >= gift->param;
    case GIFT_TRAINER:
        return HasTrainerBeenFought(gift->param);
    case GIFT_GEN3_DEX:
        return IsGen3DexComplete();
    case GIFT_PHASE_2:
        return FlagGet(FLAG_LEGENDS_PHASE_2);
    }
    return FALSE;
}

static u32 GetPendingGiftIndex(void)
{
    u32 i;
    for (i = 0; i < ARRAY_COUNT(sMythicalGifts); i++)
    {
        if (!IsGiftReceived(i) && IsGiftEarned(&sMythicalGifts[i]))
            return i;
    }
    return NO_PENDING_GIFT;
}

/// specialvar: TRUE when the deliveryman has something waiting.
u16 CatchThemAll_HasPendingGift(void)
{
    return GetPendingGiftIndex() != NO_PENDING_GIFT;
}

/// Level of a dex milestone gift: the player's highest-level party Pokemon (at least 5).
static u32 GetPartyTopLevel(void)
{
    u32 i, level = 5;
    for (i = 0; i < PARTY_SIZE; i++)
    {
        struct Pokemon *mon = &gParties[B_TRAINER_PLAYER][i];
        if (GetMonData(mon, MON_DATA_SPECIES) != SPECIES_NONE && !GetMonData(mon, MON_DATA_IS_EGG)
         && GetMonData(mon, MON_DATA_LEVEL) > level)
            level = GetMonData(mon, MON_DATA_LEVEL);
    }
    return level;
}

/// Level of a trainer gift: that trainer's strongest Pokemon.
static u32 GetTrainerTopLevel(u16 trainerId)
{
    const struct Trainer *trainer = GetTrainerStructFromId(trainerId);
    u32 i, level = 5;
    for (i = 0; i < trainer->partySize; i++)
    {
        if (trainer->party[i].lvl > level)
            level = trainer->party[i].lvl;
    }
    return level;
}

/// specialvar: hands over the next waiting gift.
/// Sets VAR_0x8004 to the species (or SPECIES_NONE for an item) and VAR_0x8005 to the item,
/// and returns MON_GIVEN_TO_PARTY, MON_GIVEN_TO_PC or MON_CANT_GIVE (nothing given).
u16 CatchThemAll_GiveNextGift(void)
{
    u32 index = GetPendingGiftIndex();
    const struct MythicalGift *gift;
    u32 result = MON_GIVEN_TO_PARTY;

    gSpecialVar_0x8004 = SPECIES_NONE;
    gSpecialVar_0x8005 = ITEM_NONE;
    if (index == NO_PENDING_GIFT)
        return MON_CANT_GIVE;
    gift = &sMythicalGifts[index];
    if (gift->species != SPECIES_NONE)
    {
        if (gift->egg)
            result = ScriptGiveEgg(gift->species);
        else
            result = ScriptGiveMon(gift->species,
                                   gift->trigger == GIFT_TRAINER ? GetTrainerTopLevel(gift->param) : GetPartyTopLevel(),
                                   ITEM_NONE);
        if (result == MON_CANT_GIVE)
            return MON_CANT_GIVE;
    }
    if (gift->item != ITEM_NONE)
        AddBagItem(gift->item, 1);
    SetGiftReceived(index);
    gSpecialVar_0x8004 = gift->egg ? SPECIES_EGG : gift->species;
    gSpecialVar_0x8005 = gift->item;
    return result;
}

// ---------------------------------------------------------------------------
// Ultra Wormholes and time rifts: one of each is open at a time, each on one of these routes.
// The rift object on each route is hidden by its own flag.

struct RiftSlot
{
    u16 map;     // MAP_ROUTExxx
    u16 hideFlag;
};

static const struct RiftSlot sRiftSlots[] =
{
    { MAP_ROUTE103, FLAG_HIDE_RIFT_1 },
    { MAP_ROUTE110, FLAG_HIDE_RIFT_2 },
    { MAP_ROUTE113, FLAG_HIDE_RIFT_3 },
    { MAP_ROUTE114, FLAG_HIDE_RIFT_4 },
    { MAP_ROUTE116, FLAG_HIDE_RIFT_5 },
    { MAP_ROUTE119, FLAG_HIDE_RIFT_6 },
    { MAP_ROUTE120, FLAG_HIDE_RIFT_7 },
    { MAP_ROUTE123, FLAG_HIDE_RIFT_8 },
};

static const u16 sUltraBeasts[] =
{
    SPECIES_NIHILEGO, SPECIES_BUZZWOLE, SPECIES_PHEROMOSA, SPECIES_XURKITREE, SPECIES_CELESTEELA,
    SPECIES_KARTANA, SPECIES_GUZZLORD, SPECIES_STAKATAKA, SPECIES_BLACEPHALON,
};

static const u16 sParadoxPokemon[] =
{
    // Ancient
    SPECIES_GREAT_TUSK, SPECIES_SCREAM_TAIL, SPECIES_BRUTE_BONNET, SPECIES_FLUTTER_MANE, SPECIES_SLITHER_WING,
    SPECIES_SANDY_SHOCKS, SPECIES_ROARING_MOON, SPECIES_WALKING_WAKE, SPECIES_GOUGING_FIRE, SPECIES_RAGING_BOLT,
    // Future
    SPECIES_IRON_TREADS, SPECIES_IRON_BUNDLE, SPECIES_IRON_HANDS, SPECIES_IRON_JUGULIS, SPECIES_IRON_MOTH,
    SPECIES_IRON_THORNS, SPECIES_IRON_VALIANT, SPECIES_IRON_LEAVES, SPECIES_IRON_BOULDER, SPECIES_IRON_CROWN,
};

/// Picks a slot (1-based) for a new rift, away from the other open rift and from where this one was.
static u16 PickRiftSlot(u16 otherSlot, u16 previousSlot)
{
    u16 choices[ARRAY_COUNT(sRiftSlots)];
    u32 count = 0;
    u32 i;

    for (i = 1; i <= ARRAY_COUNT(sRiftSlots); i++)
    {
        if (i != otherSlot && i != previousSlot)
            choices[count++] = i;
    }
    return choices[Random() % count];
}

/// On load and after a rift battle: opens the rifts once the player is Champion,
/// and shows only the rift objects that are open.
void CatchThemAll_RefreshRifts(void)
{
    u32 i;

    if (FlagGet(FLAG_LEGENDS_PHASE_2))
    {
        if (VarGet(VAR_ULTRA_WORMHOLE_ROUTE) == 0)
            VarSet(VAR_ULTRA_WORMHOLE_ROUTE, PickRiftSlot(VarGet(VAR_TIME_RIFT_ROUTE), 0));
        if (VarGet(VAR_TIME_RIFT_ROUTE) == 0)
            VarSet(VAR_TIME_RIFT_ROUTE, PickRiftSlot(VarGet(VAR_ULTRA_WORMHOLE_ROUTE), 0));
    }
    for (i = 0; i < ARRAY_COUNT(sRiftSlots); i++)
    {
        if (VarGet(VAR_ULTRA_WORMHOLE_ROUTE) == i + 1 || VarGet(VAR_TIME_RIFT_ROUTE) == i + 1)
            FlagClear(sRiftSlots[i].hideFlag);
        else
            FlagSet(sRiftSlots[i].hideFlag);
    }
}

/// specialvar: which rift is open on the current map (RIFT_NONE, RIFT_ULTRA_WORMHOLE or RIFT_TIME).
u16 CatchThemAll_GetRiftKindHere(void)
{
    u16 here = gSaveBlock1Ptr->location.mapNum | (gSaveBlock1Ptr->location.mapGroup << 8);
    u32 wormhole = VarGet(VAR_ULTRA_WORMHOLE_ROUTE);
    u32 timeRift = VarGet(VAR_TIME_RIFT_ROUTE);

    if (wormhole != 0 && sRiftSlots[wormhole - 1].map == here)
        return RIFT_ULTRA_WORMHOLE;
    if (timeRift != 0 && sRiftSlots[timeRift - 1].map == here)
        return RIFT_TIME;
    return RIFT_NONE;
}

/// An uncaught species from the pool if there is one, otherwise any species from it.
static u16 PickRiftSpecies(const u16 *pool, u32 count)
{
    u16 uncaught[ARRAY_COUNT(sParadoxPokemon)];
    u32 uncaughtCount = 0;
    u32 i;

    for (i = 0; i < count; i++)
    {
        if (!IsCaught(pool[i]))
            uncaught[uncaughtCount++] = pool[i];
    }
    if (uncaughtCount != 0)
        return uncaught[Random() % uncaughtCount];
    return pool[Random() % count];
}

// Once every Ultra Beast is caught the wormhole gives Necrozma, then two Cosmog.
static const u16 sWormholeFinale[] = { SPECIES_NECROZMA };
static const u16 sWormholeGifts[] = { SPECIES_COSMOG, SPECIES_COSMOG };
// Once every paradox Pokemon is caught the time rift gives Koraidon and Miraidon, then Terapagos.
static const u16 sTimeRiftFinale[] = { SPECIES_KORAIDON, SPECIES_MIRAIDON };
static const u16 sTimeRiftLast[] = { SPECIES_TERAPAGOS };

static bool32 IsPoolCaught(const u16 *pool, u32 count)
{
    u32 i;
    for (i = 0; i < count; i++)
    {
        if (!IsCaught(pool[i]))
            return FALSE;
    }
    return TRUE;
}

#define WORMHOLE_COSMOG_LEVEL 5

/// specialvar: sets up the rift in VAR_0x8004. Returns TRUE when it creates a wild battle (the script runs
/// dowildbattle), FALSE when the wormhole instead gave its Cosmog gifts (VAR_0x8005: MON_GIVEN_TO_PARTY,
/// MON_GIVEN_TO_PC, or MON_CANT_GIVE when there is no room).
bool16 CatchThemAll_SetupRiftBattle(void)
{
    u16 species;
    u32 level = RIFT_LEVEL;

    if (gSpecialVar_0x8004 == RIFT_ULTRA_WORMHOLE)
    {
        FlagSet(FLAG_ENTERED_ULTRA_WORMHOLE);
        if (!IsPoolCaught(sUltraBeasts, ARRAY_COUNT(sUltraBeasts)))
        {
            species = PickRiftSpecies(sUltraBeasts, ARRAY_COUNT(sUltraBeasts));
        }
        else if (!IsPoolCaught(sWormholeFinale, ARRAY_COUNT(sWormholeFinale)))
        {
            species = PickRiftSpecies(sWormholeFinale, ARRAY_COUNT(sWormholeFinale));
            level = LEGEND_LEVEL;
        }
        else if (!FlagGet(FLAG_RECEIVED_COSMOG_2))
        {
            u32 result = MON_GIVEN_TO_PARTY;
            if (!FlagGet(FLAG_RECEIVED_COSMOG_1))
            {
                result = ScriptGiveMon(sWormholeGifts[0], WORMHOLE_COSMOG_LEVEL, ITEM_NONE);
                if (result != MON_CANT_GIVE)
                    FlagSet(FLAG_RECEIVED_COSMOG_1);
            }
            if (FlagGet(FLAG_RECEIVED_COSMOG_1))
            {
                result = ScriptGiveMon(sWormholeGifts[1], WORMHOLE_COSMOG_LEVEL, ITEM_NONE);
                if (result != MON_CANT_GIVE)
                    FlagSet(FLAG_RECEIVED_COSMOG_2);
            }
            gSpecialVar_0x8005 = result;
            return FALSE;
        }
        else
        {
            species = PickRiftSpecies(sUltraBeasts, ARRAY_COUNT(sUltraBeasts));
        }
    }
    else
    {
        if (!IsPoolCaught(sParadoxPokemon, ARRAY_COUNT(sParadoxPokemon)))
        {
            species = PickRiftSpecies(sParadoxPokemon, ARRAY_COUNT(sParadoxPokemon));
        }
        else if (!IsPoolCaught(sTimeRiftFinale, ARRAY_COUNT(sTimeRiftFinale)))
        {
            species = PickRiftSpecies(sTimeRiftFinale, ARRAY_COUNT(sTimeRiftFinale));
            level = LEGEND_LEVEL;
        }
        else if (!IsPoolCaught(sTimeRiftLast, ARRAY_COUNT(sTimeRiftLast)))
        {
            species = sTimeRiftLast[0];
            level = LEGEND_LEVEL;
        }
        else
        {
            species = PickRiftSpecies(sParadoxPokemon, ARRAY_COUNT(sParadoxPokemon));
        }
    }
    CreateScriptedWildMon(species, level, ITEM_NONE);
    return TRUE;
}

/// special: after a rift battle that was won or caught, closes the rift in VAR_0x8004 and opens the next one elsewhere.
void CatchThemAll_MoveRift(void)
{
    u16 wormhole = VarGet(VAR_ULTRA_WORMHOLE_ROUTE);
    u16 timeRift = VarGet(VAR_TIME_RIFT_ROUTE);

    if (gSpecialVar_0x8004 == RIFT_ULTRA_WORMHOLE)
        VarSet(VAR_ULTRA_WORMHOLE_ROUTE, PickRiftSlot(timeRift, wormhole));
    else
        VarSet(VAR_TIME_RIFT_ROUTE, PickRiftSlot(wormhole, timeRift));
    CatchThemAll_RefreshRifts();
}

/// special: puts the routes of the open Ultra Wormhole and time rift in STR_VAR_1 and STR_VAR_2.
void CatchThemAll_BufferRiftRoutes(void)
{
    u32 wormhole = VarGet(VAR_ULTRA_WORMHOLE_ROUTE);
    u32 timeRift = VarGet(VAR_TIME_RIFT_ROUTE);
    const struct MapHeader *header;

    CatchThemAll_RefreshRifts();
    wormhole = VarGet(VAR_ULTRA_WORMHOLE_ROUTE);
    timeRift = VarGet(VAR_TIME_RIFT_ROUTE);
    header = Overworld_GetMapHeaderByGroupAndId(sRiftSlots[wormhole - 1].map >> 8, sRiftSlots[wormhole - 1].map & 0xFF);
    GetMapName(gStringVar1, header->regionMapSectionId, 0);
    header = Overworld_GetMapHeaderByGroupAndId(sRiftSlots[timeRift - 1].map >> 8, sRiftSlots[timeRift - 1].map & 0xFF);
    GetMapName(gStringVar2, header->regionMapSectionId, 0);
}

// ---------------------------------------------------------------------------
// Phase 2 static legendaries: one object each, hidden by its own flag until phase 2 (and its condition),
// and again once its species is caught. A knocked-out one stays, so it can always be caught.

enum LegendCondition
{
    LEGEND_ALWAYS,
    LEGEND_AFTER_REGIS,       // Regirock, Regice and Registeel caught
    LEGEND_AFTER_REGIGIGAS,
    LEGEND_AFTER_FORCES,      // Tornadus, Thundurus and Enamorus caught
    LEGEND_AFTER_LOYAL_THREE, // Okidogi, Munkidori and Fezandipiti caught
};

struct StaticLegend
{
    u16 species;
    u16 hideFlag;
    u8 condition;
};

static const struct StaticLegend sStaticLegends[] =
{
    { SPECIES_MEWTWO,      FLAG_HIDE_LEGEND_MEWTWO,      LEGEND_ALWAYS },            // Altering Cave
    { SPECIES_DIALGA,      FLAG_HIDE_LEGEND_DIALGA,      LEGEND_ALWAYS },            // Mt. Chimney summit
    { SPECIES_PALKIA,      FLAG_HIDE_LEGEND_PALKIA,      LEGEND_ALWAYS },            // Mt. Chimney summit
    { SPECIES_GIRATINA,    FLAG_HIDE_LEGEND_GIRATINA,    LEGEND_ALWAYS },            // Mt. Pyre summit
    { SPECIES_HEATRAN,     FLAG_HIDE_LEGEND_HEATRAN,     LEGEND_ALWAYS },            // Magma Hideout 4F
    { SPECIES_REGIGIGAS,   FLAG_HIDE_LEGEND_REGIGIGAS,   LEGEND_AFTER_REGIS },       // Sealed Chamber
    { SPECIES_REGIELEKI,   FLAG_HIDE_LEGEND_REGIELEKI,   LEGEND_AFTER_REGIGIGAS },   // Sealed Chamber
    { SPECIES_REGIDRAGO,   FLAG_HIDE_LEGEND_REGIDRAGO,   LEGEND_AFTER_REGIGIGAS },   // Sealed Chamber
    { SPECIES_KYUREM,      FLAG_HIDE_LEGEND_KYUREM,      LEGEND_ALWAYS },            // Shoal Cave ice room
    { SPECIES_RESHIRAM,    FLAG_HIDE_LEGEND_RESHIRAM,    LEGEND_ALWAYS },            // Scorched Slab
    { SPECIES_ZEKROM,      FLAG_HIDE_LEGEND_ZEKROM,      LEGEND_ALWAYS },            // New Mauville
    { SPECIES_COBALION,    FLAG_HIDE_LEGEND_COBALION,    LEGEND_ALWAYS },            // Artisan Cave
    { SPECIES_TERRAKION,   FLAG_HIDE_LEGEND_TERRAKION,   LEGEND_ALWAYS },            // Victory Road
    { SPECIES_VIRIZION,    FLAG_HIDE_LEGEND_VIRIZION,    LEGEND_ALWAYS },            // Safari Zone Northeast
    { SPECIES_XERNEAS,     FLAG_HIDE_LEGEND_XERNEAS,     LEGEND_ALWAYS },            // Petalburg Woods
    { SPECIES_YVELTAL,     FLAG_HIDE_LEGEND_YVELTAL,     LEGEND_ALWAYS },            // Seafloor Cavern
    { SPECIES_ZYGARDE,     FLAG_HIDE_LEGEND_ZYGARDE,     LEGEND_ALWAYS },            // Cave of Origin B1F (south end)
    { SPECIES_TAPU_KOKO,   FLAG_HIDE_LEGEND_TAPU_KOKO,   LEGEND_ALWAYS },            // Battle Frontier
    { SPECIES_TAPU_LELE,   FLAG_HIDE_LEGEND_TAPU_LELE,   LEGEND_ALWAYS },            // Mossdeep City
    { SPECIES_TAPU_BULU,   FLAG_HIDE_LEGEND_TAPU_BULU,   LEGEND_ALWAYS },            // Sootopolis City
    { SPECIES_TAPU_FINI,   FLAG_HIDE_LEGEND_TAPU_FINI,   LEGEND_ALWAYS },            // Pacifidlog Town
    { SPECIES_TING_LU,     FLAG_HIDE_LEGEND_TING_LU,     LEGEND_ALWAYS },            // Granite Cave
    { SPECIES_WO_CHIEN,    FLAG_HIDE_LEGEND_WO_CHIEN,    LEGEND_ALWAYS },            // Rusturf Tunnel
    { SPECIES_CHI_YU,      FLAG_HIDE_LEGEND_CHI_YU,      LEGEND_ALWAYS },            // Fiery Path
    { SPECIES_CHIEN_PAO,   FLAG_HIDE_LEGEND_CHIEN_PAO,   LEGEND_ALWAYS },            // Abandoned Ship
    { SPECIES_ZACIAN,      FLAG_HIDE_LEGEND_ZACIAN,      LEGEND_ALWAYS },            // Route 120
    { SPECIES_ZAMAZENTA,   FLAG_HIDE_LEGEND_ZAMAZENTA,   LEGEND_ALWAYS },            // Route 120
    { SPECIES_ETERNATUS,   FLAG_HIDE_LEGEND_ETERNATUS,   LEGEND_ALWAYS },            // Meteor Falls
    { SPECIES_CALYREX,     FLAG_HIDE_LEGEND_CALYREX,     LEGEND_ALWAYS },            // Route 113
    { SPECIES_GLASTRIER,   FLAG_HIDE_LEGEND_GLASTRIER,   LEGEND_ALWAYS },            // Route 113
    { SPECIES_SPECTRIER,   FLAG_HIDE_LEGEND_SPECTRIER,   LEGEND_ALWAYS },            // Route 113
    { SPECIES_OKIDOGI,     FLAG_HIDE_LEGEND_OKIDOGI,     LEGEND_ALWAYS },            // Route 119
    { SPECIES_MUNKIDORI,   FLAG_HIDE_LEGEND_MUNKIDORI,   LEGEND_ALWAYS },            // Route 119
    { SPECIES_FEZANDIPITI, FLAG_HIDE_LEGEND_FEZANDIPITI, LEGEND_ALWAYS },            // Route 119
    { SPECIES_OGERPON,     FLAG_HIDE_LEGEND_OGERPON,     LEGEND_AFTER_LOYAL_THREE }, // Route 119
    { SPECIES_LANDORUS,    FLAG_HIDE_LEGEND_LANDORUS,    LEGEND_AFTER_FORCES },      // Desert Underpass
};

static bool32 IsLegendConditionMet(u32 condition)
{
    switch (condition)
    {
    case LEGEND_AFTER_REGIS:
        return IsCaught(SPECIES_REGIROCK) && IsCaught(SPECIES_REGICE) && IsCaught(SPECIES_REGISTEEL);
    case LEGEND_AFTER_REGIGIGAS:
        return IsCaught(SPECIES_REGIGIGAS);
    case LEGEND_AFTER_FORCES:
        return IsCaught(SPECIES_TORNADUS) && IsCaught(SPECIES_THUNDURUS) && IsCaught(SPECIES_ENAMORUS);
    case LEGEND_AFTER_LOYAL_THREE:
        return IsCaught(SPECIES_OKIDOGI) && IsCaught(SPECIES_MUNKIDORI) && IsCaught(SPECIES_FEZANDIPITI);
    }
    return TRUE;
}

/// On every map load: show each static legendary only while it is waiting to be caught.
void CatchThemAll_RefreshLegends(void)
{
    u32 i;
    bool32 phase2 = FlagGet(FLAG_LEGENDS_PHASE_2);

    for (i = 0; i < ARRAY_COUNT(sStaticLegends); i++)
    {
        const struct StaticLegend *legend = &sStaticLegends[i];
        if (phase2 && IsLegendConditionMet(legend->condition) && !IsCaught(legend->species))
            FlagClear(legend->hideFlag);
        else
            FlagSet(legend->hideFlag);
    }
}

/// specialvar: the species of the static legendary just talked to (from its object's hide flag), or SPECIES_NONE.
u16 CatchThemAll_GetTalkedLegend(void)
{
    u32 i, j;
    const struct MapEvents *events = gMapHeader.events;

    for (i = 0; i < events->objectEventCount; i++)
    {
        if (events->objectEvents[i].localId != gSpecialVar_LastTalked)
            continue;
        for (j = 0; j < ARRAY_COUNT(sStaticLegends); j++)
        {
            if (sStaticLegends[j].hideFlag == events->objectEvents[i].flagId)
                return sStaticLegends[j].species;
        }
    }
    return SPECIES_NONE;
}

/// special: puts the legendary in VAR_0x8004 in the wild battle slot; the script then runs dowildbattle.
void CatchThemAll_SetupLegendBattle(void)
{
    CreateScriptedWildMon(gSpecialVar_0x8004, LEGEND_LEVEL, ITEM_NONE);
}

/// Before each map loads: start phase 2's roamer waves and rifts as soon as it opens, and show the legendaries.
void CatchThemAll_OnMapLoad(void)
{
    CatchThemAll_CheckRoamerWavesOnLoad();
    CatchThemAll_RefreshRifts();
    CatchThemAll_RefreshLegends();
}
