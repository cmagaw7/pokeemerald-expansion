@ Catch Them All: item sources that need their own scripts (see docs/design/Item and form sources.md).

@ A visible pile of Gimmighoul Coins on Mt. Pyre. The object's flag hides it once taken.
CatchThemAll_EventScript_GimmighoulCoinPile::
	finditem ITEM_GIMMIGHOUL_COIN, 100
	end

@ Run after winning or catching against a wild Gimmighoul; VAR_0x8004 holds the coins it dropped.
CatchThemAll_EventScript_GimmighoulDroppedCoins::
	lockall
	msgbox CatchThemAll_Text_GimmighoulDroppedCoins, MSGBOX_DEFAULT
	giveitem ITEM_GIMMIGHOUL_COIN, VAR_0x8004
	releaseall
	end

@ Victory Road B1F: gives a Metal Alloy once the player is Champion.
CatchThemAll_EventScript_MetalAlloyHiker::
	lock
	faceplayer
	goto_if_set FLAG_RECEIVED_METAL_ALLOY, CatchThemAll_EventScript_MetalAlloyHikerDone
	goto_if_unset FLAG_SYS_GAME_CLEAR, CatchThemAll_EventScript_MetalAlloyHikerNotYet
	msgbox CatchThemAll_Text_MetalAlloyHikerGive, MSGBOX_DEFAULT
	giveitem ITEM_METAL_ALLOY
	goto_if_eq VAR_RESULT, FALSE, Common_EventScript_ShowBagIsFull
	setflag FLAG_RECEIVED_METAL_ALLOY
	msgbox CatchThemAll_Text_MetalAlloyHikerDone, MSGBOX_DEFAULT
	release
	end

CatchThemAll_EventScript_MetalAlloyHikerNotYet::
	msgbox CatchThemAll_Text_MetalAlloyHikerNotYet, MSGBOX_DEFAULT
	release
	end

CatchThemAll_EventScript_MetalAlloyHikerDone::
	msgbox CatchThemAll_Text_MetalAlloyHikerDone, MSGBOX_DEFAULT
	release
	end

CatchThemAll_Text_GimmighoulDroppedCoins:
	.string "The GIMMIGHOUL dropped some coins!$"

CatchThemAll_Text_MetalAlloyHikerNotYet:
	.string "I dig for rare metal in this cave.\p"
	.string "I'll only trade stories with the\n"
	.string "CHAMPION, though. Come back then!$"

CatchThemAll_Text_MetalAlloyHikerGive:
	.string "Whoa, the new CHAMPION!\p"
	.string "I dug this odd metal out of the\n"
	.string "walls here. Some DURALUDON love it.\l"
	.string "You can have it!$"

CatchThemAll_Text_MetalAlloyHikerDone:
	.string "A DURALUDON that eats METAL ALLOY\n"
	.string "grows into something huge, I hear.$"

@ Catch Them All: a news flash after a roamer wave starts (the report text is in gStringVar4).
CatchThemAll_EventScript_RoamerWaveNews::
	lockall
	msgbox CatchThemAll_Text_RoamerNewsIntro, MSGBOX_DEFAULT
	message gStringVar4
	waitmessage
	waitbuttonpress
	closemessage
	releaseall
	end

CatchThemAll_Text_RoamerNewsIntro:
	.string "The POKéNAV picked up a news flash!$"

@ Catch Them All: the Pokemon Center 2F deliveryman hands over each waiting mythical gift (and the Shiny Charm).
CatchThemAll_EventScript_DeliverGift::
	lock
	faceplayer
	msgbox CatchThemAll_Text_DeliveryForYou, MSGBOX_DEFAULT
CatchThemAll_EventScript_DeliverNextGift::
	specialvar VAR_RESULT, CatchThemAll_GiveNextGift
	goto_if_eq VAR_RESULT, MON_CANT_GIVE, CatchThemAll_EventScript_DeliveryNoRoom
	goto_if_eq VAR_0x8004, SPECIES_NONE, CatchThemAll_EventScript_DeliveredItem
	goto_if_eq VAR_0x8004, SPECIES_EGG, CatchThemAll_EventScript_DeliveredEgg
	bufferspeciesname STR_VAR_1, VAR_0x8004
	playfanfare MUS_OBTAIN_ITEM
	message CatchThemAll_Text_ReceivedMythical
	waitmessage
	waitfanfare
	call_if_eq VAR_RESULT, MON_GIVEN_TO_PC, CatchThemAll_EventScript_DeliveredToPC
	call_if_ne VAR_0x8005, ITEM_NONE, CatchThemAll_EventScript_DeliveredExtraItem
	goto CatchThemAll_EventScript_DeliveryMore

CatchThemAll_EventScript_DeliveredEgg::
	playfanfare MUS_OBTAIN_ITEM
	message CatchThemAll_Text_ReceivedEgg
	waitmessage
	waitfanfare
	call_if_eq VAR_RESULT, MON_GIVEN_TO_PC, CatchThemAll_EventScript_DeliveredToPC
	goto CatchThemAll_EventScript_DeliveryMore

CatchThemAll_EventScript_DeliveredItem::
	bufferitemname STR_VAR_1, VAR_0x8005
	playfanfare MUS_OBTAIN_ITEM
	message CatchThemAll_Text_ReceivedItem
	waitmessage
	waitfanfare
	msgbox CatchThemAll_Text_ShinyCharmExplain, MSGBOX_DEFAULT
	goto CatchThemAll_EventScript_DeliveryMore

CatchThemAll_EventScript_DeliveredToPC::
	msgbox CatchThemAll_Text_SentToPC, MSGBOX_DEFAULT
	return

CatchThemAll_EventScript_DeliveredExtraItem::
	bufferitemname STR_VAR_2, VAR_0x8005
	msgbox CatchThemAll_Text_AlsoItem, MSGBOX_DEFAULT
	return

CatchThemAll_EventScript_DeliveryMore::
	specialvar VAR_RESULT, CatchThemAll_HasPendingGift
	goto_if_eq VAR_RESULT, TRUE, CatchThemAll_EventScript_DeliverNextGift
	msgbox CatchThemAll_Text_DeliveryDone, MSGBOX_DEFAULT
	release
	end

CatchThemAll_EventScript_DeliveryNoRoom::
	msgbox CatchThemAll_Text_DeliveryNoRoom, MSGBOX_DEFAULT
	release
	end

CatchThemAll_Text_DeliveryForYou:
	.string "Hello! I have a special delivery\n"
	.string "for you. Here you go!$"

CatchThemAll_Text_ReceivedMythical:
	.string "{PLAYER} received {STR_VAR_1}!$"

CatchThemAll_Text_ReceivedEgg:
	.string "{PLAYER} received a POKéMON EGG!$"

CatchThemAll_Text_ReceivedItem:
	.string "{PLAYER} received the {STR_VAR_1}!$"

CatchThemAll_Text_SentToPC:
	.string "Your party is full, so it was sent\n"
	.string "to the PC.$"

CatchThemAll_Text_AlsoItem:
	.string "It came with a {STR_VAR_2}, too!$"

CatchThemAll_Text_ShinyCharmExplain:
	.string "It's for catching every POKéMON\n"
	.string "first found in HOENN's era!\p"
	.string "They say it makes shiny POKéMON\n"
	.string "easier to find.$"

CatchThemAll_Text_DeliveryDone:
	.string "Please come again!$"

CatchThemAll_Text_DeliveryNoRoom:
	.string "Oh, your party and PC are full.\n"
	.string "Please make room, then come back!$"

@ Catch Them All: an Ultra Wormhole or time rift on a route (see src/catch_them_all_legends.c).
CatchThemAll_EventScript_Rift::
	lock
	specialvar VAR_0x8004, CatchThemAll_GetRiftKindHere
	goto_if_eq VAR_0x8004, RIFT_NONE, CatchThemAll_EventScript_RiftGone
	goto_if_eq VAR_0x8004, RIFT_TIME, CatchThemAll_EventScript_TimeRiftAsk
	msgbox CatchThemAll_Text_UltraWormholeAsk, MSGBOX_YESNO
	goto CatchThemAll_EventScript_RiftAnswer
CatchThemAll_EventScript_TimeRiftAsk::
	msgbox CatchThemAll_Text_TimeRiftAsk, MSGBOX_YESNO
CatchThemAll_EventScript_RiftAnswer::
	goto_if_eq VAR_RESULT, NO, CatchThemAll_EventScript_RiftGone
	closemessage
	@ setwildbattle marks the next battle as a single battle; the special then swaps in the rift Pokemon.
	setwildbattle SPECIES_NIHILEGO, RIFT_LEVEL
	specialvar VAR_RESULT, CatchThemAll_SetupRiftBattle
	goto_if_eq VAR_RESULT, FALSE, CatchThemAll_EventScript_WormholeGift
	waitse
	playse SE_M_TELEPORT
	dowildbattle
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_eq VAR_RESULT, B_OUTCOME_CAUGHT, CatchThemAll_EventScript_RiftCloses
	goto_if_eq VAR_RESULT, B_OUTCOME_WON, CatchThemAll_EventScript_RiftCloses
	release
	end

CatchThemAll_EventScript_RiftCloses::
	specialvar VAR_0x8004, CatchThemAll_GetRiftKindHere
	special CatchThemAll_MoveRift
	removeobject VAR_LAST_TALKED
	msgbox CatchThemAll_Text_RiftCloses, MSGBOX_DEFAULT
	release
	end

CatchThemAll_EventScript_RiftGone::
	release
	end

CatchThemAll_Text_UltraWormholeAsk:
	.string "A ring of strange light hangs in\n"
	.string "the air. An ULTRA WORMHOLE!\p"
	.string "Something is moving inside.\n"
	.string "Reach into it?$"

CatchThemAll_Text_TimeRiftAsk:
	.string "The air here ripples like heat.\n"
	.string "A rift in time!\p"
	.string "A POKéMON from the far past or\n"
	.string "future is stirring. Reach in?$"

CatchThemAll_Text_RiftCloses:
	.string "The rift closed…\p"
	.string "Another one must have opened\n"
	.string "somewhere else in HOENN.$"

CatchThemAll_EventScript_WormholeGift::
	goto_if_eq VAR_0x8005, MON_CANT_GIVE, CatchThemAll_EventScript_WormholeGiftNoRoom
	playfanfare MUS_OBTAIN_ITEM
	message CatchThemAll_Text_CosmogCameOut
	waitmessage
	waitfanfare
	call_if_eq VAR_0x8005, MON_GIVEN_TO_PC, CatchThemAll_EventScript_DeliveredToPC
	goto CatchThemAll_EventScript_RiftCloses

CatchThemAll_EventScript_WormholeGiftNoRoom::
	msgbox CatchThemAll_Text_CosmogNoRoom, MSGBOX_DEFAULT
	release
	end

CatchThemAll_Text_CosmogCameOut:
	.string "Two tiny POKéMON floated out of\n"
	.string "the wormhole. {PLAYER} got COSMOG!$"

CatchThemAll_Text_CosmogNoRoom:
	.string "Something small is waiting inside,\n"
	.string "but your party and PC are full.$"

@ Catch Them All: a phase 2 legendary standing on the map (see sStaticLegends in src/catch_them_all_legends.c).
CatchThemAll_EventScript_StaticLegend::
	lock
	specialvar VAR_0x8004, CatchThemAll_GetTalkedLegend
	goto_if_eq VAR_0x8004, SPECIES_NONE, CatchThemAll_EventScript_LegendDone
	playmoncry VAR_0x8004, CRY_MODE_ENCOUNTER
	delay 40
	waitmoncry
	@ setwildbattle marks the next battle as a single battle; the special then swaps in the legendary.
	setwildbattle SPECIES_MEWTWO, LEGEND_LEVEL
	special CatchThemAll_SetupLegendBattle
	setflag FLAG_SYS_CTRL_OBJ_DELETE
	dowildbattle
	clearflag FLAG_SYS_CTRL_OBJ_DELETE
	specialvar VAR_RESULT, GetBattleOutcome
	goto_if_ne VAR_RESULT, B_OUTCOME_CAUGHT, CatchThemAll_EventScript_LegendDone
	removeobject VAR_LAST_TALKED
	special CatchThemAll_RefreshLegends
CatchThemAll_EventScript_LegendDone::
	release
	end

@ ---------------------------------------------------------------------------------------------
@ Egg Incubator (feature/egg-incubator-CM): a key item that keeps up to 3 Eggs outside the party.
@ The Day-Care Man gives it with your first Egg, and puts new Eggs in it while your party is full.

CatchThemAll_EventScript_GiveEggIncubator::
	msgbox CatchThemAll_Text_DaycareManIncubator, MSGBOX_DEFAULT
	giveitem ITEM_EGG_INCUBATOR
	setflag FLAG_RECEIVED_EGG_INCUBATOR
	msgbox CatchThemAll_Text_DaycareManIncubatorHowTo, MSGBOX_DEFAULT
	release
	end

CatchThemAll_EventScript_DaycareEggToIncubator::
	specialvar VAR_RESULT, CatchThemAll_IncubatorEggCount
	goto_if_eq VAR_RESULT, EGG_INCUBATOR_SLOTS, Route117_EventScript_DaycareNoRoomForEgg
	msgbox CatchThemAll_Text_DaycareManUseIncubator, MSGBOX_DEFAULT
	message Route117_Text_ReceivedEgg
	playfanfare MUS_LEVEL_UP
	waitfanfare
	waitbuttonpress
	special CatchThemAll_GiveDaycareEggToIncubator
	msgbox CatchThemAll_Text_EggWentIntoIncubator, MSGBOX_DEFAULT
	release
	end

CatchThemAll_EventScript_IncubatorHatchSentToPC::
	msgbox CatchThemAll_Text_IncubatorHatchSentToPC, MSGBOX_DEFAULT
	return

CatchThemAll_EventScript_EggIncubator::
	lockall
	special CatchThemAll_BufferIncubatorSlots
	msgbox CatchThemAll_Text_IncubatorStatus, MSGBOX_DEFAULT
	message CatchThemAll_Text_IncubatorWhatToDo
	waitmessage
	dynmultipush CatchThemAll_Text_PutEggIn, 0
	dynmultipush CatchThemAll_Text_TakeEggOut, 1
	dynmultipush gText_Cancel2, 2
	dynmultistack 0, 0, FALSE, 3, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	closemessage
	goto_if_eq VAR_RESULT, 0, CatchThemAll_EventScript_IncubatorPutIn
	goto_if_eq VAR_RESULT, 1, CatchThemAll_EventScript_IncubatorTakeOut
	releaseall
	end

CatchThemAll_EventScript_IncubatorPutIn::
	specialvar VAR_RESULT, CatchThemAll_IncubatorEggCount
	goto_if_eq VAR_RESULT, EGG_INCUBATOR_SLOTS, CatchThemAll_EventScript_IncubatorFull
	specialvar VAR_RESULT, CatchThemAll_PartyEggCount
	goto_if_eq VAR_RESULT, 0, CatchThemAll_EventScript_IncubatorNoPartyEgg
	msgbox CatchThemAll_Text_ChooseEggToPutIn, MSGBOX_DEFAULT
	special ChoosePartyMon
	goto_if_ge VAR_0x8004, PARTY_SIZE, CatchThemAll_EventScript_IncubatorDone
	specialvar VAR_RESULT, CatchThemAll_IsChosenMonEgg
	goto_if_eq VAR_RESULT, FALSE, CatchThemAll_EventScript_IncubatorNotAnEgg
	special CatchThemAll_PutEggInIncubator
	playse SE_PC_LOGIN
	msgbox CatchThemAll_Text_PutEggInDone, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorTakeOut::
	specialvar VAR_RESULT, CatchThemAll_IncubatorEggCount
	goto_if_eq VAR_RESULT, 0, CatchThemAll_EventScript_IncubatorEmpty
	specialvar VAR_RESULT, CalculatePlayerPartyCount
	goto_if_eq VAR_RESULT, PARTY_SIZE, CatchThemAll_EventScript_IncubatorPartyFull
	special CatchThemAll_BufferIncubatorSlots
	message CatchThemAll_Text_WhichEgg
	waitmessage
	dynmultipush CatchThemAll_Text_Slot1, 0
	dynmultipush CatchThemAll_Text_Slot2, 1
	dynmultipush CatchThemAll_Text_Slot3, 2
	dynmultipush gText_Cancel2, 3
	dynmultistack 0, 0, FALSE, 4, FALSE, 0, DYN_MULTICHOICE_CB_NONE
	closemessage
	goto_if_ge VAR_RESULT, EGG_INCUBATOR_SLOTS, CatchThemAll_EventScript_IncubatorDone
	copyvar VAR_0x8005, VAR_RESULT
	specialvar VAR_RESULT, CatchThemAll_TakeEggFromIncubator
	goto_if_eq VAR_RESULT, FALSE, CatchThemAll_EventScript_IncubatorSlotEmpty
	playse SE_PC_LOGIN
	msgbox CatchThemAll_Text_TakeEggOutDone, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorFull::
	msgbox CatchThemAll_Text_IncubatorFull, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorNoPartyEgg::
	msgbox CatchThemAll_Text_NoPartyEgg, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorNotAnEgg::
	msgbox CatchThemAll_Text_NotAnEgg, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorEmpty::
	msgbox CatchThemAll_Text_IncubatorEmpty, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorPartyFull::
	msgbox CatchThemAll_Text_IncubatorPartyFull, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorSlotEmpty::
	msgbox CatchThemAll_Text_SlotEmpty, MSGBOX_DEFAULT
	releaseall
	end

CatchThemAll_EventScript_IncubatorDone::
	releaseall
	end

CatchThemAll_Text_DaycareManIncubator:
	.string "Oh, and take this along, too.\p"
	.string "It's an EGG INCUBATOR. It keeps up\n"
	.string "to three EGGS warm for you.$"

CatchThemAll_Text_DaycareManIncubatorHowTo:
	.string "Use it from your BAG to put EGGS in\n"
	.string "or take them out.\p"
	.string "They hatch as you walk, same as\n"
	.string "EGGS in your party.\p"
	.string "And if your party's full, I'll put\n"
	.string "new EGGS straight in there.$"

CatchThemAll_Text_DaycareManUseIncubator:
	.string "Your party's full, but there's room\n"
	.string "in your EGG INCUBATOR.$"

CatchThemAll_Text_EggWentIntoIncubator:
	.string "The EGG went into the\n"
	.string "EGG INCUBATOR.$"

CatchThemAll_Text_IncubatorHatchSentToPC:
	.string "Your party was full, so\n"
	.string "{STR_VAR_1} was sent to the PC.$"

CatchThemAll_Text_IncubatorStatus:
	.string "EGG INCUBATOR\n"
	.string "1: {STR_VAR_1}\p"
	.string "2: {STR_VAR_2}\n"
	.string "3: {STR_VAR_3}$"

CatchThemAll_Text_IncubatorWhatToDo:
	.string "What would you like to do?$"

CatchThemAll_Text_PutEggIn:
	.string "Put an EGG in$"

CatchThemAll_Text_TakeEggOut:
	.string "Take an EGG out$"

CatchThemAll_Text_ChooseEggToPutIn:
	.string "Choose an EGG to put in.$"

CatchThemAll_Text_PutEggInDone:
	.string "The EGG went into the\n"
	.string "EGG INCUBATOR.$"

CatchThemAll_Text_WhichEgg:
	.string "Which EGG?$"

CatchThemAll_Text_Slot1:
	.string "1: {STR_VAR_1}$"

CatchThemAll_Text_Slot2:
	.string "2: {STR_VAR_2}$"

CatchThemAll_Text_Slot3:
	.string "3: {STR_VAR_3}$"

CatchThemAll_Text_TakeEggOutDone:
	.string "The EGG joined your party.$"

CatchThemAll_Text_IncubatorFull:
	.string "The EGG INCUBATOR is full.$"

CatchThemAll_Text_NoPartyEgg:
	.string "There's no EGG in your party.$"

CatchThemAll_Text_NotAnEgg:
	.string "Only EGGS fit in the\n"
	.string "EGG INCUBATOR.$"

CatchThemAll_Text_IncubatorEmpty:
	.string "The EGG INCUBATOR is empty.$"

CatchThemAll_Text_IncubatorPartyFull:
	.string "Your party is full. Make room\n"
	.string "first.$"

CatchThemAll_Text_SlotEmpty:
	.string "That slot is empty.$"
