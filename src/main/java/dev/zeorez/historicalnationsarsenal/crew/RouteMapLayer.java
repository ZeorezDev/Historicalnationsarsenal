package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraftforge.fml.ModList;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.UUID;

/**
 * Interactive logistics, public transport and commercial fishing route layer on HNC's Political World Map.
 * Direct HNC map references stay isolated inside {@link Bridge} so standalone launches remain unaffected.
 */
public final class RouteMapLayer {
    private static final Fleet.Policy[] CLICK_POLICIES = {Fleet.Policy.PASS, Fleet.Policy.AIRPORT, Fleet.Policy.GROUND};
    private static CompoundTag state = new CompoundTag();
    private static Component note = null;
    private static boolean noteOk;
    private static long noteUntil;
    private static int policyIdx = 0;
    private static int ticks = 0;

    private RouteMapLayer() {}

    public static void install() {
        if (!ModList.get().isLoaded(HncBridge.MODID)) return;
        try {
            Bridge.register();
        } catch (LinkageError | RuntimeException ignored) {}
    }

    public static boolean canOpen() {
        return ModList.get().isLoaded(HncBridge.MODID);
    }

    public static void openMap(net.minecraft.client.gui.screens.Screen parent) {
        if (!canOpen()) return;
        try {
            Bridge.open(parent);
        } catch (LinkageError | RuntimeException ignored) {}
    }

    public static void update(CompoundTag data) {
        String kind = state.getString("selectedKind");
        state = data == null ? new CompoundTag() : data;
        if (!kind.equals(state.getString("selectedKind"))) policyIdx = 0;
        if (state.contains("note")) {
            noteOk = state.getBoolean("noteOk");
            note = noteOk ? tr("map_added", tr(state.getString("notePolicy").toLowerCase(Locale.ROOT)))
                    : tr(state.getString("note"));
            noteUntil = System.currentTimeMillis() + 6000;
        }
    }

    public static CompoundTag currentState() {
        return state;
    }

    private static Component tr(String key, Object... args) {
        return Component.translatable("hna.crew." + key, args);
    }

    /** Stop types the selected vehicle can use from the map: trawlers get fishing grounds, aircraft get airports. */
    private static Fleet.Policy[] clickPolicies() {
        return switch (state.getString("selectedKind")) {
            case "trawler" -> new Fleet.Policy[]{Fleet.Policy.GROUND, Fleet.Policy.PASS};
            case "air" -> new Fleet.Policy[]{Fleet.Policy.AIRPORT, Fleet.Policy.PASS};
            case "sea", "road" -> new Fleet.Policy[]{Fleet.Policy.PASS};
            default -> CLICK_POLICIES;
        };
    }

    private static Fleet.Policy clickPolicy() {
        var options = clickPolicies();
        return options[Math.floorMod(policyIdx, options.length)];
    }

    private static final class Bridge {
        static void open(net.minecraft.client.gui.screens.Screen parent) {
            dev.zeorez.historicalnations.client.PoliticalMapScreen.openCustomLayer("hna_routes", parent);
        }

        static void register() {
            dev.zeorez.historicalnations.client.CustomMapLayerRegistry.register(
                    new dev.zeorez.historicalnations.client.CustomMapLayerRegistry.Layer() {
                        @Override public String id() { return "hna_routes"; }
                        @Override public Component buttonLabel() { return tr("map_layer"); }
                        @Override public void onActivated(dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp) {
                            ticks = 0;
                            HnaNetwork.sendToServer(new Console.Input("map", new UUID(0, 0), 0, ""));
                        }
                        @Override public void onViewportTick(dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp) {
                            if (++ticks % 40 == 0) HnaNetwork.sendToServer(new Console.Input("map", new UUID(0, 0), 0, ""));
                        }
                        @Override public void renderWorldOverlay(GuiGraphics g,
                                                                 dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                                                 int mx, int my) {
                            drawWorld(g, vp, mx, my);
                        }
                        @Override public void renderScreenChrome(GuiGraphics g,
                                                                 dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                                                 int mx, int my) {
                            drawChrome(g, vp, mx, my);
                        }
                        @Override public boolean mouseClicked(dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                                              double mx, double my, int button) {
                            return handleClick(vp, mx, my, button);
                        }
                    });
        }

        private static void drawWorld(GuiGraphics g,
                                      dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                      int mx, int my) {
            var font = Minecraft.getInstance().font;
            int top = vp.toolbarHeight(), bottom = vp.height() - vp.bottomBarHeight();
            UUID selected = state.hasUUID("selected") ? state.getUUID("selected") : null;
            List<Component> hover = null;
            double bestDist = 64;

            for (Tag row : state.getList("routes", 10)) {
                CompoundTag r = (CompoundTag) row;
                UUID vid = r.hasUUID("vehicle") ? r.getUUID("vehicle") : null;
                boolean isSel = vid != null && vid.equals(selected);
                boolean manage = r.getBoolean("manage");
                int lineCol = isSel ? 0xffffcb67 : (manage ? 0xff7db9ad : 0xff76a9e0);
                var stops = r.getList("stops", 10);
                int prevX = 0, prevY = 0;

                for (int i = 0; i < stops.size(); i++) {
                    CompoundTag s = stops.getCompound(i);
                    BlockPos pos = BlockPos.of(s.getLong("pos"));
                    String pol = s.getString("policy");
                    int sx = Math.round(vp.worldToScreenX(pos.getX() + 0.5));
                    int sy = Math.round(vp.worldToScreenY(pos.getZ() + 0.5));

                    if ("GROUND".equals(pol)) {
                        int cellX0 = (pos.getX() >> 6) << 6, cellZ0 = (pos.getZ() >> 6) << 6;
                        int cx0 = Math.max(0, Math.round(vp.worldToScreenX(cellX0)));
                        int cy0 = Math.max(top, Math.round(vp.worldToScreenY(cellZ0)));
                        int cx1 = Math.min(vp.width(), Math.round(vp.worldToScreenX(cellX0 + 64)));
                        int cy1 = Math.min(bottom, Math.round(vp.worldToScreenY(cellZ0 + 64)));
                        if (cx1 - cx0 >= 4 && cy1 - cy0 >= 4) {
                            g.fill(cx0, cy0, cx1, cy1, 0x2c4dcfff);
                            g.fill(cx0, cy0, cx1, cy0 + 1, 0xaa4dcfff);
                            g.fill(cx0, cy1 - 1, cx1, cy1, 0xaa4dcfff);
                            g.fill(cx0, cy0, cx0 + 1, cy1, 0xaa4dcfff);
                            g.fill(cx1 - 1, cy0, cx1, cy1, 0xaa4dcfff);
                        }
                    }

                    if (i > 0) drawLine(g, prevX, prevY, sx, sy, top, bottom, vp.width(), lineCol);
                    prevX = sx;
                    prevY = sy;

                    if (sy >= top && sy <= bottom && sx >= 0 && sx <= vp.width()) {
                        int dot = switch (pol) {
                            case "GROUND" -> 0xff4dcfff;
                            case "PORT" -> 0xff5ce0b8;
                            case "AIRPORT" -> 0xffe5b8ff;
                            case "LOAD", "DROP" -> 0xffffb36b;
                            default -> isSel ? 0xffffcb67 : 0xffeeeeee;
                        };
                        g.fill(sx - 3, sy - 3, sx + 4, sy + 4, 0xff0c1c24);
                        g.fill(sx - 2, sy - 2, sx + 3, sy + 3, dot);
                        if ("GROUND".equals(pol)) {
                            String tag = s.contains("yield") ? "≈ " + s.getInt("yield") + "%" : "≈";
                            g.drawString(font, tag, sx + 5, sy - 4, 0xff4dcfff, true);
                        }
                        double d2 = (mx - sx) * (mx - sx) + (my - sy) * (my - sy);
                        if (d2 < bestDist) {
                            bestDist = d2;
                            hover = tooltipFor(r, pol + " (" + pos.getX() + ", " + pos.getZ() + ")");
                        }
                    }
                }

                if (r.contains("location")) {
                    BlockPos vpos = BlockPos.of(r.getLong("location"));
                    int vx = Math.round(vp.worldToScreenX(vpos.getX() + 0.5));
                    int vy = Math.round(vp.worldToScreenY(vpos.getZ() + 0.5));
                    if (vy >= top && vy <= bottom && vx >= 0 && vx <= vp.width()) {
                        g.fill(vx - 4, vy - 4, vx + 5, vy + 5, 0xff0c1c24);
                        g.fill(vx - 3, vy - 3, vx + 4, vy + 4, isSel ? 0xffffdf7f : 0xff96d3c1);
                        double d2 = (mx - vx) * (mx - vx) + (my - vy) * (my - vy);
                        if (d2 < bestDist) {
                            bestDist = d2;
                            hover = tooltipFor(r, vpos.getX() + ", " + vpos.getZ());
                        }
                    }
                }
            }

            if (hover != null && my >= top && my <= bottom) {
                g.renderTooltip(font, hover, Optional.empty(), mx, my);
            }
        }

        private static List<Component> tooltipFor(CompoundTag r, String where) {
            List<Component> lines = new ArrayList<>();
            String title = r.getString("name");
            if (r.contains("model")) title += " · " + Component.translatable(r.getString("model")).getString();
            lines.add(Component.literal(title));
            lines.add(Component.literal(tr(r.getString("mode").toLowerCase(Locale.ROOT)).getString() + " · " + where));
            if (r.contains("operator") && !r.getString("operator").isBlank())
                lines.add(tr("operator", r.getString("operator")));
            if (r.contains("eta")) lines.add(tr("eta", r.getInt("eta")));
            lines.add(tr("yield", r.contains("yield") ? (int) Math.round(r.getDouble("yield") * 100) : 100,
                    r.getInt("runs") + r.getInt("deliveries")));
            if (r.getInt("fare") > 0)
                lines.add(tr("service", r.getInt("seats"), r.getInt("fare") + " " + r.getString("currency")));
            return lines;
        }

        private static void drawLine(GuiGraphics g, int x0, int y0, int x1, int y1, int top, int bottom, int width, int color) {
            int steps = Math.min(320, Math.max(12, Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)) / 2));
            for (int k = 0; k <= steps; k++) {
                int x = x0 + (x1 - x0) * k / steps;
                int y = y0 + (y1 - y0) * k / steps;
                if (x >= 0 && x < width - 1 && y >= top && y < bottom - 1) g.fill(x, y, x + 2, y + 2, color);
            }
        }

        private static void drawChrome(GuiGraphics g,
                                       dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                       int mx, int my) {
            var font = Minecraft.getInstance().font;
            int x = 96, y = vp.height() - vp.bottomBarHeight() - 34, w = 290, h = 30;
            g.fill(x, y, x + w, y + h, 0xd80c1c24);
            g.fill(x, y, x + w, y + 1, 0xffebc782);
            if (state.hasUUID("selected") && !state.getString("selectedName").isBlank()) {
                String pol = tr(clickPolicy().name().toLowerCase(Locale.ROOT)).getString();
                g.drawString(font, font.plainSubstrByWidth(state.getString("selectedName"), 215), x + 6, y + 5, 0xffebc782, false);
                g.fill(x + w - 66, y + 3, x + w - 4, y + 15, 0xff20363e);
                g.drawString(font, font.plainSubstrByWidth(pol + " ▸", 58), x + w - 62, y + 5, 0xff96d3c1, false);
                if (note != null && System.currentTimeMillis() < noteUntil)
                    g.drawString(font, font.plainSubstrByWidth(note.getString(), w - 12), x + 6, y + 18, noteOk ? 0xff7ee08f : 0xffff8a7a, false);
                else
                    g.drawString(font, font.plainSubstrByWidth(tr("map_hint", pol).getString(), w - 12), x + 6, y + 18, 0xffe6f1ed, false);
            } else {
                g.drawString(font, font.plainSubstrByWidth(tr("map_empty").getString(), w - 12), x + 6, y + 11, 0xff96d3c1, false);
            }
        }

        private static boolean handleClick(dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                           double mx, double my, int button) {
            int top = vp.toolbarHeight(), bottom = vp.height() - vp.bottomBarHeight();
            if (my < top || my > bottom) return false;
            int cardX = 96, cardY = bottom - 34;
            if (button == 0 && mx >= cardX + 224 && mx <= cardX + 286 && my >= cardY + 3 && my <= cardY + 15) {
                policyIdx = (policyIdx + 1) % clickPolicies().length;
                return true;
            }
            if (button == 0) {
                for (Tag row : state.getList("routes", 10)) {
                    CompoundTag r = (CompoundTag) row;
                    if (!r.getBoolean("manage") || !r.hasUUID("vehicle")) continue;
                    UUID vid = r.getUUID("vehicle");
                    if (r.contains("location")) {
                        BlockPos vpos = BlockPos.of(r.getLong("location"));
                        if (near(vp, vpos, mx, my)) {
                            HnaNetwork.sendToServer(new Console.Input("mapselect", vid, 0, ""));
                            return true;
                        }
                    }
                    for (Tag s : r.getList("stops", 10)) {
                        BlockPos pos = BlockPos.of(((CompoundTag) s).getLong("pos"));
                        if (near(vp, pos, mx, my)) {
                            HnaNetwork.sendToServer(new Console.Input("mapselect", vid, 0, ""));
                            return true;
                        }
                    }
                }
                return false;
            }
            if (button == 1 && state.hasUUID("selected")) {
                int wx = (int) Math.floor(vp.screenToWorldX(mx));
                int wz = (int) Math.floor(vp.screenToWorldZ(my));
                HnaNetwork.sendToServer(new Console.Input("mapmark", state.getUUID("selected"),
                        clickPolicy().ordinal(), wx + "," + wz));
                return true;
            }
            return false;
        }

        private static boolean near(dev.zeorez.historicalnations.client.CustomMapLayerRegistry.MapViewport vp,
                                    BlockPos pos, double mx, double my) {
            double dx = mx - vp.worldToScreenX(pos.getX() + 0.5);
            double dy = my - vp.worldToScreenY(pos.getZ() + 0.5);
            return dx * dx + dy * dy <= 64;
        }
    }
}
