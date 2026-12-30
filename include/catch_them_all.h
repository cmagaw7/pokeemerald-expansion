#ifndef GUARD_CATCH_THEM_ALL_H
#define GUARD_CATCH_THEM_ALL_H

// Catch Them All: hooks from engine code into src/catch_them_all_legends.c.
bool32 CatchThemAll_IsLandOnlyRoamer(enum Species species);
bool32 CatchThemAll_IsSeaRoute(u8 mapNum);
void CatchThemAll_OnRoamerBattleEnd(u32 roamerIndex, bool32 caught);
bool32 CatchThemAll_TakeRoamerWaveNews(void);
void CatchThemAll_CheckRoamerWavesOnLoad(void);
void CatchThemAll_RefreshRifts(void);

#endif // GUARD_CATCH_THEM_ALL_H
