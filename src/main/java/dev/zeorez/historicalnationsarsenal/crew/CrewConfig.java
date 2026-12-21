package dev.zeorez.historicalnationsarsenal.crew;

import net.minecraftforge.common.ForgeConfigSpec;

public final class CrewConfig {
    private static final ForgeConfigSpec.Builder B=new ForgeConfigSpec.Builder();
    static final ForgeConfigSpec.IntValue ROUTES=B.defineInRange("maxActiveRoutes",64,1,512);
    static final ForgeConfigSpec.IntValue FISHING=B.defineInRange("maxFishingTrips",16,1,128);
    static final ForgeConfigSpec.IntValue DEPTH=B.defineInRange("minimumDepth",5,2,24);
    static final ForgeConfigSpec.IntValue AREA=B.defineInRange("waterRadius",5,2,12);
    static final ForgeConfigSpec.IntValue PERIOD=B.defineInRange("netCycleTicks",200,80,2400);
    static final ForgeConfigSpec.IntValue DURATION=B.defineInRange("expeditionTicks",2400,100,48000);
    static final ForgeConfigSpec.IntValue RECOVERY=B.defineInRange("groundRecoveryTicks",24000,200,240000);
    static final ForgeConfigSpec.IntValue RATE=B.defineInRange("catchPercent",75,1,100);
    static final ForgeConfigSpec.IntValue CAP=B.defineInRange("fishLimit",384,1,1728);
    static final ForgeConfigSpec.IntValue ASSIST=B.comment("Seconds an NPC keeps trying to walk aboard before it may climb aboard directly. 0 disables this last resort.")
        .defineInRange("boardingAssistSeconds",45,0,600);
    static final ForgeConfigSpec.IntValue ASSIST_RANGE=B.comment("Largest distance in blocks from the vehicle at which that last resort is allowed.")
        .defineInRange("boardingAssistRange",32,2,128);
    public static final ForgeConfigSpec SPEC=B.build();
}
