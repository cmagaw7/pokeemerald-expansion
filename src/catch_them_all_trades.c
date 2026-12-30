// Catch Them All: regional tourists at Lilycove Harbor turn the player's own Pokemon into its
// regional form, and the bug trader on Route 111 checks for a Karrablast and Shelmet pair.
#include "global.h"
#include "event_data.h"
#include "pokemon.h"
#include "constants/catch_them_all.h"
#include "constants/species.h"

struct RegionalFormChange
{
    u16 tourist;
    u16 fromSpecies;
    u16 toSpecies;
};

static const struct RegionalFormChange sRegionalFormChanges[] =
{
    { TOURIST_GALAR,  SPECIES_MEOWTH,                SPECIES_MEOWTH_GALAR },
    { TOURIST_GALAR,  SPECIES_FARFETCHD,             SPECIES_FARFETCHD_GALAR },
    { TOURIST_GALAR,  SPECIES_MR_MIME,               SPECIES_MR_MIME_GALAR },
    { TOURIST_GALAR,  SPECIES_CORSOLA,               SPECIES_CORSOLA_GALAR },
    { TOURIST_GALAR,  SPECIES_ZIGZAGOON,             SPECIES_ZIGZAGOON_GALAR },
    { TOURIST_GALAR,  SPECIES_LINOONE,               SPECIES_LINOONE_GALAR },
    { TOURIST_GALAR,  SPECIES_YAMASK,                SPECIES_YAMASK_GALAR },
    { TOURIST_HISUI,  SPECIES_QWILFISH,              SPECIES_QWILFISH_HISUI },
    { TOURIST_HISUI,  SPECIES_SNEASEL,               SPECIES_SNEASEL_HISUI },
    { TOURIST_HISUI,  SPECIES_BASCULIN_RED_STRIPED,  SPECIES_BASCULIN_WHITE_STRIPED },
    { TOURIST_HISUI,  SPECIES_BASCULIN_BLUE_STRIPED, SPECIES_BASCULIN_WHITE_STRIPED },
    { TOURIST_PALDEA, SPECIES_WOOPER,                SPECIES_WOOPER_PALDEA },
};

/// Whether species is target or evolves from it, up to two stages (Galarian Zigzagoon to Obstagoon).
static bool32 IsSameOrLaterStage(enum Species species, enum Species target, u32 depth)
{
    const struct Evolution *evolutions;
    u32 i;

    if (species == target)
        return TRUE;
    if (depth == 0)
        return FALSE;
    evolutions = GetSpeciesEvolutions(target);
    if (evolutions == NULL)
        return FALSE;
    for (i = 0; evolutions[i].method != EVOLUTIONS_END; i++)
    {
        if (IsSameOrLaterStage(species, evolutions[i].targetSpecies, depth - 1))
            return TRUE;
    }
    return FALSE;
}

/// specialvar: changes the party Pokemon in VAR_0x8004 into the regional form that the tourist
/// in VAR_0x8005 offers, keeping everything else about it (IVs, nature, moves, nickname, OT).
u16 CatchThemAll_ChangeToRegionalForm(void)
{
    struct Pokemon *mon;
    enum Species species;
    u32 i;

    if (gSpecialVar_0x8004 >= PARTY_SIZE)
        return REGIONAL_FORM_NOT_ELIGIBLE;
    mon = &gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004];
    if (GetMonData(mon, MON_DATA_IS_EGG))
        return REGIONAL_FORM_IS_EGG;

    species = GetMonData(mon, MON_DATA_SPECIES);
    for (i = 0; i < ARRAY_COUNT(sRegionalFormChanges); i++)
    {
        if (sRegionalFormChanges[i].tourist == gSpecialVar_0x8005 && sRegionalFormChanges[i].fromSpecies == species)
        {
            u16 newSpecies = sRegionalFormChanges[i].toSpecies;
            SetMonData(mon, MON_DATA_SPECIES, &newSpecies);
            CalculateMonStats(mon);
            return REGIONAL_FORM_CHANGED;
        }
    }
    for (i = 0; i < ARRAY_COUNT(sRegionalFormChanges); i++)
    {
        if (sRegionalFormChanges[i].tourist == gSpecialVar_0x8005
         && IsSameOrLaterStage(species, sRegionalFormChanges[i].toSpecies, 2))
            return REGIONAL_FORM_ALREADY;
    }
    return REGIONAL_FORM_NOT_ELIGIBLE;
}

/// specialvar: TRUE when the party holds at least one Karrablast and one Shelmet (not Eggs).
u16 CatchThemAll_CheckShellSwapPair(void)
{
    bool32 hasKarrablast = FALSE;
    bool32 hasShelmet = FALSE;
    u32 i;

    for (i = 0; i < PARTY_SIZE; i++)
    {
        enum Species species = GetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_SPECIES_OR_EGG);
        if (species == SPECIES_KARRABLAST)
            hasKarrablast = TRUE;
        else if (species == SPECIES_SHELMET)
            hasShelmet = TRUE;
    }
    return hasKarrablast && hasShelmet;
}
