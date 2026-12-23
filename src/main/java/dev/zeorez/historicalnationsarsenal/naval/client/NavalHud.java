package dev.zeorez.historicalnationsarsenal.naval.client;

import dev.zeorez.historicalnationsarsenal.naval.HullSpec;
import dev.zeorez.historicalnationsarsenal.naval.NavalGunnery;
import dev.zeorez.historicalnationsarsenal.naval.NavalRegistry;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraftforge.client.gui.overlay.ForgeGui;

import java.util.Locale;

/** Bridge panel for the helmsman and a hint for the station under the crosshair. Text is localised. */
final class NavalHud {
    private NavalHud() {}
    private static final int BG = 0xB0101820, LINE = 0xFF3A5A6A, TEXT = 0xFFE8E2D0, DIM = 0xFF9AA8A8, GOOD = 0xFF8FD18B, WARN = 0xFFE0B050, BAD = 0xFFE06050;

    static void render(ForgeGui gui, GuiGraphics g, float partial, int width, int height) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.options.hideGui) return;
        Font font = mc.font;
        if (mc.player.getVehicle() instanceof NavalVessel v && v.spec() != null) {
            int gun = v.gunOf(mc.player);
            if (gun >= 0) gunnery(g, font, v, gun, partial, width, height);
            else bridge(g, font, v, width, height);
        } else if (mc.screen == null) {
            NavalVessel[] hit = new NavalVessel[1];
            int i = NavalClient.pick(hit);
            if (i >= 0) {
                HullSpec.Station s = hit[0].spec().stations().get(i);
                Component c = Component.translatable("naval.historical_nations_arsenal.station." + (s.kind().startsWith("seat") ? "seat" : s.kind()),
                        mc.options.keyUse.getTranslatedKeyMessage());
                g.drawCenteredString(font, c, width / 2, height / 2 + 12, TEXT);
            }
        }
    }

    private static void bridge(GuiGraphics g, Font font, NavalVessel v, int width, int height) {
        HullSpec s = v.spec();
        int w = 196, h = s.submarine() ? 120 : 98, x = 8, y = 8;
        g.fill(x, y, x + w, y + h, BG);
        g.fill(x, y, x + w, y + 1, LINE);
        g.drawString(font, font.plainSubstrByWidth(Component.translatable(NavalRegistry.nameKey(s.id())).getString(),w-36), x + 6, y + 5, TEXT, false);
        double knots = Math.abs(v.speed()) * 20 * NavalVessel.KNOTS_PER_BPS;
        String spd = String.format(Locale.ROOT, "%.1f", knots);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.speed", spd + (v.speed() < -0.001 ? " ◄" : "")), x + 6, y + 18, TEXT, false);
        // engine telegraph ladder
        int tx = x + w - 26, ty = y + 5;
        for (int o = NavalVessel.MAX_TELEGRAPH; o >= NavalVessel.MIN_TELEGRAPH; o--) {
            int row = ty + (NavalVessel.MAX_TELEGRAPH - o) * 9;
            boolean on = v.order() == o;
            g.fill(tx, row, tx + 20, row + 7, on ? (o > 0 ? GOOD : o < 0 ? WARN : TEXT) : 0x50FFFFFF);
        }
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.telegraph." + NavalVessel.TELEGRAPH[v.order() - NavalVessel.MIN_TELEGRAPH]),
                x + 6, y + 30, v.order() == 0 ? DIM : TEXT, false);
        // rudder indicator: port is left on screen
        int rx = x + 6, ry = y + 44, rw = 100;
        g.fill(rx, ry, rx + rw, ry + 5, 0x60FFFFFF);
        g.fill(rx + rw / 2, ry - 2, rx + rw / 2 + 1, ry + 7, DIM);
        int knob = rx + rw / 2 - (int) (v.rudder() * rw / 2);
        g.fill(knob - 2, ry - 2, knob + 2, ry + 7, TEXT);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.rudder"), rx + rw + 4, ry - 1, DIM, false);
        int fuel = (int) Math.round(v.fuel() / s.fuelCapacity() * 100), hull = (int) Math.round(v.health() / s.health() * 100);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.fuel", fuel), x + 6, y + 56, fuel < 15 ? BAD : fuel < 35 ? WARN : TEXT, false);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.hull", hull), x + 84, y + 56, hull < 30 ? BAD : hull < 60 ? WARN : TEXT, false);
        Component state = v.flag(NavalVessel.SINKING) ? Component.translatable("naval.historical_nations_arsenal.hud.sinking")
                : v.flag(NavalVessel.AGROUND) ? Component.translatable("naval.historical_nations_arsenal.hud.aground")
                : v.flag(NavalVessel.ANCHORED) ? Component.translatable("naval.historical_nations_arsenal.hud.anchored")
                : v.flag(NavalVessel.DOCKED) ? Component.translatable("naval.historical_nations_arsenal.hud.docked")
                : Component.translatable("naval.historical_nations_arsenal.hud.underway");
        g.drawString(font, state, x + 6, y + 70, v.flag(NavalVessel.SINKING) || v.flag(NavalVessel.AGROUND) ? BAD : DIM, false);
        if (s.submarine()) {
            boolean crush = v.depth() > s.maxDepth();
            String curD = String.format(Locale.ROOT, "%.1f", v.depth());
            String ordD = String.format(Locale.ROOT, "%.0f", v.depthOrder());
            String maxD = String.format(Locale.ROOT, "%.0f", s.maxDepth());
            g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.depth", curD + "→" + ordD, maxD),
                    x + 6, y + 82, crush ? BAD : v.depth() > 1.2f ? GOOD : TEXT, false);
            int ox = (int) Math.round(v.oxygen() * 100);
            g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.oxygen", ox), x + 6, y + 93, ox < 25 ? BAD : TEXT, false);
        }
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.crew", v.getPassengers().size()),
                x + 84, y + 70, DIM, false);
        int capacity=0, occupied=0;
        for(var station:s.stations()) if(station.kind().startsWith("seat")) capacity++;
        for(var passenger:v.getPassengers()) if(v.seatKind(passenger).startsWith("seat")) occupied++;
        g.drawString(font,Component.translatable("naval.historical_nations_arsenal.hud.manifest",
                v.usedSlots(),s.cargoRows()*9,occupied,capacity),x+6,y+h-13,TEXT,false);
        String hint=v.seatKind(Minecraft.getInstance().player).equals("helm") ? "keys" : "passenger";
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud."+hint), x, y + h + 3, DIM, true);
    }

    private static void gunnery(GuiGraphics g, Font font, NavalVessel v, int gunIdx, float partial, int width, int height) {
        HullSpec s = v.spec();
        HullSpec.Gun gun = s.guns().get(gunIdx);
        NavalGunnery.Kind kind = NavalGunnery.Kind.of(gun.kind());
        int w = 178, h = 80, x = 8, y = 8;
        g.fill(x, y, x + w, y + h, BG);
        g.fill(x, y, x + w, y + 1, LINE);
        g.drawString(font, font.plainSubstrByWidth(Component.translatable(NavalRegistry.nameKey(s.id())).getString(),w-36), x + 6, y + 5, TEXT, false);
        Component kindName = Component.translatable("naval.historical_nations_arsenal.gun." + kind.name().toLowerCase(Locale.ROOT));
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.gun_mount", gunIdx + 1, gun.barrels(), kindName),
                x + 6, y + 18, TEXT, false);

        float b = v.gunBearing(gunIdx, partial), el = v.gunElevation(gunIdx, partial);
        String bStr = String.format(Locale.ROOT, "%+.0f°", b);
        String eStr = String.format(Locale.ROOT, "%+.1f°", el);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.gun_bearing", bStr), x + 6, y + 31, TEXT, false);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.gun_elev", eStr), x + 94, y + 31, TEXT, false);

        // Traverse arc indicator bar
        int bx = x + 6, by = y + 44, bw = w - 12;
        g.fill(bx, by, bx + bw, by + 5, 0x50FFFFFF);
        g.fill(bx + bw / 2, by - 1, bx + bw / 2 + 1, by + 6, DIM);
        double half = Math.max(1.0, gun.arcHalf());
        double rel = Mth.clamp(Mth.wrapDegrees(b - gun.arcMid()) / half, -1.0, 1.0);
        int pip = bx + bw / 2 - (int) Math.round(rel * (bw / 2.0 - 2));
        g.fill(pip - 2, by - 2, pip + 2, by + 7, TEXT);

        if (gun.masked(b)) g.drawCenteredString(font, Component.translatable("naval.historical_nations_arsenal.gun_masked"), width / 2, height / 2 + 24, 0xFFE07050);

        // Reload bar & ready state
        int left = v.gunReloadLeft(gunIdx);
        int total = Math.max(1, kind.reload);
        int rx = x + 6, ry = y + 55, rw = w - 12;
        g.fill(rx, ry, rx + rw, ry + 6, 0x45FFFFFF);
        float readyFrac = left == 0 ? 1f : Mth.clamp(1f - left / (float) total, 0f, 1f);
        g.fill(rx, ry, rx + Math.round(rw * readyFrac), ry + 6, left == 0 ? GOOD : WARN);
        Component rText = left == 0
                ? Component.translatable("naval.historical_nations_arsenal.hud.gun_ready")
                : Component.translatable("naval.historical_nations_arsenal.hud.gun_reload", String.format(Locale.ROOT, "%.1f", left / 20.0));
        g.drawString(font, rText, x + 6, y + 65, left == 0 ? GOOD : WARN, false);

        int hull = (int) Math.round(v.health() / s.health() * 100);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.hull", hull), x + 106, y + 65, hull < 30 ? BAD : DIM, false);
        g.drawString(font, Component.translatable("naval.historical_nations_arsenal.hud.gun_keys"), x, y + h + 3, DIM, false);

        // Central gunnery sight bracket around crosshair
        int cx = width / 2, cy = height / 2, col = left == 0 ? GOOD : WARN;
        g.fill(cx - 10, cy, cx - 5, cy + 1, col);
        g.fill(cx + 6, cy, cx + 11, cy + 1, col);
        g.fill(cx, cy + 5, cx + 1, cy + 10, col);
    }
}
