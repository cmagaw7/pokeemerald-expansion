// Catch Them All: the Egg Incubator, a key item that keeps up to EGG_INCUBATOR_SLOTS Eggs
// outside the party. Its Eggs hatch at the same pace as Eggs in the party (Flame Body counts too).
// A ready Egg joins the party to hatch; if the party is full, it hatches in the last party slot
// for the scene, then goes to the PC and the Pokemon that was there comes back.
#include "global.h"
#include "catch_them_all.h"
#include "daycare.h"
#include "event_data.h"
#include "party_menu.h"
#include "pokemon.h"
#include "pokemon_storage_system.h"
#include "string_util.h"
#include "strings.h"
#include "constants/pokemon.h"

// Party slot the Egg was in before the hatch scene, and the Pokemon it pushed out of the full party.
EWRAM_DATA static bool8 sHatchGoesToPC = FALSE;
EWRAM_DATA static bool8 sSentToPCMessagePending = FALSE;
EWRAM_DATA static struct Pokemon sDisplacedPartyMon = {0};

static const u8 sText_SlotEmpty[]       = _("Empty");
static const u8 sText_HatchingSoon[]    = _("Egg: hatching soon!");
static const u8 sText_CloseToHatching[] = _("Egg: moving inside");
static const u8 sText_NeedsTime[]       = _("Egg: needs more time");
static const u8 sText_LongTime[]        = _("Egg: a long time");

STATIC_ASSERT(sizeof(struct BoxPokemon) == EGG_INCUBATOR_SLOT_WORDS * sizeof(u32), EggIncubatorSlotSize);

static struct BoxPokemon *IncubatorSlot(u32 slot)
{
    return (struct BoxPokemon *)gSaveBlock3Ptr->incubatorEggs[slot];
}

static bool32 IsSlotFilled(u32 slot)
{
    struct BoxPokemon *egg = IncubatorSlot(slot);
    // An unchecked slot (an old save's spare bytes) reads as a Bad Egg; treat it as empty.
    return GetBoxMonData(egg, MON_DATA_SANITY_HAS_SPECIES) && !GetBoxMonData(egg, MON_DATA_SANITY_IS_BAD_EGG);
}

static s32 FirstEmptySlot(void)
{
    for (u32 slot = 0; slot < EGG_INCUBATOR_SLOTS; slot++)
    {
        if (!IsSlotFilled(slot))
            return slot;
    }
    return -1;
}

static bool32 HasRoomInPC(void)
{
    for (u32 box = 0; box < TOTAL_BOXES_COUNT; box++)
    {
        for (u32 position = 0; position < IN_BOX_COUNT; position++)
        {
            if (GetBoxMonDataAt(box, position, MON_DATA_SPECIES) == SPECIES_NONE)
                return TRUE;
        }
    }
    return FALSE;
}

static void MoveIncubatorEggToPartySlot(u32 slot, u32 partySlot)
{
    BoxMonToMon(IncubatorSlot(slot), &gParties[B_TRAINER_PLAYER][partySlot]);
    ZeroBoxMonData(IncubatorSlot(slot));
}

/// Same hints as the summary screen, by how many egg cycles are left.
static const u8 *EggStatusText(u32 slot)
{
    u32 cycles = GetBoxMonData(IncubatorSlot(slot), MON_DATA_FRIENDSHIP);
    if (cycles <= 5)
        return sText_HatchingSoon;
    if (cycles <= 10)
        return sText_CloseToHatching;
    if (cycles <= 40)
        return sText_NeedsTime;
    return sText_LongTime;
}

/// special: gStringVar1-3 = each slot's label, for the incubator's menus.
void CatchThemAll_BufferIncubatorSlots(void)
{
    u8 *const buffers[EGG_INCUBATOR_SLOTS] = { gStringVar1, gStringVar2, gStringVar3 };
    for (u32 slot = 0; slot < EGG_INCUBATOR_SLOTS; slot++)
        StringCopy(buffers[slot], IsSlotFilled(slot) ? EggStatusText(slot) : sText_SlotEmpty);
}

/// specialvar: how many Eggs are in the incubator.
u16 CatchThemAll_IncubatorEggCount(void)
{
    u32 count = 0;
    for (u32 slot = 0; slot < EGG_INCUBATOR_SLOTS; slot++)
        count += IsSlotFilled(slot);
    return count;
}

/// specialvar: how many Eggs are in the party.
u16 CatchThemAll_PartyEggCount(void)
{
    u32 count = 0;
    for (u32 i = 0; i < gPartiesCount[B_TRAINER_PLAYER]; i++)
    {
        if (GetMonData(&gParties[B_TRAINER_PLAYER][i], MON_DATA_IS_EGG))
            count++;
    }
    return count;
}

/// specialvar: whether the party Pokemon in VAR_0x8004 is an Egg.
bool16 CatchThemAll_IsChosenMonEgg(void)
{
    return gSpecialVar_0x8004 < PARTY_SIZE && GetMonData(&gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004], MON_DATA_IS_EGG);
}

/// special: moves the party Egg in VAR_0x8004 into the first empty slot.
void CatchThemAll_PutEggInIncubator(void)
{
    s32 slot = FirstEmptySlot();
    if (slot < 0 || !CatchThemAll_IsChosenMonEgg())
        return;
    CopyMon(IncubatorSlot(slot), &gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004].box, sizeof(struct BoxPokemon));
    ZeroMonData(&gParties[B_TRAINER_PLAYER][gSpecialVar_0x8004]);
    CompactPartySlots();
    CalculatePlayerPartyCount();
}

/// specialvar: moves the Egg in slot VAR_0x8005 to the end of the party. FALSE if the slot is empty or the party is full.
bool16 CatchThemAll_TakeEggFromIncubator(void)
{
    if (gSpecialVar_0x8005 >= EGG_INCUBATOR_SLOTS || !IsSlotFilled(gSpecialVar_0x8005) || CalculatePlayerPartyCount() >= PARTY_SIZE)
        return FALSE;
    MoveIncubatorEggToPartySlot(gSpecialVar_0x8005, gPartiesCount[B_TRAINER_PLAYER]);
    CalculatePlayerPartyCount();
    return TRUE;
}

/// special: the Day-Care Man's Egg goes into the incubator because the party is full.
void CatchThemAll_GiveDaycareEggToIncubator(void)
{
    s32 slot = FirstEmptySlot();
    if (slot < 0)
        return;
    // GiveEggFromDaycare puts the Egg in the last party slot, so keep that Pokemon aside meanwhile.
    struct Pokemon lastPartyMon = gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1];
    GiveEggFromDaycare();
    // No Egg was made (the parents can't breed): the pending flag is still set and the slot was not touched.
    if (FlagGet(FLAG_PENDING_DAYCARE_EGG))
        return;
    CopyMon(IncubatorSlot(slot), &gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1].box, sizeof(struct BoxPokemon));
    gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1] = lastPartyMon;
    CalculatePlayerPartyCount();
}

/// Called from TryToHatchEgg each egg cycle, after the party's Eggs. TRUE when an incubator Egg is
/// in the party and ready to hatch, with its party slot in VAR_0x8004.
bool32 CatchThemAll_TickIncubatorEggs(u32 cyclesToSubtract)
{
    for (u32 slot = 0; slot < EGG_INCUBATOR_SLOTS; slot++)
    {
        if (!IsSlotFilled(slot))
            continue;
        u32 cycles = GetBoxMonData(IncubatorSlot(slot), MON_DATA_FRIENDSHIP);
        if (cycles != 0)
        {
            cycles = (cycles >= cyclesToSubtract) ? cycles - cyclesToSubtract : cycles - 1;
            SetBoxMonData(IncubatorSlot(slot), MON_DATA_FRIENDSHIP, &cycles);
            continue;
        }
        if (CalculatePlayerPartyCount() < PARTY_SIZE)
        {
            gSpecialVar_0x8004 = gPartiesCount[B_TRAINER_PLAYER];
            MoveIncubatorEggToPartySlot(slot, gPartiesCount[B_TRAINER_PLAYER]);
            CalculatePlayerPartyCount();
            return TRUE;
        }
        if (HasRoomInPC())
        {
            sDisplacedPartyMon = gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1];
            MoveIncubatorEggToPartySlot(slot, PARTY_SIZE - 1);
            sHatchGoesToPC = TRUE;
            gSpecialVar_0x8004 = PARTY_SIZE - 1;
            return TRUE;
        }
        // Party and PC both full: the Egg waits in the incubator, ready.
    }
    return FALSE;
}

/// Called by the hatch scene just before it returns to the field.
void CatchThemAll_AfterEggHatch(void)
{
    if (!sHatchGoesToPC)
        return;
    sHatchGoesToPC = FALSE;
    GetMonNickname(&gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1], gStringVar1);
    CopyMonToPC(&gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1]);
    gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1] = sDisplacedPartyMon;
    CalculatePlayerPartyCount();
    sSentToPCMessagePending = TRUE;
}

/// specialvar: TRUE once after an incubator Pokemon went to the PC, with its name in gStringVar1.
bool16 CatchThemAll_TakeIncubatorPCMessage(void)
{
    bool16 pending = sSentToPCMessagePending;
    sSentToPCMessagePending = FALSE;
    return pending;
}
