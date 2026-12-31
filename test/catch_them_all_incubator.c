// Catch Them All: Egg Incubator (feature/egg-incubator-CM).
#include "global.h"
#include "catch_them_all.h"
#include "daycare.h"
#include "event_data.h"
#include "pokemon_storage_system.h"
#include "test/overworld_script.h"
#include "test/test.h"

u16 CatchThemAll_IncubatorEggCount(void);
void CatchThemAll_PutEggInIncubator(void);
bool16 CatchThemAll_TakeEggFromIncubator(void);
bool16 CatchThemAll_TakeIncubatorPCMessage(void);
void CatchThemAll_GiveDaycareEggToIncubator(void);

static void EmptyIncubator(void)
{
    memset(gSaveBlock3Ptr->incubatorEggs, 0, sizeof(gSaveBlock3Ptr->incubatorEggs));
}

static void GivePartyEgg(enum Species species, u32 cycles)
{
    u32 slot = CalculatePlayerPartyCount();
    CreateEgg(&gParties[B_TRAINER_PLAYER][slot], species, FALSE);
    SetMonData(&gParties[B_TRAINER_PLAYER][slot], MON_DATA_FRIENDSHIP, &cycles);
    CalculatePlayerPartyCount();
}

TEST("(Egg Incubator) An Egg moves from the party into the incubator and back")
{
    ZeroPlayerPartyMons();
    EmptyIncubator();
    RUN_OVERWORLD_SCRIPT( givemon SPECIES_WOBBUFFET, 50; );
    GivePartyEgg(SPECIES_TORCHIC, 20);

    gSpecialVar_0x8004 = 1;
    CatchThemAll_PutEggInIncubator();
    EXPECT_EQ(CalculatePlayerPartyCount(), 1);
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 1);

    gSpecialVar_0x8005 = 0;
    EXPECT(CatchThemAll_TakeEggFromIncubator());
    EXPECT_EQ(CalculatePlayerPartyCount(), 2);
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 0);
    EXPECT(GetMonData(&gParties[B_TRAINER_PLAYER][1], MON_DATA_IS_EGG));
    EXPECT_EQ(GetMonData(&gParties[B_TRAINER_PLAYER][1], MON_DATA_SPECIES), SPECIES_TORCHIC);
}

TEST("(Egg Incubator) Only Eggs go in, and it holds three")
{
    ZeroPlayerPartyMons();
    EmptyIncubator();
    RUN_OVERWORLD_SCRIPT( givemon SPECIES_WOBBUFFET, 50; );
    gSpecialVar_0x8004 = 0;
    CatchThemAll_PutEggInIncubator();
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 0);

    for (u32 i = 0; i < EGG_INCUBATOR_SLOTS + 1; i++)
        GivePartyEgg(SPECIES_TORCHIC, 20);
    for (u32 i = 0; i < EGG_INCUBATOR_SLOTS + 1; i++)
    {
        gSpecialVar_0x8004 = 1;
        CatchThemAll_PutEggInIncubator();
    }
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), EGG_INCUBATOR_SLOTS);
    EXPECT_EQ(CalculatePlayerPartyCount(), 2);
}

TEST("(Egg Incubator) Incubator Eggs count down and hatch into the party")
{
    ZeroPlayerPartyMons();
    EmptyIncubator();
    RUN_OVERWORLD_SCRIPT( givemon SPECIES_WOBBUFFET, 50; );
    GivePartyEgg(SPECIES_TORCHIC, 1);
    gSpecialVar_0x8004 = 1;
    CatchThemAll_PutEggInIncubator();

    EXPECT(!CatchThemAll_TickIncubatorEggs(1));
    EXPECT_EQ(CalculatePlayerPartyCount(), 1);
    EXPECT(CatchThemAll_TickIncubatorEggs(1));
    EXPECT_EQ(gSpecialVar_0x8004, 1);
    EXPECT_EQ(CalculatePlayerPartyCount(), 2);
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 0);
    CatchThemAll_AfterEggHatch();
    EXPECT(!CatchThemAll_TakeIncubatorPCMessage());
}

TEST("(Egg Incubator) With a full party, the hatched Pokemon goes to the PC and the party is unchanged")
{
    ZeroPlayerPartyMons();
    EmptyIncubator();
    ZeroBoxMonAt(0, 0);
    RUN_OVERWORLD_SCRIPT( givemon SPECIES_WOBBUFFET, 50; );
    GivePartyEgg(SPECIES_TORCHIC, 0);
    gSpecialVar_0x8004 = 1;
    CatchThemAll_PutEggInIncubator();
    RUN_OVERWORLD_SCRIPT(
        givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50;
        givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_PIKACHU, 50;
    );
    EXPECT_EQ(CalculatePlayerPartyCount(), PARTY_SIZE);

    EXPECT(CatchThemAll_TickIncubatorEggs(1));
    EXPECT_EQ(gSpecialVar_0x8004, PARTY_SIZE - 1);
    EXPECT_EQ(GetMonData(&gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1], MON_DATA_SPECIES), SPECIES_TORCHIC);
    CatchThemAll_AfterEggHatch();
    EXPECT_EQ(GetMonData(&gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1], MON_DATA_SPECIES), SPECIES_PIKACHU);
    EXPECT(CatchThemAll_TakeIncubatorPCMessage());
    EXPECT_EQ(GetBoxMonDataAt(gSpecialVar_MonBoxId, gSpecialVar_MonBoxPos, MON_DATA_SPECIES), SPECIES_TORCHIC);
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 0);
}

TEST("(Egg Incubator) The Day-Care Man puts an Egg in the incubator when the party is full")
{
    ZeroPlayerPartyMons();
    EmptyIncubator();
    RUN_OVERWORLD_SCRIPT(
        givemon SPECIES_PIKACHU, 100, gender=MON_MALE; givemon SPECIES_PIKACHU, 100, gender=MON_FEMALE;
        givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50;
        givemon SPECIES_WOBBUFFET, 50;
    );
    StorePokemonInDaycare(&gParties[B_TRAINER_PLAYER][0], &gSaveBlock1Ptr->daycare.mons[0]);
    StorePokemonInDaycare(&gParties[B_TRAINER_PLAYER][1], &gSaveBlock1Ptr->daycare.mons[1]); // both leave the party
    CompactPartySlots();
    RUN_OVERWORLD_SCRIPT( givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50; );
    EXPECT_EQ(CalculatePlayerPartyCount(), PARTY_SIZE);
    CatchThemAll_GiveDaycareEggToIncubator();
    EXPECT_EQ(CalculatePlayerPartyCount(), PARTY_SIZE);
    EXPECT_EQ(GetMonData(&gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1], MON_DATA_SPECIES), SPECIES_WOBBUFFET);
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 1);
}

TEST("(Egg Incubator) No Egg from the Day-Care Man means nothing goes in the incubator")
{
    ZeroPlayerPartyMons();
    EmptyIncubator();
    RUN_OVERWORLD_SCRIPT( givemon SPECIES_DITTO, 50; );
    StorePokemonInDaycare(&gParties[B_TRAINER_PLAYER][0], &gSaveBlock1Ptr->daycare.mons[0]);
    ZeroBoxMonData(&gSaveBlock1Ptr->daycare.mons[1].mon);
    RUN_OVERWORLD_SCRIPT(
        givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50;
        givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_WOBBUFFET, 50; givemon SPECIES_PIKACHU, 50;
    );
    FlagSet(FLAG_PENDING_DAYCARE_EGG);
    CatchThemAll_GiveDaycareEggToIncubator();
    EXPECT_EQ(CatchThemAll_IncubatorEggCount(), 0);
    EXPECT_EQ(GetMonData(&gParties[B_TRAINER_PLAYER][PARTY_SIZE - 1], MON_DATA_SPECIES), SPECIES_PIKACHU);
}
