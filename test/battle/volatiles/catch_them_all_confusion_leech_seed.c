// Catch Them All: playtest report (2026-12-31) of a Leech Seeded, confused Pokemon that seemed to take no
// damage from hitting itself. These check the self-hit still hurts with Leech Seed on either side.
#include "global.h"
#include "test/battle.h"

SINGLE_BATTLE_TEST("(Catch Them All) A Leech Seeded Pokemon that hurts itself in confusion loses HP")
{
    s16 selfHit;
    GIVEN {
        ASSUME(GetMoveEffect(MOVE_LEECH_SEED) == EFFECT_LEECH_SEED);
        PLAYER(SPECIES_WOBBUFFET) { Speed(2); }
        OPPONENT(SPECIES_WOBBUFFET) { Speed(1); }
    } WHEN {
        TURN { MOVE(opponent, MOVE_LEECH_SEED); }
        TURN { MOVE(opponent, MOVE_CONFUSE_RAY); }
        TURN { MOVE(player, MOVE_TACKLE, WITH_RNG(RNG_CONFUSION, TRUE)); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_LEECH_SEED, opponent);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_CONFUSE_RAY, opponent);
        MESSAGE("Wobbuffet is confused!");
        MESSAGE("It hurt itself in its confusion!");
        HP_BAR(player, captureDamage: &selfHit);
        MESSAGE("Wobbuffet's health is sapped by Leech Seed!");
    } THEN {
        EXPECT_GT(selfHit, 0);
    }
}

SINGLE_BATTLE_TEST("(Catch Them All) A confused Pokemon that seeded its foe still loses HP from hurting itself")
{
    s16 selfHit;
    GIVEN {
        PLAYER(SPECIES_WOBBUFFET) { Speed(2); }
        OPPONENT(SPECIES_WOBBUFFET) { Speed(1); }
    } WHEN {
        TURN { MOVE(player, MOVE_LEECH_SEED); }
        TURN { MOVE(opponent, MOVE_CONFUSE_RAY); }
        TURN { MOVE(player, MOVE_TACKLE, WITH_RNG(RNG_CONFUSION, TRUE)); }
    } SCENE {
        ANIMATION(ANIM_TYPE_MOVE, MOVE_LEECH_SEED, player);
        ANIMATION(ANIM_TYPE_MOVE, MOVE_CONFUSE_RAY, opponent);
        MESSAGE("Wobbuffet is confused!");
        MESSAGE("It hurt itself in its confusion!");
        HP_BAR(player, captureDamage: &selfHit);
    } THEN {
        EXPECT_GT(selfHit, 0);
    }
}
