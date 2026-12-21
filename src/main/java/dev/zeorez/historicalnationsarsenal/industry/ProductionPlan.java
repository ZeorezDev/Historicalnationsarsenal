package dev.zeorez.historicalnationsarsenal.industry;

import dev.zeorez.historicalnationsarsenal.content.ContentCatalog;
import java.util.*;

/** One substrate and one consumed fitting per Create deployer cycle. No global crafting recipes. */
public record ProductionPlan(String base, String fitting, String product, String sector) {
    private static final Map<String, ProductionPlan> BY_PAIR = new LinkedHashMap<>();
    public static final List<ProductionPlan> ALL;
    static {
        // Explicit names keep every input pair stable when the registry grows.
        line("blue", "work_jacket work_trousers bib_overalls workshop_coat track_worker_cap");
        line("brown", "farm_smock carpenter_trousers carpenter_hat work_shoes miner_leather_helmet");
        line("black", "miner_jacket miner_trousers rubber_boots panzer_wrap_jacket panzer_trousers");
        line("yellow", "straw_hat protective_helmet dak_field_cap dak_trousers dak_tropical_tunic");
        line("gray", "civ_suit_jacket civ_suit_trousers flat_cap civ_overcoat civ_felt_hat");
        line("light_gray", "railway_tunic railway_cap gov_frock_coat civ_shoes police_shako");
        line("white", "nurse_dress nurse_cap medic_tunic winter_parka winter_trousers");
        line("cyan", "post_tunic post_cap police_tunic lw_service_tunic lw_trousers");
        line("green", "m36_field_tunic m36_field_trousers m34_side_cap m43_field_tunic m43_field_cap");
        line("lime", "mountain_cap mountain_boots m44_field_tunic ankle_boots_gaiters winter_hood");
        line("purple", "officer_field_tunic officer_breeches officer_visor_cap riding_boots general_greatcoat");
        line("light_blue", "km_sailor_jumper km_sailor_trousers km_sailor_cap km_officer_cap km_officer_jacket");
        line("orange", "lw_flight_jacket lw_flying_boots lw_flight_helmet marching_boots");
        line("red", "m35_steel_helmet m40_steel_helmet m42_steel_helmet");
        register("minecraft:leather", "create:brass_sheet", "de_tornister", "TEXTILE");
        register("minecraft:leather", "create:copper_sheet", "de_bread_bag", "TEXTILE");
        register("minecraft:leather", "create:iron_sheet", "de_medical_bag", "TEXTILE");
        register("minecraft:glass", "create:precision_mechanism", "de_binoculars", "MACHINERY");
        register("minecraft:redstone_block", "create:precision_mechanism", "de_field_telephone", "MACHINERY");
        register("minecraft:glass_bottle", "create:copper_sheet", "de_canteen", "MACHINERY");
        register("minecraft:iron_block", "create:shaft", "de_mining_pick", "MACHINERY");
        register("minecraft:stick", "create:iron_sheet", "de_field_spade", "MACHINERY");
        // Vehicle assembly kits (0.7.0): a Create casing as the chassis and one distinct component per vehicle.
        // The Immersive Vehicles bench consumes the kit, so a vehicle exists only after this licensed step.
        register("create:railway_casing", "create:precision_mechanism", "de_vw_type82", "MILITARY");
        register("create:railway_casing", "create:electron_tube", "de_horch_901", "MILITARY");
        register("create:railway_casing", "create:cogwheel", "de_bmw_r75", "MILITARY");
        register("create:andesite_casing", "create:electron_tube", "de_vw_type11", "TRANSPORT");
        register("create:andesite_casing", "create:cogwheel", "de_mb_170v", "TRANSPORT");
        register("create:andesite_casing", "create:large_cogwheel", "de_opel_olympia", "TRANSPORT");
        register("create:andesite_casing", "create:brass_sheet", "de_mb_770", "TRANSPORT");
        register("create:brass_casing", "create:precision_mechanism", "de_opel_blitz", "TRANSPORT");
        register("create:brass_casing", "create:fluid_tank", "de_opel_blitz_ambulance", "TRANSPORT");
        register("create:brass_casing", "create:large_cogwheel", "de_opel_blitz_bus", "TRANSPORT");
        register("create:copper_casing", "create:fluid_pipe", "de_lanz_bulldog", "TRANSPORT");
        register("create:copper_casing", "create:shaft", "de_cargo_trailer", "TRANSPORT");
        register("create:railway_casing", "create:sturdy_sheet", "de_tiger_i", "MILITARY");
        register("minecraft:iron_ingot", "create:brass_sheet", "de_tank_shell", "MILITARY");
        register("minecraft:copper_ingot", "create:brass_sheet", "de_rifle_ammo", "MILITARY");
        register("create:railway_casing", "create:fluid_tank", "de_251_8", "MILITARY");
        register("create:brass_casing", "create:propeller", "de_fi156", "TRANSPORT");
        // German tanks 1939-1945 (0.8.x): railway casing chassis, one distinct Create component each.
        register("create:railway_casing", "create:large_cogwheel", "de_pz_iv_h", "MILITARY");
        register("create:railway_casing", "create:mechanical_arm", "de_panther_g", "MILITARY");
        register("create:railway_casing", "create:steam_engine", "de_tiger_ii", "MILITARY");
        register("create:railway_casing", "create:gearbox", "de_pz_iii_m", "MILITARY");
        register("create:railway_casing", "create:mechanical_press", "de_stug_iii_g", "MILITARY");
        register("create:andesite_casing", "create:gearbox", "de_pz_38t", "MILITARY");
        register("create:andesite_casing", "create:shaft", "de_pz_ii_f", "MILITARY");
        register("create:andesite_casing", "create:andesite_alloy", "de_pz_i_b", "MILITARY");
        // Fleet recipes
        register("create:industrial_iron_block", "create:propeller", "de_bf109_e", "MILITARY");
        register("create:industrial_iron_block", "create:precision_mechanism", "de_bf109_f", "MILITARY");
        register("create:industrial_iron_block", "create:mechanical_arm", "de_bf109_g", "MILITARY");
        register("create:industrial_iron_block", "create:steam_engine", "de_bf109_k", "MILITARY");
        register("create:industrial_iron_block", "create:mechanical_press", "de_fw190_a", "MILITARY");
        register("create:industrial_iron_block", "create:fluid_tank", "de_fw190_d", "MILITARY");
        register("create:industrial_iron_block", "create:electron_tube", "de_ta152", "MILITARY");
        register("create:industrial_iron_block", "create:gearbox", "de_bf110", "MILITARY");
        register("create:industrial_iron_block", "create:sturdy_sheet", "de_me262", "MILITARY");
        register("create:brass_block", "create:propeller", "de_he162", "MILITARY");
        register("create:brass_block", "create:precision_mechanism", "de_ju87", "MILITARY");
        register("create:brass_block", "create:mechanical_arm", "de_ju88", "MILITARY");
        register("create:brass_block", "create:steam_engine", "de_he111", "MILITARY");
        register("create:brass_block", "create:mechanical_press", "de_do17", "MILITARY");
        register("create:brass_block", "create:fluid_tank", "de_do217", "MILITARY");
        register("create:brass_block", "create:electron_tube", "de_hs129", "MILITARY");
        register("create:brass_block", "create:gearbox", "de_he177", "MILITARY");
        register("create:brass_block", "create:sturdy_sheet", "de_ar234", "MILITARY");
        register("create:zinc_block", "create:propeller", "de_ju52", "TRANSPORT");
        register("create:zinc_block", "create:precision_mechanism", "de_ju90", "TRANSPORT");
        register("create:zinc_block", "create:mechanical_arm", "de_fw200", "TRANSPORT");
        register("create:zinc_block", "create:steam_engine", "de_me323", "TRANSPORT");
        register("create:zinc_block", "create:mechanical_press", "de_si204", "TRANSPORT");
        register("create:zinc_block", "create:fluid_tank", "de_fw189", "MILITARY");
        register("create:zinc_block", "create:electron_tube", "de_hs126", "MILITARY");
        register("create:zinc_block", "create:gearbox", "de_ar96", "TRANSPORT");
        register("create:zinc_block", "create:sturdy_sheet", "de_bu131", "TRANSPORT");
        // Hull kits are finished at a surveyed shipyard.
        register("minecraft:iron_block", "create:propeller", "de_admiral_graf_spee_kit", "MILITARY");
        register("minecraft:iron_block", "create:steam_engine", "de_admiral_hipper_kit", "MILITARY");
        register("minecraft:iron_block", "create:fluid_tank", "de_bismarck_kit", "MILITARY");
        register("minecraft:iron_block", "create:precision_mechanism", "de_bremen_kit", "TRANSPORT");
        register("minecraft:iron_block", "create:mechanical_arm", "de_cargo_steamer_kit", "TRANSPORT");
        register("minecraft:iron_block", "create:gearbox", "de_coaster_kit", "TRANSPORT");
        register("minecraft:iron_block", "create:brass_sheet", "de_deutschland_kit", "MILITARY");
        register("minecraft:iron_block", "create:sturdy_sheet", "de_europa_kit", "TRANSPORT");
        register("minecraft:copper_block", "create:propeller", "de_ferry_kit", "TRANSPORT");
        register("minecraft:copper_block", "create:steam_engine", "de_gneisenau_kit", "MILITARY");
        register("minecraft:copper_block", "create:fluid_tank", "de_hansa_a_kit", "TRANSPORT");
        register("minecraft:copper_block", "create:precision_mechanism", "de_harbour_tug_kit", "TRANSPORT");
        register("minecraft:copper_block", "create:mechanical_arm", "de_leipzig_kit", "MILITARY");
        register("minecraft:copper_block", "create:gearbox", "de_m1935_kit", "MILITARY");
        register("minecraft:copper_block", "create:brass_sheet", "de_nuernberg_kit", "MILITARY");
        register("minecraft:copper_block", "create:sturdy_sheet", "de_prinz_eugen_kit", "MILITARY");
        register("minecraft:gold_block", "create:propeller", "de_s100_kit", "MILITARY");
        register("minecraft:gold_block", "create:steam_engine", "de_scharnhorst_kit", "MILITARY");
        register("minecraft:gold_block", "create:fluid_tank", "de_t22_1939_kit", "MILITARY");
        register("minecraft:gold_block", "create:precision_mechanism", "de_tanker_kit", "TRANSPORT");
        register("minecraft:gold_block", "create:mechanical_arm", "de_tirpitz_kit", "MILITARY");
        register("minecraft:gold_block", "create:gearbox", "de_transport_kit", "TRANSPORT");
        register("minecraft:gold_block", "create:brass_sheet", "de_trawler_kit", "TRANSPORT");
        register("minecraft:gold_block", "create:sturdy_sheet", "de_uboot_iib_kit", "MILITARY");
        register("minecraft:lapis_block", "create:propeller", "de_uboot_ixc_kit", "MILITARY");
        register("minecraft:lapis_block", "create:steam_engine", "de_uboot_viic_kit", "MILITARY");
        register("minecraft:lapis_block", "create:fluid_tank", "de_uboot_xxi_kit", "MILITARY");
        register("minecraft:lapis_block", "create:precision_mechanism", "de_uboot_xxiii_kit", "MILITARY");
        register("minecraft:lapis_block", "create:mechanical_arm", "de_vorpostenboot_kit", "MILITARY");
        register("minecraft:lapis_block", "create:gearbox", "de_z17_1936_kit", "MILITARY");
        register("minecraft:lapis_block", "create:brass_sheet", "de_z1_1934_kit", "MILITARY");
        register("minecraft:lapis_block", "create:sturdy_sheet", "de_z23_1936a_kit", "MILITARY");
        // Soviet issue
        register("minecraft:iron_ingot", "create:iron_sheet", "su_nagant", "MILITARY");
        register("minecraft:iron_ingot", "create:copper_sheet", "su_tt33", "MILITARY");
        register("minecraft:iron_ingot", "create:precision_mechanism", "su_mosin30", "MILITARY");
        register("minecraft:iron_ingot", "create:sturdy_sheet", "su_mosin38", "MILITARY");
        register("minecraft:iron_ingot", "create:electron_tube", "su_mosin44", "MILITARY");
        register("minecraft:iron_ingot", "create:shaft", "su_avs36", "MILITARY");
        register("minecraft:copper_ingot", "create:iron_sheet", "su_svt38", "MILITARY");
        register("minecraft:copper_ingot", "create:copper_sheet", "su_svt40", "MILITARY");
        register("minecraft:copper_ingot", "create:precision_mechanism", "su_sks", "MILITARY");
        register("minecraft:copper_ingot", "create:sturdy_sheet", "su_ppd34", "MILITARY");
        register("minecraft:copper_ingot", "create:electron_tube", "su_ppd40", "MILITARY");
        register("minecraft:copper_ingot", "create:shaft", "su_ppsh41", "MILITARY");
        register("minecraft:gold_ingot", "create:iron_sheet", "su_pps42", "MILITARY");
        register("minecraft:gold_ingot", "create:copper_sheet", "su_pps43", "MILITARY");
        register("minecraft:gold_ingot", "create:precision_mechanism", "su_dp27", "MILITARY");
        register("minecraft:gold_ingot", "create:sturdy_sheet", "su_dpm", "MILITARY");
        register("minecraft:gold_ingot", "create:electron_tube", "su_dt29", "MILITARY");
        register("minecraft:gold_ingot", "create:shaft", "su_maxim", "MILITARY");
        register("minecraft:iron_nugget", "create:iron_sheet", "su_ds39", "MILITARY");
        register("minecraft:iron_nugget", "create:copper_sheet", "su_sg43", "MILITARY");
        register("minecraft:iron_nugget", "create:precision_mechanism", "su_dshk", "MILITARY");
        register("minecraft:iron_nugget", "create:sturdy_sheet", "su_rp46", "MILITARY");
        register("minecraft:iron_nugget", "create:electron_tube", "su_rpd", "MILITARY");
        register("minecraft:iron_nugget", "create:shaft", "su_ak47", "MILITARY");
        register("minecraft:gold_nugget", "create:iron_sheet", "su_meshok", "MILITARY");
        register("minecraft:gold_nugget", "create:copper_sheet", "su_pouches", "MILITARY");
        register("minecraft:gold_nugget", "create:precision_mechanism", "su_flask", "MILITARY");
        register("minecraft:gold_nugget", "create:sturdy_sheet", "su_field_bag", "MILITARY");
        register("minecraft:gold_nugget", "create:electron_tube", "su_binoculars", "MILITARY");
        register("minecraft:gold_nugget", "create:shaft", "su_spade", "MILITARY");
        register("minecraft:chain", "create:iron_sheet", "su_medical", "MILITARY");
        register("minecraft:chain", "create:copper_sheet", "su_radio", "MILITARY");
        register("minecraft:chain", "create:precision_mechanism", "su_tools", "MILITARY");
        register("minecraft:chain", "create:sturdy_sheet", "su_rifle_ammo", "MILITARY");
        register("minecraft:chain", "create:electron_tube", "su_pistol_ammo", "MILITARY");
        register("minecraft:chain", "create:shaft", "su_service_ammo", "MILITARY");
        register("minecraft:green_carpet", "create:iron_sheet", "su_pilotka", "TEXTILE");
        register("minecraft:green_carpet", "create:copper_sheet", "su_budenovka", "TEXTILE");
        register("minecraft:green_carpet", "create:precision_mechanism", "su_border_hood", "TEXTILE");
        register("minecraft:green_carpet", "create:sturdy_sheet", "su_visor", "TEXTILE");
        register("minecraft:green_carpet", "create:electron_tube", "su_border_cap", "TEXTILE");
        register("minecraft:green_carpet", "create:shaft", "su_general_cap", "TEXTILE");
        register("minecraft:brown_carpet", "create:iron_sheet", "su_ushanka", "TEXTILE");
        register("minecraft:brown_carpet", "create:copper_sheet", "su_ssh36", "TEXTILE");
        register("minecraft:brown_carpet", "create:precision_mechanism", "su_ssh39", "TEXTILE");
        register("minecraft:brown_carpet", "create:sturdy_sheet", "su_ssh40", "TEXTILE");
        register("minecraft:brown_carpet", "create:electron_tube", "su_tank_helmet", "TEXTILE");
        register("minecraft:brown_carpet", "create:shaft", "su_flight_helmet", "TEXTILE");
        register("minecraft:lime_carpet", "create:iron_sheet", "su_navy_cap", "TEXTILE");
        register("minecraft:lime_carpet", "create:copper_sheet", "su_gas_mask", "TEXTILE");
        register("minecraft:lime_carpet", "create:precision_mechanism", "su_gym35", "TEXTILE");
        register("minecraft:lime_carpet", "create:sturdy_sheet", "su_summer35", "TEXTILE");
        register("minecraft:lime_carpet", "create:electron_tube", "su_officer35", "TEXTILE");
        register("minecraft:lime_carpet", "create:shaft", "su_general40", "TEXTILE");
        register("minecraft:blue_carpet", "create:iron_sheet", "su_greatcoat", "TEXTILE");
        register("minecraft:blue_carpet", "create:copper_sheet", "su_tank_suit", "TEXTILE");
        register("minecraft:blue_carpet", "create:precision_mechanism", "su_flight", "TEXTILE");
        register("minecraft:blue_carpet", "create:sturdy_sheet", "su_sailor", "TEXTILE");
        register("minecraft:blue_carpet", "create:electron_tube", "su_marine", "TEXTILE");
        register("minecraft:blue_carpet", "create:shaft", "su_artillery", "TEXTILE");
        register("minecraft:cyan_carpet", "create:iron_sheet", "su_engineer", "TEXTILE");
        register("minecraft:cyan_carpet", "create:copper_sheet", "su_medic", "TEXTILE");
        register("minecraft:cyan_carpet", "create:precision_mechanism", "su_padded", "TEXTILE");
        register("minecraft:cyan_carpet", "create:sturdy_sheet", "su_scout", "TEXTILE");
        register("minecraft:cyan_carpet", "create:electron_tube", "su_border", "TEXTILE");
        register("minecraft:cyan_carpet", "create:shaft", "su_gym43", "TEXTILE");
        register("minecraft:red_carpet", "create:iron_sheet", "su_officer43", "TEXTILE");
        register("minecraft:red_carpet", "create:copper_sheet", "su_parade45", "TEXTILE");
        register("minecraft:red_carpet", "create:precision_mechanism", "su_army46", "TEXTILE");
        register("minecraft:red_carpet", "create:sturdy_sheet", "su_sn42", "TEXTILE");
        register("minecraft:red_carpet", "create:electron_tube", "su_breeches", "TEXTILE");
        register("minecraft:red_carpet", "create:shaft", "su_officer_legs", "TEXTILE");
        register("minecraft:gray_carpet", "create:iron_sheet", "su_crew_legs", "TEXTILE");
        register("minecraft:gray_carpet", "create:copper_sheet", "su_navy_legs", "TEXTILE");
        register("minecraft:gray_carpet", "create:precision_mechanism", "su_winter_legs", "TEXTILE");
        register("minecraft:gray_carpet", "create:sturdy_sheet", "su_boots", "TEXTILE");
        register("minecraft:gray_carpet", "create:electron_tube", "su_valenki", "TEXTILE");
        register("minecraft:gray_carpet", "create:shaft", "su_worker_cap", "TEXTILE");
        register("minecraft:black_carpet", "create:iron_sheet", "su_miner_cap", "TEXTILE");
        register("minecraft:black_carpet", "create:copper_sheet", "su_rail_cap", "TEXTILE");
        register("minecraft:black_carpet", "create:precision_mechanism", "su_nurse_cap", "TEXTILE");
        register("minecraft:black_carpet", "create:sturdy_sheet", "su_civil_hat", "TEXTILE");
        register("minecraft:black_carpet", "create:electron_tube", "su_factory", "TEXTILE");
        register("minecraft:black_carpet", "create:shaft", "su_miner", "TEXTILE");
        register("minecraft:white_carpet", "create:iron_sheet", "su_farmer", "TEXTILE");
        register("minecraft:white_carpet", "create:copper_sheet", "su_railway", "TEXTILE");
        register("minecraft:white_carpet", "create:precision_mechanism", "su_builder", "TEXTILE");
        register("minecraft:white_carpet", "create:sturdy_sheet", "su_fisher", "TEXTILE");
        register("minecraft:white_carpet", "create:electron_tube", "su_merchant", "TEXTILE");
        register("minecraft:white_carpet", "create:shaft", "su_official", "TEXTILE");
        register("minecraft:yellow_carpet", "create:iron_sheet", "su_doctor", "TEXTILE");
        register("minecraft:yellow_carpet", "create:copper_sheet", "su_nurse", "TEXTILE");
        register("minecraft:yellow_carpet", "create:precision_mechanism", "su_citizen", "TEXTILE");
        register("minecraft:yellow_carpet", "create:sturdy_sheet", "su_civil_winter", "TEXTILE");
        register("minecraft:yellow_carpet", "create:electron_tube", "su_work_legs", "TEXTILE");
        register("minecraft:yellow_carpet", "create:shaft", "su_civil_legs", "TEXTILE");
        register("minecraft:light_gray_carpet", "create:iron_sheet", "su_work_boots", "TEXTILE");
        register("minecraft:light_gray_carpet", "create:copper_sheet", "su_shoes", "TEXTILE");
        // Soviet ground vehicles (0.12.0): casing by tab, a fitting that names the vehicle's job. The Lend-Lease
        // Studebaker US6 has no recipe because no nation built it domestically.
        register("create:copper_casing", "create:mechanical_drill", "su_dt_54", "TRANSPORT");
        register("create:brass_casing", "create:white_seat", "su_gaz_03_30", "TRANSPORT");
        register("create:andesite_casing", "create:precision_mechanism", "su_gaz_11_73", "TRANSPORT");
        register("create:copper_casing", "create:precision_mechanism", "su_gaz_51", "TRANSPORT");
        register("create:railway_casing", "create:spout", "su_gaz_55", "MILITARY");
        register("create:railway_casing", "create:redstone_link", "su_gaz_61", "MILITARY");
        register("create:railway_casing", "create:brass_sheet", "su_gaz_63", "MILITARY");
        register("create:railway_casing", "create:speedometer", "su_gaz_64", "MILITARY");
        register("create:railway_casing", "create:encased_chain_drive", "su_gaz_67", "MILITARY");
        register("create:railway_casing", "create:clutch", "su_gaz_67b", "MILITARY");
        register("create:andesite_casing", "create:fluid_tank", "su_gaz_a", "TRANSPORT");
        register("create:railway_casing", "create:fluid_pipe", "su_gaz_aa", "MILITARY");
        register("create:railway_casing", "create:shaft", "su_gaz_aaa", "MILITARY");
        register("create:railway_casing", "create:wrench", "su_gaz_aaa_prm", "MILITARY");
        register("create:andesite_casing", "create:fluid_pipe", "su_gaz_m1", "TRANSPORT");
        register("create:railway_casing", "create:gearshift", "su_gaz_m1_nkvd", "MILITARY");
        register("create:andesite_casing", "create:nixie_tube", "su_gaz_m1_taxi", "TRANSPORT");
        register("create:andesite_casing", "create:sturdy_sheet", "su_gaz_m20", "TRANSPORT");
        register("create:andesite_casing", "create:analog_lever", "su_gaz_m20_taxi", "TRANSPORT");
        register("create:railway_casing", "create:andesite_alloy", "su_gaz_mm", "MILITARY");
        register("create:andesite_casing", "create:mechanical_arm", "su_kim_10", "TRANSPORT");
        register("create:copper_casing", "create:mechanical_saw", "su_kommunar", "MILITARY");
        register("create:railway_casing", "create:hand_crank", "su_m72", "MILITARY");
        register("create:railway_casing", "create:belt_connector", "su_m72_sidecar", "MILITARY");
        register("create:andesite_casing", "create:steam_engine", "su_moskvich_400", "TRANSPORT");
        register("create:andesite_casing", "create:hand_crank", "su_pmz_a750", "TRANSPORT");
        register("create:railway_casing", "create:chain_conveyor", "su_pmz_a750_sidecar", "MILITARY");
        register("create:copper_casing", "create:mechanical_piston", "su_s_60", "MILITARY");
        register("create:railway_casing", "create:mechanical_drill", "su_s_65", "MILITARY");
        register("create:copper_casing", "create:mechanical_plough", "su_stz_1", "TRANSPORT");
        register("create:copper_casing", "create:sticky_mechanical_piston", "su_stz_3", "TRANSPORT");
        register("create:andesite_casing", "create:belt_connector", "su_tiz_am600", "TRANSPORT");
        register("create:railway_casing", "create:mechanical_bearing", "su_tiz_am600_sidecar", "MILITARY");
        register("create:copper_casing", "create:mechanical_harvester", "su_universal", "TRANSPORT");
        register("create:railway_casing", "create:iron_sheet", "su_yag_10", "MILITARY");
        register("create:copper_casing", "create:electron_tube", "su_yag_6", "TRANSPORT");
        register("create:andesite_casing", "create:golden_sheet", "su_zis_101", "TRANSPORT");
        register("create:andesite_casing", "create:display_link", "su_zis_110", "TRANSPORT");
        register("create:copper_casing", "create:cogwheel", "su_zis_150", "TRANSPORT");
        register("create:railway_casing", "create:copper_sheet", "su_zis_151", "MILITARY");
        register("create:brass_casing", "create:gray_seat", "su_zis_154", "TRANSPORT");
        register("create:brass_casing", "create:black_seat", "su_zis_155", "TRANSPORT");
        register("create:brass_casing", "create:red_seat", "su_zis_16", "TRANSPORT");
        register("create:railway_casing", "create:depot", "su_zis_5", "MILITARY");
        register("create:copper_casing", "create:mechanical_pump", "su_zis_5_pmz2", "TRANSPORT");
        register("create:railway_casing", "create:encased_fan", "su_zis_6", "MILITARY");
        register("create:railway_casing", "create:fluid_valve", "su_zis_6_bz35", "MILITARY");
        register("create:brass_casing", "create:blue_seat", "su_zis_8", "TRANSPORT");
        ALL = List.copyOf(BY_PAIR.values());
    }

    /** 75 clothing and equipment goods (0.6.0) plus 12 ground kits, two armour kits, two ammunition recipes, one aircraft kit and the further tank kits. */
    public static final int EXPECTED = 305;

    private static void line(String color, String outputs) {
        String[] parts = {"iron_sheet", "copper_sheet", "brass_sheet", "golden_sheet", "sturdy_sheet"};
        int i = 0;
        for (String id : outputs.split(" "))
            register("minecraft:" + color + "_wool", "create:" + parts[i++], "de_" + id, "TEXTILE");
    }

    private static void register(String base, String fitting, String output, String sector) {
        var plan = new ProductionPlan(base,fitting,output,sector);
        if (BY_PAIR.putIfAbsent(base + "/" + fitting, plan) != null)
            throw new IllegalStateException("Duplicate deployer inputs");
    }

    public boolean supports(String factorySector) {
        return sector.equals(factorySector) || "GENERAL".equals(factorySector);
    }

    public static ProductionPlan find(String base, String fitting) {
        return BY_PAIR.get(base + "/" + fitting);
    }

    public static void validate(ContentCatalog catalog) {
        Set<String> seen = new HashSet<>();
        for (var plan : ALL) {
            var item = catalog.get(plan.product).orElseThrow();
            if (!seen.add(plan.product) || item.retired() || !item.category().itemBacked()
                    || !plan.supports(plan.sector) || !plan.supports("GENERAL") || plan.supports("FOOD")
                    || find(plan.base, plan.fitting) != plan) throw new IllegalStateException(plan.toString());
        }
        if (seen.size()!=EXPECTED) throw new IllegalStateException("Expected " + EXPECTED + " registered finished goods");
        System.out.println("Validated " + seen.size() + " unique industrial recipes");
    }
}
