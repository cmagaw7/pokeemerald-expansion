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
