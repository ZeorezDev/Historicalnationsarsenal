package dev.zeorez.historicalnationsarsenal.client;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.CommonComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import java.util.ArrayList;
import java.util.List;

/**
 * Plain help page for driving Immersive Vehicles and for HNA vehicle ownership. Tank triggers are remappable Minecraft key bindings.
 */
public final class VehicleHelpScreen extends Screen {
    static final String[] TOPICS = {"enter", "start", "drive", "seats", "refuel", "storage", "working", "armour", "repair", "ownership"};
    private final List<FormattedCharSequence> lines = new ArrayList<>();
    private int scroll;

    public VehicleHelpScreen() { super(Component.translatable("hna.vehicle.help.title")); }

    @Override
    protected void init() {
        lines.clear();
        int w = Math.min(width - 40, 420);
        for (String t : TOPICS) {
            lines.addAll(font.split(Component.translatable("hna.vehicle.help." + t + ".title").withStyle(s -> s.withBold(true).withColor(0xE0C070)), w));
            lines.addAll(font.split(Component.translatable("hna.vehicle.help." + t), w));
            lines.add(FormattedCharSequence.EMPTY);
        }
        addRenderableWidget(Button.builder(CommonComponents.GUI_DONE, b -> onClose())
                .bounds(width / 2 - 50, height - 28, 100, 20).build());
    }

    private int visible() { return (height - 70) / (font.lineHeight + 1); }

    @Override
    public boolean mouseScrolled(double x, double y, double delta) {
        scroll = Math.max(0, Math.min(Math.max(0, lines.size() - visible()), scroll - (int) Math.signum(delta) * 3));
        return true;
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        renderBackground(g);
        g.drawCenteredString(font, title, width / 2, 14, 0xFFFFFF);
        int w = Math.min(width - 40, 420), x = (width - w) / 2, y = 34;
        for (int i = scroll; i < Math.min(lines.size(), scroll + visible()); i++, y += font.lineHeight + 1)
            g.drawString(font, lines.get(i), x, y, 0xDDDDDD, false);
        super.render(g, mx, my, pt);
    }
}
