package dev.zeorez.historicalnationsarsenal.naval;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.LinkedHashMap;
import java.util.Map;

/** Registry objects of the naval engine: one vessel entity type, one deployment kit per hull, sounds and a tab. */
public final class NavalRegistry {
    private NavalRegistry() {}
    private static final String MODID = HistoricalNationsArsenal.MODID;

    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, MODID);
    public static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, MODID);
    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, MODID);
    public static final DeferredRegister<CreativeModeTab> TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, MODID);

    public static final RegistryObject<EntityType<NavalVessel>> VESSEL = ENTITIES.register("naval_vessel",
            () -> EntityType.Builder.<NavalVessel>of(NavalVessel::new, MobCategory.MISC)
                    .sized(2f, 2f).clientTrackingRange(16).updateInterval(1).setShouldReceiveVelocityUpdates(false)
                    .build("naval_vessel"));

    public static final RegistryObject<EntityType<NavalShell>> SHELL = ENTITIES.register("naval_shell",
            () -> EntityType.Builder.<NavalShell>of(NavalShell::new, MobCategory.MISC)
                    .sized(.3f, .3f).clientTrackingRange(16).updateInterval(1).setShouldReceiveVelocityUpdates(true)
                    .build("naval_shell"));

    private static final DeferredRegister<net.minecraft.world.level.block.Block> BLOCKS=DeferredRegister.create(ForgeRegistries.BLOCKS,MODID);
    private static final DeferredRegister<net.minecraft.world.level.block.entity.BlockEntityType<?>> BLOCK_ENTITIES=DeferredRegister.create(ForgeRegistries.BLOCK_ENTITY_TYPES,MODID);
    public static final RegistryObject<HarbourCrane> CRANE=BLOCKS.register("harbour_crane_kit",HarbourCrane::new);
    public static final RegistryObject<net.minecraft.world.level.block.entity.BlockEntityType<HarbourCrane.Hoist>> HOIST=
            BLOCK_ENTITIES.register("harbour_crane",()->net.minecraft.world.level.block.entity.BlockEntityType.Builder.of(HarbourCrane.Hoist::new,CRANE.get()).build(null));
    public static final RegistryObject<Item> CRANE_ITEM=ITEMS.register("harbour_crane_kit",()->
            new net.minecraft.world.item.BlockItem(CRANE.get(),new Item.Properties().stacksTo(1)));
    public static final Map<String, RegistryObject<Item>> KITS = new LinkedHashMap<>();
    static {
        for (HullSpec s : HullSpec.all().values())
            KITS.put(s.id(), ITEMS.register(s.id() + "_kit", () -> new NavalKitItem(s.id(), new Item.Properties().stacksTo(1))));
    }

    public static final String[] SOUND_KEYS = {
            "naval.engine_small", "naval.engine_large", "naval.engine_start", "naval.hull_water", "naval.horn_small", "naval.horn_large",
            "naval.anchor", "naval.telegraph", "naval.cannon_large", "naval.cannon_medium", "naval.cannon_distant", "naval.shell_splash",
            "naval.shell_impact", "naval.turret_traverse", "naval.underwater", "naval.creak",
            "naval.engine_steam", "naval.engine_diesel", "naval.engine_stop", "naval.propeller", "naval.interior", "naval.winch", "naval.ice_crack",
            "naval.wave_slap", "naval.cannon_battleship"};
    private static final Map<String, RegistryObject<SoundEvent>> SOUND_BY_KEY = new LinkedHashMap<>();
    static {
        for (String k : SOUND_KEYS) {
            ResourceLocation id = ResourceLocation.fromNamespaceAndPath(MODID, k);
            SOUND_BY_KEY.put(k.substring(6), SOUNDS.register(k, () -> SoundEvent.createVariableRangeEvent(id)));
        }
    }
    public static SoundEvent sound(String shortKey) { return SOUND_BY_KEY.get(shortKey).get(); }

    public static final RegistryObject<CreativeModeTab> TAB = TABS.register("naval", () -> CreativeModeTab.builder()
            .title(Component.translatable("itemGroup.historical_nations_arsenal.naval"))
            .icon(() -> new ItemStack(KITS.get("de_bismarck").get()))
            .displayItems((params, out) -> { KITS.forEach((id, k) -> { if (id.startsWith("de_")) out.accept(k.get()); }); out.accept(CRANE_ITEM.get()); })
            .build());

    public static String nameKey(String hullId) { return "vessel.historical_nations_arsenal." + hullId; }

    public static void register(IEventBus bus) {
        BLOCKS.register(bus);
        BLOCK_ENTITIES.register(bus);
        ENTITIES.register(bus);
        ITEMS.register(bus);
        SOUNDS.register(bus);
        TABS.register(bus);
    }
}
