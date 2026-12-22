package dev.zeorez.historicalnationsarsenal.registry.vehicle;

import dev.zeorez.historicalnationsarsenal.content.ContentDefinition;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import java.util.List;
import java.util.function.Function;

/** Remains available for inventory saves even when the flight addon is absent. */
public final class AircraftKit extends Item implements HistoricalItem {
    private final ContentDefinition definition;
    public static volatile Function<UseOnContext,InteractionResult> assemble;
    public AircraftKit(ContentDefinition d) {
        super(new Properties().stacksTo(1));
        definition=d;
    }
    public ContentDefinition definition() { return definition; }
    @Override public InteractionResult useOn(UseOnContext ctx) {
        if (assemble!=null) return assemble.apply(ctx);
        if (ctx.getPlayer()!=null) ctx.getPlayer().displayClientMessage(Component.translatable("hna.flight.missing"),true);
        return InteractionResult.FAIL;
    }
    @Override public void appendHoverText(ItemStack stack,Level level,List<Component> tip,TooltipFlag flag) {
        HistoricalItem.appendHistoricalTooltip(definition,tip);
        var g=definition.gameplay();
        String status=g.getString("production_status","");
        if("prototype".equals(status)) tip.add(Component.translatable("hna.flight.status.prototype").withStyle(net.minecraft.ChatFormatting.GOLD));
        else if(g.getBoolean("imported",false)) tip.add(Component.translatable("hna.flight.status.imported").withStyle(net.minecraft.ChatFormatting.AQUA));
        else if("postwar".equals(status)) tip.add(Component.translatable("hna.flight.status.postwar").withStyle(net.minecraft.ChatFormatting.GRAY));
        String spaceKey=g.getBoolean("seaplane",false)?"hna.flight.seaplane_space":"hna.flight.space";
        tip.add(definition.id().equals("de_fi156")?Component.translatable("hna.flight.hangar"):
                Component.translatable(spaceKey,Math.max(19,5+2*(int)Math.ceil(g.getDouble("width_m",0)/2)),
                Math.max(15,5+2*(int)Math.ceil(g.getDouble("length_m",0)/2)),Math.max(6,2+(int)Math.ceil(g.getDouble("height_m",0)))));
        if(definition.country().equals("soviet_union"))
            tip.add(Component.translatable("hna.flight.controls_tip").withStyle(net.minecraft.ChatFormatting.DARK_GRAY));
    }
}
