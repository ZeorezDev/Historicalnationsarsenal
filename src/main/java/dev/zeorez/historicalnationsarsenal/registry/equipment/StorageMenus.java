package dev.zeorez.historicalnationsarsenal.registry.equipment;

import net.minecraft.core.NonNullList;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.ContainerHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import dev.zeorez.historicalnationsarsenal.registry.HnaSounds;

/**
 * Backpacks, pouches and map cases: a small inventory stored on the item. The container is bound to the
 * exact stack in the player's hand; storage items placed inside are handed back on close so containers
 * never nest, and the menu closes if the stack leaves the hand.
 */
public final class StorageMenus {
    private StorageMenus() {}

    private static final MenuType<?>[] TYPES = {MenuType.GENERIC_9x1, MenuType.GENERIC_9x2, MenuType.GENERIC_9x3,
            MenuType.GENERIC_9x4, MenuType.GENERIC_9x5, MenuType.GENERIC_9x6};

    public static void open(ServerPlayer player, InteractionHand hand, ItemStack stack, int rows) {
        BoundContainer c = new BoundContainer(player, hand, stack, rows * 9);
        HnaSounds.get("equipment.pack").ifPresent(s -> player.level().playSound(null, player.getX(), player.getY(), player.getZ(), s, SoundSource.PLAYERS, 0.7f, 1f));
        player.openMenu(new SimpleMenuProvider((id, inv, p) ->
                new ChestMenu(TYPES[rows - 1], id, inv, c, rows), stack.getHoverName()));
    }

    private static final class BoundContainer extends SimpleContainer {
        private final ServerPlayer player;
        private final InteractionHand hand;
        private final ItemStack stack;

        BoundContainer(ServerPlayer player, InteractionHand hand, ItemStack stack, int size) {
            super(size);
            this.player = player; this.hand = hand; this.stack = stack;
            NonNullList<ItemStack> items = NonNullList.withSize(size, ItemStack.EMPTY);
            CompoundTag tag = stack.getTagElement("HnaStorage");
            if (tag != null) ContainerHelper.loadAllItems(tag, items);
            for (int i = 0; i < size; i++) setItem(i, items.get(i));
        }

        @Override public boolean stillValid(Player p) { return p == player && player.getItemInHand(hand) == stack; }

        @Override
        public boolean canPlaceItem(int slot, ItemStack s) { return !isStorage(s); }

        private static boolean isStorage(ItemStack s) {
            return s.getItem() instanceof EquipmentItem e && e.function().equals("storage");
        }

        @Override
        public void stopOpen(Player p) {
            NonNullList<ItemStack> items = NonNullList.withSize(getContainerSize(), ItemStack.EMPTY);
            for (int i = 0; i < getContainerSize(); i++) {
                ItemStack s = getItem(i);
                if (isStorage(s)) { setItem(i, ItemStack.EMPTY); if (!player.getInventory().add(s)) player.drop(s, false); }
                else items.set(i, s);
            }
            ContainerHelper.saveAllItems(stack.getOrCreateTagElement("HnaStorage"), items, true);
            super.stopOpen(p);
        }
    }
}
