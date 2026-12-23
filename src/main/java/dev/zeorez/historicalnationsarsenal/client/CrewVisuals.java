package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.compat.mts.TankMount;
import mcinterface1201.BuilderEntityLinkedSeat;
import minecrafttransportsimulator.entities.instances.PartSeat;
import net.minecraft.world.entity.Entity;
import java.util.Set;

/** The crew of a closed armoured vehicle cannot be seen from outside: players and villagers are wider than the hulls. */
public final class CrewVisuals {
    private CrewVisuals() {}
    private static final Set<String> OPEN=Set.of("su_btr40","su_btr152");

    public static boolean hidden(Entity e) {
        if (!(e.getVehicle() instanceof BuilderEntityLinkedSeat b) || !(b.entity instanceof PartSeat seat)) return false;
        var v=seat.vehicleOn;
        String id=v.definition.systemName;
        if (id.equals("de_251_8")) return true;   // no gun, both seats are under the armoured roof
        if (!TankMount.supports(v)) return false;
        // the driver sits at full size to see over the plate, and would reach through the narrow nose
        if (OPEN.contains(id)) return seat.placementDefinition.isController;
        // a commander who opened the hatch looks out of it
        return !(TankMount.commander(seat) && v.getOrCreateVariable("hatch").isActive);
    }
}
