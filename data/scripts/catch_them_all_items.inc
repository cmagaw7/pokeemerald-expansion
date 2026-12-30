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

CatchThemAll_Text_AndThereIsMore:
	.string "…And another news flash just came in!$"
