package dev.zeorez.historicalnationsarsenal.naval;

import net.minecraftforge.common.ForgeConfigSpec;

/** Naval engine settings: fictional gameplay physics (server) and visual comfort and quality (client). */
public final class NavalConfig {
    private NavalConfig() {}

    public static final ForgeConfigSpec SERVER_SPEC, CLIENT_SPEC;
    public static final ForgeConfigSpec.DoubleValue SPEED_MULTIPLIER, ACCEL_MULTIPLIER, TURN_MULTIPLIER, FUEL_USE, COLLISION_DAMAGE;
    public static final ForgeConfigSpec.BooleanValue REQUIRE_FUEL, PROTECT_VESSELS, CREATIVE_DEPLOY_ANYWHERE, ICE_BREAKING, ICE_STOPS_SHIPS;
    public static final ForgeConfigSpec.IntValue ICE_THICKNESS;
    public static final ForgeConfigSpec.IntValue MAX_VESSELS_PER_PLAYER;
    public static final ForgeConfigSpec.DoubleValue GUN_HULL_DAMAGE, GUN_BLAST, GUN_RELOAD;
    public static final ForgeConfigSpec.BooleanValue GUN_EXPLOSIONS, COMBAT_WITHOUT_HNC;
    public static final ForgeConfigSpec.ConfigValue<String> VESSEL_COMBAT;

    public enum Quality { LOW, MEDIUM, HIGH, ULTRA }
    public static final ForgeConfigSpec.EnumValue<Quality> EFFECTS_QUALITY;
    public static final ForgeConfigSpec.BooleanValue SCREEN_SHAKE;
    public static final ForgeConfigSpec.DoubleValue SHAKE_INTENSITY, NAVAL_VOLUME;
    public static final ForgeConfigSpec.IntValue EFFECT_DISTANCE;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("HNA naval engine. All values are fictional gameplay numbers; hull data is in hna/naval/hulls.json.").push("naval");
        SPEED_MULTIPLIER = b.comment("Scales every vessel's top speed.").defineInRange("speedMultiplier", 1.0, 0.1, 4.0);
        ACCEL_MULTIPLIER = b.comment("Scales acceleration and braking. Lower values make ships feel heavier.").defineInRange("accelerationMultiplier", 1.0, 0.1, 4.0);
        TURN_MULTIPLIER = b.comment("Scales rate of turn.").defineInRange("turnMultiplier", 1.0, 0.1, 4.0);
        FUEL_USE = b.comment("Scales fuel consumption. 0 disables consumption.").defineInRange("fuelUse", 1.0, 0.0, 10.0);
        REQUIRE_FUEL = b.comment("Vessels without fuel cannot make way.").define("requireFuel", true);
        COLLISION_DAMAGE = b.comment("Scales hull damage from striking terrain or another vessel.").defineInRange("collisionDamage", 1.0, 0.0, 10.0);
        PROTECT_VESSELS = b.comment("Only owners, managers and named drivers may take the helm, open cargo or change fuel and anchor.",
                "Uses the HNA vehicle register; HNC decides towns, nations and wars.").define("protectVessels", true);
        MAX_VESSELS_PER_PLAYER = b.comment("Privately registered vessels one player may own (0 = unlimited).").defineInRange("maxVesselsPerPlayer", 0, 0, 1000);
        CREATIVE_DEPLOY_ANYWHERE = b.comment("Creative-mode players may deploy a vessel kit on any water without a shipyard.").define("creativeDeployAnywhere", true);
        b.push("ice");
        ICE_BREAKING = b.comment("Icebreakers may open a channel through natural sea ice. Only ice, packed ice, frosted ice and the snow on it, at the water surface;",
                "never inside another town's territory, a claim, a parcel, a war-flag zone or spawn protection, and other protection mods can cancel each block.").define("iceBreaking", true);
        ICE_THICKNESS = b.comment("Thickest ice (blocks) the strongest icebreaker can open. Lighter icebreakers manage one block less.").defineInRange("maxThickness", 3, 1, 8);
        ICE_STOPS_SHIPS = b.comment("Surface ice stops vessels that are not icebreakers (without hull damage). Off = ordinary ships pass through thin ice as before 0.12.0.").define("iceStopsShips", true);
        b.pop();
        b.push("gunnery");
        GUN_HULL_DAMAGE = b.comment("Scales hull damage naval shells deal to vessels.").defineInRange("hullDamage", 1.0, 0.0, 10.0);
        GUN_BLAST = b.comment("Scales the (block-safe) blast of shell impacts that can hurt entities nearby.").defineInRange("blast", 1.0, 0.0, 4.0);
        GUN_RELOAD = b.comment("Scales reload times. Higher is slower.").defineInRange("reload", 1.0, 0.25, 10.0);
        GUN_EXPLOSIONS = b.comment("Shell impacts make entity-damaging blasts (never breaking blocks). Off = visual only plus hull damage.").define("explosions", true);
        VESSEL_COMBAT = b.comment("Who may damage a vessel with guns: 'hnc' (crew, or a nation at war with the owner's nation, or an HNC combat area),",
                "'always', or 'never'. HNC remains the only authority on war.").define("vesselCombat", "hnc", o -> o instanceof String s && (s.equals("hnc") || s.equals("always") || s.equals("never")));
        COMBAT_WITHOUT_HNC = b.comment("With vesselCombat = hnc but Historical Nations Core not installed: may strangers damage vessels?").define("combatWithoutHnc", false);
        b.pop();
        b.pop();
        SERVER_SPEC = b.build();

        ForgeConfigSpec.Builder c = new ForgeConfigSpec.Builder();
        c.comment("Naval visuals and comfort (this computer only).").push("naval");
        EFFECTS_QUALITY = c.comment("Wakes, foam, spray and smoke detail: LOW, MEDIUM, HIGH or ULTRA.").defineEnum("effectsQuality", Quality.HIGH);
        EFFECT_DISTANCE = c.comment("Blocks beyond which wakes and spray are not drawn.").defineInRange("effectDistance", 192, 32, 512);
        SCREEN_SHAKE = c.comment("Camera shake from naval guns and impacts. Purely visual; turn off for comfort.").define("screenShake", true);
        SHAKE_INTENSITY = c.comment("Camera shake strength.").defineInRange("shakeIntensity", 1.0, 0.0, 2.0);
        NAVAL_VOLUME = c.comment("Volume of engines, water and horns.").defineInRange("navalVolume", 1.0, 0.0, 2.0);
        c.pop();
        CLIENT_SPEC = c.build();
    }

    public static Quality quality() {
        try { return EFFECTS_QUALITY.get(); } catch (IllegalStateException e) { return Quality.HIGH; }
    }
    static int iceThickness() {
        try { return ICE_THICKNESS.get(); } catch (IllegalStateException e) { return 3; }
    }
    static double server(ForgeConfigSpec.DoubleValue v, double def) {
        try { return v.get(); } catch (IllegalStateException e) { return def; }
    }
    static String server(ForgeConfigSpec.ConfigValue<String> v, String def) {
        try { return v.get(); } catch (IllegalStateException e) { return def; }
    }
    static boolean server(ForgeConfigSpec.BooleanValue v, boolean def) {
        try { return v.get(); } catch (IllegalStateException e) { return def; }
    }
}
