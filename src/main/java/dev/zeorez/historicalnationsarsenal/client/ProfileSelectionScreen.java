package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import dev.zeorez.historicalnationsarsenal.network.OpenProfileScreenPacket;
import dev.zeorez.historicalnationsarsenal.network.SelectProfilePacket;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.MultiLineLabel;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;

/**
 * Simple equipment-profile chooser for HNC nation officials. Every button only sends a request;
 * the server re-checks HNC authority and answers with a refreshed screen.
 */
public final class ProfileSelectionScreen extends Screen {
    private final OpenProfileScreenPacket data;
    private int page;
    private MultiLineLabel notice = MultiLineLabel.EMPTY;

    public ProfileSelectionScreen(OpenProfileScreenPacket data) {
        super(Component.translatable("hna.screen.profile.title"));
        this.data = data;
    }

    @Override
    protected void init() {
        clearWidgets();
        notice = MultiLineLabel.create(font, Component.translatable("hna.screen.profile.notice"), Math.min(420, width - 32));
        int columns = width >= 432 ? 2 : 1;
        int w = Math.min(206, (width - 22) / columns);
        int x = (width - (w + 4) * columns + 4) / 2;
        int rows = Math.max(1, (height - 126 - notice.getLineCount() * 10) / 22);
        int size = columns * rows;
        int pages = Math.max(1, (data.profiles().size() + size - 1) / size);
        page = Math.min(page, pages - 1);
        for (int i = 0; i < size && page * size + i < data.profiles().size(); i++) {
            String id = data.profiles().get(page * size + i);
            boolean current = id.equals(data.current());
            Component label = Component.translatable("hna.country." + id);
            if (current) label = label.copy().append(" ").append(Component.translatable("hna.screen.profile.current_marker"));
            Button b = Button.builder(label, btn -> HnaNetwork.CHANNEL.sendToServer(new SelectProfilePacket(id)))
                    .bounds(x + (i % columns) * (w + 4), 66 + (i / columns) * 22, w, 20)
                    .tooltip(Tooltip.create(Component.translatable("hna.country." + id + ".desc")))
                    .build();
            b.active = data.canSelect() && !current;
            addRenderableWidget(b);
        }
        int y = 66 + rows * 22;
        if (pages > 1) {
            addRenderableWidget(Button.builder(Component.literal("<"), b -> { page--; init(); })
                    .bounds(width / 2 - 138, y, 26, 20).build()).active = page > 0;
            addRenderableWidget(Button.builder(Component.literal(">"), b -> { page++; init(); })
                    .bounds(width / 2 + 112, y, 26, 20).build()).active = page + 1 < pages;
        }
        addRenderableWidget(Button.builder(Component.translatable("gui.done"), btn -> onClose())
                .bounds((width - 100) / 2, height - 30, 100, 20).build());
        addRenderableWidget(Button.builder(Component.translatable("hna.tech.title"),
                btn -> HnaNetwork.sendToServer(dev.zeorez.historicalnationsarsenal.network.TechRequest.open()))
                .bounds(width / 2 - 105, y, 210, 20).build());
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        renderBackground(g);
        g.drawCenteredString(font, title, width / 2, 12, 0xFFFFFF);
        Component nation = data.nationName().isEmpty()
                ? Component.translatable("hna.screen.profile.no_nation").withStyle(ChatFormatting.RED)
                : Component.translatable("hna.screen.profile.nation", data.nationName());
        g.drawCenteredString(font, nation, width / 2, 28, 0xE0E0E0);
        Component current = data.current().isEmpty()
                ? Component.translatable("hna.screen.profile.none")
                : Component.translatable("hna.country." + data.current());
        g.drawCenteredString(font, Component.translatable("hna.screen.profile.current", current), width / 2, 40, 0xE0E0E0);
        if (!data.canSelect() && !data.nationName().isEmpty())
            g.drawCenteredString(font, Component.translatable("hna.screen.profile.read_only").withStyle(ChatFormatting.GOLD), width / 2, 52, 0xFFFFFF);
        notice.renderCentered(g, width / 2, height - 35 - notice.getLineCount() * 10);
        super.render(g, mouseX, mouseY, partialTick);
    }

    @Override
    public boolean isPauseScreen() { return false; }
}
