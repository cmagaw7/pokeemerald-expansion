#ifndef GUARD_CONSTANTS_CATCH_THEM_ALL_H
#define GUARD_CONSTANTS_CATCH_THEM_ALL_H

// Catch Them All: which regional tourist is asking, for CatchThemAll_ChangeToRegionalForm (VAR_0x8005).
#define TOURIST_GALAR  0
#define TOURIST_HISUI  1
#define TOURIST_PALDEA 2

// Results of CatchThemAll_ChangeToRegionalForm and CatchThemAll_CheckShellSwapPair.
#define REGIONAL_FORM_NOT_ELIGIBLE 0
#define REGIONAL_FORM_CHANGED      1
#define REGIONAL_FORM_IS_EGG       2
#define REGIONAL_FORM_ALREADY      3 // already this region's form, or evolved from it

// Legendary roamer waves (VAR_ROAMER_WAVE): 1 Gen 1 birds, 2 Gen 2 beasts, 3 lake trio and Cresselia, 4 Tornadus and Thundurus.
#define ROAMER_WAVE_COUNT  4
#define ROAMER_WAVES_DONE  (ROAMER_WAVE_COUNT + 1)
#define ROAMER_WAVE_LEVEL  50

// Rift kinds, for CatchThemAll_GetRiftKindHere.
#define RIFT_NONE          0
#define RIFT_ULTRA_WORMHOLE 1
#define RIFT_TIME          2
#define ELITE_FOUR_PHASE_2_LEVEL_BOOST 12 // Elite Four and Champion levels on the phase 2 run and later
#define LEGEND_LEVEL 70 // phase 2 static legendaries and rift finales
#define RIFT_LEVEL         60

#endif // GUARD_CONSTANTS_CATCH_THEM_ALL_H
