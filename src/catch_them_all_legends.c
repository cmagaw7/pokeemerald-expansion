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
static const u8 sText_WaveForces[] = _("Reports say two POKéMON of wind and\nthunder are storming over HOENN!");

static const struct RoamerWave sRoamerWaves[ROAMER_WAVE_COUNT] =
{
    { { SPECIES_ARTICUNO, SPECIES_ZAPDOS, SPECIES_MOLTRES, SPECIES_NONE }, sText_WaveBirds },
    { { SPECIES_RAIKOU, SPECIES_ENTEI, SPECIES_SUICUNE, SPECIES_NONE }, sText_WaveBeasts },
    { { SPECIES_UXIE, SPECIES_MESPRIT, SPECIES_AZELF, SPECIES_CRESSELIA }, sText_WaveLake },
    { { SPECIES_TORNADUS, SPECIES_THUNDURUS, SPECIES_NONE, SPECIES_NONE }, sText_WaveForces },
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

/// special: starts the first wave (called after the Champion, with the Latias or Latios report).
void CatchThemAll_StartRoamerWaves(void)
{
    if (VarGet(VAR_ROAMER_WAVE) == 0)
        VarSet(VAR_ROAMER_WAVE, 1);
    AdvanceRoamerWaves();
    StringCopy(gStringVar4, sRoamerWaves[0].news);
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
    if (VarGet(VAR_ROAMER_WAVE) == 0 && FlagGet(FLAG_LATIOS_OR_LATIAS_ROAMING))
        VarSet(VAR_ROAMER_WAVE, 1);
    AdvanceRoamerWaves();
}

// ---------------------------------------------------------------------------
// Mythical gifts from the Pokemon Center 2F deliveryman, and the Shiny Charm

enum GiftTrigger
{
    GIFT_DEX_COUNT, // param: Pokedex caught count
    GIFT_TRAINER,   // param: trainer whose first win earns it (rematch or Champion)
    GIFT_GEN3_DEX,  // every species #252-386 caught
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

    if (FlagGet(FLAG_SYS_GAME_CLEAR))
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

/// special: sets up the wild battle for the rift kind in VAR_0x8004; the script then runs dowildbattle.
void CatchThemAll_SetupRiftBattle(void)
{
    u16 species;

    if (gSpecialVar_0x8004 == RIFT_ULTRA_WORMHOLE)
    {
        species = PickRiftSpecies(sUltraBeasts, ARRAY_COUNT(sUltraBeasts));
        FlagSet(FLAG_ENTERED_ULTRA_WORMHOLE);
    }
    else
    {
        species = PickRiftSpecies(sParadoxPokemon, ARRAY_COUNT(sParadoxPokemon));
    }
    CreateScriptedWildMon(species, RIFT_LEVEL, ITEM_NONE);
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
