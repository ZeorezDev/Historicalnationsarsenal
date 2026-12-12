package dev.zeorez.historicalnationsarsenal.config;

import net.minecraftforge.common.ForgeConfigSpec;

/** Per-world server configuration (serverconfig/historical_nations_arsenal-server.toml). */
public final class HnaConfig {
    private HnaConfig() {}

    public static final ForgeConfigSpec SERVER_SPEC;
    public static final ForgeConfigSpec.BooleanValue ALLOW_HIGH_COMMAND;
    public static final ForgeConfigSpec.BooleanValue ALLOW_OPERATOR_OVERRIDE;
    public static final ForgeConfigSpec.IntValue PROFILE_CHANGE_COOLDOWN_MINUTES;
    public static final ForgeConfigSpec.BooleanValue ENFORCE_AVAILABILITY;
    public static final ForgeConfigSpec.ConfigValue<String> FALLBACK_DATE;
    public static final ForgeConfigSpec.BooleanValue LOAD_OVERRIDES;
    public static final ForgeConfigSpec.BooleanValue FIREARMS_ENABLED;
    public static final ForgeConfigSpec.DoubleValue FIREARM_DAMAGE_MULTIPLIER;
    public static final ForgeConfigSpec.DoubleValue FIREARM_RANGE_MULTIPLIER;
    public static final ForgeConfigSpec.BooleanValue EXPLOSIVES_ENABLED;
    public static final ForgeConfigSpec.DoubleValue EXPLOSIVE_POWER_MULTIPLIER;
    public static final ForgeConfigSpec.BooleanValue CREATIVE_INFINITE_AMMO;
    public static final ForgeConfigSpec.IntValue TELEPHONE_RANGE;
    public static final ForgeConfigSpec.BooleanValue RECRUIT_FIREARMS;
    public static final ForgeConfigSpec.DoubleValue RECRUIT_SPREAD_MULTIPLIER;
    public static final ForgeConfigSpec.DoubleValue RECRUIT_RELOAD_MULTIPLIER;
    public static final ForgeConfigSpec.BooleanValue RECRUIT_FIELD_CARE;
    public static final ForgeConfigSpec.BooleanValue LOADOUT_CREATIVE_FREE;
    public static final ForgeConfigSpec.BooleanValue LOADOUT_ENFORCE_DATES;
    public static final ForgeConfigSpec.IntValue LOADOUT_GROUP_RADIUS;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("Historical equipment profiles. A profile only selects which country's historical equipment a",
                "nation fields; it never changes government, ideology, borders or flag and never grants items.").push("profiles");
        ALLOW_HIGH_COMMAND = b.comment("Besides the HNC nation leader, allow HNC high command (Prime Minister, Minister of Defence)",
                "to select the nation's equipment profile.").define("allowHighCommand", true);
        ALLOW_OPERATOR_OVERRIDE = b.comment("Allow server operators (permission level 3) to set any nation's profile with",
                "/hna profile admin_set.").define("allowOperatorOverride", true);
        PROFILE_CHANGE_COOLDOWN_MINUTES = b.comment("Real-time minutes a nation must wait between profile changes (0 = none).")
                .defineInRange("changeCooldownMinutes", 0, 0, 525600);
        b.pop();

        b.comment("Historical availability. In 0.1–0.4 availability is metadata with validation and an extension",
                "point; technology unlocking and production belong to later versions.").push("availability");
        ENFORCE_AVAILABILITY = b.comment("Reserved for the later technology version. Has no gameplay effect yet.")
                .define("enforce", false);
        FALLBACK_DATE = b.comment("Historical date used for availability queries when Historical Nations Core is absent.")
                .define("fallbackDate", "1936-01-01");
        b.pop();

        b.comment("Fictional weapon gameplay. Damage is always attributed to the shooter, so Historical Nations Core,",
                "Open Parties and Claims and the server's PvP setting decide whether a target may be hurt.",
                "Weapons never damage blocks.").push("weapons");
        FIREARMS_ENABLED = b.comment("Allow firearms to be fired at all.").define("firearmsEnabled", true);
        FIREARM_DAMAGE_MULTIPLIER = b.comment("Multiplier on every firearm's damage value.").defineInRange("damageMultiplier", 1.0, 0.0, 10.0);
        FIREARM_RANGE_MULTIPLIER = b.comment("Multiplier on every firearm's range value.").defineInRange("rangeMultiplier", 1.0, 0.1, 4.0);
        EXPLOSIVES_ENABLED = b.comment("Allow grenades and launcher warheads to explode (they never break blocks).").define("explosivesEnabled", true);
        EXPLOSIVE_POWER_MULTIPLIER = b.comment("Multiplier on explosive power (capped at 4).").defineInRange("explosivePowerMultiplier", 1.0, 0.0, 4.0);
        CREATIVE_INFINITE_AMMO = b.comment("Players in creative mode reload without ammunition.").define("creativeInfiniteAmmo", true);
        TELEPHONE_RANGE = b.comment("Blocks a field telephone call reaches (same HNC nation only).").defineInRange("telephoneRange", 512, 16, 30000);
        b.pop();

        b.comment("Villager Recruits integration. Soldiers are always Recruits' own entities; nothing here creates soldiers.").push("recruits");
        RECRUIT_FIREARMS = b.comment("Recruits soldiers holding an HNA firearm aim, fire and reload it (ammunition from their own inventory).").define("recruitFirearms", true);
        RECRUIT_SPREAD_MULTIPLIER = b.comment("Multiplier on weapon spread for soldiers.").defineInRange("recruitSpreadMultiplier", 1.5, 0.1, 10.0);
        RECRUIT_RELOAD_MULTIPLIER = b.comment("Multiplier on reload time for soldiers.").defineInRange("recruitReloadMultiplier", 1.25, 0.1, 10.0);
        RECRUIT_FIELD_CARE = b.comment("Soldiers use medical pouches, canteens and weapon cleaning kits from their own inventory.").define("recruitFieldCare", true);
        LOADOUT_CREATIVE_FREE = b.comment("Players in creative mode apply loadouts without supplying the items. Survival players always pay with their own items.").define("loadoutCreativeFree", true);
        LOADOUT_ENFORCE_DATES = b.comment("Refuse loadouts and items whose documented introduction is after HNC's current historical date.").define("loadoutEnforceDates", false);
        LOADOUT_GROUP_RADIUS = b.comment("Radius for applying a loadout to a whole Recruits group.").defineInRange("loadoutGroupRadius", 32, 4, 128);
        b.pop();

        b.push("content");
        LOAD_OVERRIDES = b.comment("Load gameplay-value overrides from config/historical_nations_arsenal/overrides/*.json.",
                "Overrides can only rebalance existing content IDs; they can never add new items.").define("loadOverrides", true);
        b.pop();
        SERVER_SPEC = b.build();
    }
}
