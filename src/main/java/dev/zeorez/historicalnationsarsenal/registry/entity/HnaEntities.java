package dev.zeorez.historicalnationsarsenal.registry.entity;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

public final class HnaEntities {
    private HnaEntities() {}

    public static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, HistoricalNationsArsenal.MODID);

    /** Thrown grenades and launcher warheads: one shared entity, behaviour set by the firing item. */
    public static final RegistryObject<EntityType<ExplosiveProjectile>> EXPLOSIVE = ENTITIES.register("explosive_projectile",
            () -> EntityType.Builder.<ExplosiveProjectile>of(ExplosiveProjectile::new, MobCategory.MISC)
                    .sized(0.3f, 0.3f).clientTrackingRange(8).updateInterval(2).build("explosive_projectile"));

    public static void register(IEventBus modBus) { ENTITIES.register(modBus); }
}
