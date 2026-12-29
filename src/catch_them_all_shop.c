// Catch Them All: a post-game shop on Lilycove Department Store 3F that sells more of each
// one-copy evolution item, but only items the player has already found once.
#include "global.h"
#include "event_data.h"
#include "shop.h"
#include "constants/flags.h"
#include "constants/items.h"

struct DiscoveredShopItem
{
    u16 item;
    u16 foundFlag; // set when the player got the first copy (item ball or gift)
};

static const struct DiscoveredShopItem sDiscoveredShopItems[] =
{
    { ITEM_UPGRADE,             FLAG_RECEIVED_UPGRADE },
    { ITEM_DUBIOUS_DISC,        FLAG_RECEIVED_SUN_STONE_MOSSDEEP }, // the Space Center gift is a Dubious Disc now
    { ITEM_PROTECTOR,           FLAG_ITEM_ROUTE_111_PROTECTOR },
    { ITEM_REAPER_CLOTH,        FLAG_ITEM_ABANDONED_SHIP_HIDDEN_FLOOR_ROOM_REAPER_CLOTH },
    { ITEM_SACHET,              FLAG_RECEIVED_SACHET },
    { ITEM_WHIPPED_DREAM,       FLAG_ITEM_ROUTE_119_WHIPPED_DREAM },
    { ITEM_TART_APPLE,          FLAG_RECEIVED_BERRY_MASTER_APPLES },
    { ITEM_SWEET_APPLE,         FLAG_RECEIVED_BERRY_MASTER_APPLES },
    { ITEM_SYRUPY_APPLE,        FLAG_RECEIVED_BERRY_MASTER_APPLES },
    { ITEM_CRACKED_POT,         FLAG_RECEIVED_CRACKED_POT },
    { ITEM_UNREMARKABLE_TEACUP, FLAG_RECEIVED_UNREMARKABLE_TEACUP },
    { ITEM_STRAWBERRY_SWEET,    FLAG_RECEIVED_SWEET_WINSTRATES },
    { ITEM_PEAT_BLOCK,          FLAG_ITEM_SAFARI_ZONE_NORTH_PEAT_BLOCK },
    { ITEM_BLACK_AUGURITE,      FLAG_ITEM_SAFARI_ZONE_NORTH_BLACK_AUGURITE },
    { ITEM_AUSPICIOUS_ARMOR,    FLAG_ITEM_MAGMA_HIDEOUT_1F_AUSPICIOUS_ARMOR },
    { ITEM_MALICIOUS_ARMOR,     FLAG_ITEM_MAGMA_HIDEOUT_1F_MALICIOUS_ARMOR },
    { ITEM_METAL_ALLOY,         FLAG_RECEIVED_METAL_ALLOY },
};

// Room for every item plus the ITEM_NONE that ends a mart list.
static EWRAM_DATA u16 sItemsForSale[ARRAY_COUNT(sDiscoveredShopItems) + 1] = {0};

/// Fills sItemsForSale with the found items and returns how many there are.
static u32 BuildDiscoveredItemList(void)
{
    u32 count = 0;
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sDiscoveredShopItems); i++)
    {
        if (FlagGet(sDiscoveredShopItems[i].foundFlag))
            sItemsForSale[count++] = sDiscoveredShopItems[i].item;
    }
    sItemsForSale[count] = ITEM_NONE;
    return count;
}

/// specialvar: how many items the shop can sell right now.
u16 CountDiscoveredEvolutionItems(void)
{
    return BuildDiscoveredItemList();
}

/// special: opens the shop with the found items. The script must `waitstate` after it.
void OpenDiscoveredEvolutionItemShop(void)
{
    BuildDiscoveredItemList();
    CreatePokemartMenu(sItemsForSale);
}
