package dev.zeorez.historicalnationsarsenal.technology;

import dev.zeorez.historicalnationsarsenal.content.ContentCatalog;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import static dev.zeorez.historicalnationsarsenal.technology.Technology.Access.*;
import static dev.zeorez.historicalnationsarsenal.technology.License.State.*;

public final class TechnologyChecks {
    private static void check(boolean ok) {
        if (!ok) throw new AssertionError("Unexpected production or contract state");
    }

    public static void run(ContentCatalog catalog) {
        int tested = 0;
        for (var d : catalog.sorted()) {
            if (!d.category().itemBacked() || d.retired()) continue;
            var date = d.availability().introduced();
            check(Technology.decide(d, date.minusDays(1), true, d.country(), true) == LOCKED);
            if ("prototype".equals(d.gameplay().getString("production_status", ""))) {
                check(Technology.decide(d, date, false, d.country(), true) == LOCKED);
                check(Technology.decide(d, date.plusYears(1), true, "", true) == LOCKED);
                check(dev.zeorez.historicalnationsarsenal.industry.ProductionPlan.ALL.stream().noneMatch(p -> p.product().equals(d.id())));
                tested++;
                continue;
            }
            // a Lend-Lease import is never domestic, not even in the country that received it
            var home = d.gameplay().getBoolean("imported", false) ? UNLICENSED : DOMESTIC;
            check(Technology.decide(d, date.minusDays(1), false, d.country(), false) == home);
            check(Technology.decide(d, date, true, d.country(), false) == home);
            if (home == UNLICENSED) check(Technology.decide(d, date, true, d.country(), true) == LICENSED);
            check(Technology.decide(d, date, true, "", false) == UNLICENSED);
            check(Technology.decide(d, date, true, "", true) == LICENSED);
            check(Technology.decide(d, null, false, "", true) == LOCKED);
            tested++;
        }
        check(tested > 0);
        var late = java.time.LocalDate.of(1945, 12, 31);
        var owen = catalog.get("gb_owen").orElseThrow();
        var inglis = catalog.get("gb_hp_uk").orElseThrow();
        var smle = catalog.get("gb_smle").orElseThrow();
        var carton = catalog.get("gb_rifle_ammo").orElseThrow();
        for (String profile : dev.zeorez.historicalnationsarsenal.country.Commonwealth.PROFILES) {
            check(Technology.decide(owen, late, true, profile, false) ==
                    (profile.equals("australia") ? DOMESTIC : UNLICENSED));
            check(Technology.decide(inglis, late, true, profile, false) ==
                    (profile.equals("canada") ? DOMESTIC : UNLICENSED));
            check(Technology.decide(smle, late, true, profile, false) ==
                    (profile.equals("united_kingdom") ? DOMESTIC : UNLICENSED));
            check(Technology.decide(carton, late, true, profile, false) == DOMESTIC);
        }
        check(Technology.decide(carton, late, true, "germany", false) == UNLICENSED);
        check(Technology.decide(owen, late, true, "canada", true) == LICENSED);
        var partition = java.time.LocalDate.of(1947, 8, 15);
        var jacket = catalog.get("gb_in_drill").orElseThrow();
        check(Technology.decide(jacket, partition.minusDays(1), true, "india", false) == DOMESTIC);
        check(Technology.decide(jacket, partition, true, "india", true) == LOCKED);
        System.out.println("Commonwealth origin, shared supplies and end-of-service checks passed");
        UUID seller = UUID.randomUUID(), buyer = UUID.randomUUID();
        var offer = new License(UUID.randomUUID(), seller, buyer, "sample", 100, "TRY", 30, true, OFFER, 0);
        var pending = offer.change(SETTLING, -100);
        var grant = pending.change(ACTIVE, -100);
        check(!pending.live(-100) && !grant.live(-101) && grant.live(-100) && grant.live(-71) && !grant.live(-70));
        check(grant.canClose(seller) && !grant.canClose(buyer) && !grant.change(CLOSED, -99).live(-98));
        var permanent = new License(UUID.randomUUID(), seller, buyer, "sample", 0, "TRY", 0, false, ACTIVE, -100);
        check(permanent.live(100000) && !permanent.canClose(seller));
        try {
            grant.change(SETTLING, -100);
            throw new AssertionError("Replay accepted");
        } catch (IllegalStateException expected) { }
        var rows = new net.minecraft.nbt.ListTag();
        rows.add(net.minecraft.nbt.StringTag.valueOf(new com.google.gson.Gson().toJson(grant)));
        var root = new CompoundTag();
        root.put("deals", rows);
        var book = LicenseBook.load(LicenseBook.load(root).save(new CompoundTag()));
        check(book.licensed(buyer, "sample", -99) && !book.licensed(seller, "sample", -99));
        check(!book.licensed(buyer, "other", -99) && !book.licensed(buyer, "sample", -70));
        System.out.println("Technology checks passed for " + tested + " definitions and license lifecycle");
    }
}
