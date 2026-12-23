package dev.zeorez.historicalnationsarsenal.crew;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraftforge.client.event.ScreenEvent;

import java.util.ArrayList;
import java.util.List;

/** Seats the crew button in the toolbar of HNC's world map, next to the route layer, in the style and row layout HNC uses itself. */
final class MapToolbar {
    private static final int X = 6, Y = 4, H = 18, GAP = 3;
    private MapToolbar() {}

    static void add(ScreenEvent.Init.Post e, Component label, Runnable action) {
        Screen screen = e.getScreen();
        var font = Minecraft.getInstance().font;
        List<Button> row = new ArrayList<>();
        int right = screen.width - X, last = Y, routes = -1;
        boolean compact = true;
        for (var c : e.getListenersList()) {
            if (!(c instanceof Button b) || b.getHeight() != H) continue;
            String text = b.getMessage().getString();
            if (text.equals("+") || text.equals("−") || key(b.getMessage()).equals("hn.panel.back")) { right = Math.min(right, b.getX()); continue; }
            row.add(b);
            last = Math.max(last, b.getY());
            compact &= b.getWidth() == font.width(b.getMessage()) + 6;
            if (key(b.getMessage()).equals("hna.crew.map_layer")) routes = row.size();
        }
        Button crew = new BarButton(font.width(label) + (compact ? 6 : 12), label, action);
        row.add(routes < 0 ? row.size() : routes, crew);
        int x = X, y = Y;
        for (Button b : row) {
            if (x + b.getWidth() > (y == Y ? right - GAP : screen.width - X)) { x = X; y += H + GAP; }
            b.setX(x); b.setY(y);
            x += b.getWidth() + GAP;
        }
        e.addListener(crew);
        if (y > last) grow(e, y - last);
    }

    private static String key(Component c) { return c.getContents() instanceof TranslatableContents t ? t.getKey() : ""; }

    /** One more row was needed: the bar and the search box below it follow. */
    private static void grow(ScreenEvent.Init.Post e, int by) {
        try {
            var f = e.getScreen().getClass().getDeclaredField("toolbarHeight");
            f.setAccessible(true);
            f.setInt(e.getScreen(), f.getInt(e.getScreen()) + by);
            for (var c : e.getListenersList()) if (c instanceof EditBox box) box.setY(box.getY() + by);
        } catch (ReflectiveOperationException | RuntimeException ignored) {}
    }

    static final class BarButton extends Button {
        BarButton(int width, Component label, Runnable action) {
            super(0, 0, width, H, label, b -> action.run(), DEFAULT_NARRATION);
            setTooltip(Tooltip.create(label));
        }
        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float pt) {
            var font = Minecraft.getInstance().font;
            g.fill(getX(), getY(), getX() + width, getY() + height, isHoveredOrFocused() ? 0xFF3E4B4C : 0xFF242C2F);
            g.renderOutline(getX(), getY(), width, height, 0xFF71654C);
            g.drawString(font, getMessage(), getX() + (width - font.width(getMessage())) / 2, getY() + 5, 0xFFEDE6D5, false);
        }
    }
}
