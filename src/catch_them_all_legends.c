// Catch Them All: legendary roamer waves, Ultra Wormholes and time rifts, and mythical gifts.
#include "global.h"
#include "event_data.h"
#include "pokedex.h"
#include "pokemon.h"
#include "random.h"
#include "roamer.h"
#include "string_util.h"
#include "constants/catch_them_all.h"
#include "constants/flags.h"
#include "constants/maps.h"
#include "constants/species.h"
#include "constants/vars.h"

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

/// Shows only the open rift objects (stub until rifts are placed).
void CatchThemAll_RefreshRifts(void)
{
}
