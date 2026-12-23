package dev.zeorez.historicalnationsarsenal.registry;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Optional;

/**
 * Shared sound events. Content definitions refer to them by key (gameplay "sound": "rifle"), so new
 * weapons reuse these events without code. All sound files are original procedural recordings made
 * for this mod (tools/make_sounds.py).
 */
public final class HnaSounds {
    private HnaSounds() {}

    public static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, HistoricalNationsArsenal.MODID);
    private static final Map<String, RegistryObject<SoundEvent>> BY_KEY = new LinkedHashMap<>();

    public static final String[] KEYS = {
            "shot.tank", "shot.rifle", "shot.pistol", "shot.smg", "shot.mg", "shot.assault", "shot.launcher", "shot.su_rifle", "shot.su_pistol", "shot.su_smg", "shot.su_mg", "shot.su_assault",
            "shot.gb_pistol", "shot.gb_rifle", "shot.gb_smg", "shot.gb_mg", "shot.gb_launcher",
            "reload.bolt", "reload.magazine", "reload.belt", "reload.pistol", "empty", "grenade.throw",
            "equipment.binoculars", "equipment.bandage", "equipment.telephone", "equipment.toolkit", "equipment.pack"
    };

    static {
        for (String k : KEYS) {
            ResourceLocation id = new ResourceLocation(HistoricalNationsArsenal.MODID, k);
            BY_KEY.put(k, SOUNDS.register(k, () -> SoundEvent.createVariableRangeEvent(id)));
        }
    }

    public static void register(IEventBus modBus) { SOUNDS.register(modBus); }

    public static Optional<SoundEvent> get(String key) {
        RegistryObject<SoundEvent> r = BY_KEY.get(key);
        return r == null || !r.isPresent() ? Optional.empty() : Optional.of(r.get());
    }

    public static boolean known(String key) { return BY_KEY.containsKey(key); }
}
