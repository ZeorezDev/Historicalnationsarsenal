package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.industry.ProductionPlan;
import dev.zeorez.historicalnationsarsenal.network.*;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.*;

public final class ProductionScreen extends Screen {
    private static final int GOLD = 0xEAC789, PAPER = 0xE5E5DA, GREEN = 0xA9DEAA, RED = 0xFFB28D;
    private final Screen parent;
    private final ProductionSnapshot data;
    private int x,y,w,h,page;
    private String query = "";
    private static Component t(String key,Object... args) { return Component.translatable("hna.line."+key,args); }

    public static void open(ProductionSnapshot data) {
        var mc = Minecraft.getInstance();
        if (mc.screen instanceof ProductionScreen old && old.data.id().equals(data.id())) {
            var next = new ProductionScreen(old.parent,data);
            next.page = old.page;
            next.query = old.query;
            mc.setScreen(next);
        } else mc.setScreen(new ProductionScreen(mc.screen,data));
    }

    private ProductionScreen(Screen parent,ProductionSnapshot data) {
        super(t("title"));
        this.parent=parent;
        this.data=data;
    }

    private record Row(ProductionPlan plan,ItemStack base,ItemStack fitting,ItemStack product) {}
    private final List<Row> rows = new ArrayList<>();
    private int count;

    @Override protected void init() {
        w=Math.min(550,width-12);
        h=Math.min(344,height-12);
        x=(width-w)/2;
        y=(height-h)/2;
        count=Math.max(1,(h-105)/39);
        EditBox filter = new EditBox(font,x+10,y+48,w-20,16,t("search"));
        filter.setHint(t("search"));
        filter.setValue(query);
        filter.setResponder(value -> {query=value;page=0;filterRows();});
        addRenderableWidget(filter);
        filterRows();
        addRenderableWidget(Button.builder(Component.literal("<"), b -> page=Math.max(0,page-1))
                .bounds(x+8,y+h-24,24,18).build());
        addRenderableWidget(Button.builder(Component.literal(">"), b -> page=Math.min(pages()-1,page+1))
                .bounds(x+84,y+h-24,24,18).build());
        addRenderableWidget(Button.builder(Component.translatable("hna.tech.refresh"),
                b -> HnaNetwork.sendToServer(new ProductionRequest(data.id()))).bounds(x+w-166,y+h-24,78,18).build());
        addRenderableWidget(Button.builder(Component.translatable("gui.back"),b -> onClose())
                .bounds(x+w-84,y+h-24,76,18).build());
    }

    private int pages() {return Math.max(1,(rows.size()+count-1)/count);}
    private static ItemStack stack(String key) {
        var item=ForgeRegistries.ITEMS.getValue(ResourceLocation.parse(key));
        return item==null ? ItemStack.EMPTY : item.getDefaultInstance();
    }
    private void filterRows() {
        rows.clear();
        for (var plan:ProductionPlan.ALL) {
            if (!data.access().containsKey(plan.product())) continue;
            var output=HnaItems.all().get(plan.product()).get().getDefaultInstance();
            var base=stack(plan.base());
            var fitting=stack(plan.fitting());
            String text=plan.product()+" "+output.getHoverName().getString()+" "+base.getHoverName().getString()+" "+fitting.getHoverName().getString();
            if (text.toLowerCase(Locale.ROOT).contains(query.toLowerCase(Locale.ROOT))) rows.add(new Row(plan,base,fitting,output));
        }
        page=Math.min(page,pages()-1);
    }
    private void line(GuiGraphics g,int dx,int dy,int limit,Component label,int color) {
        g.drawString(font,font.plainSubstrByWidth(label.getString(),limit),x+dx,y+dy,color,false);
    }
    @Override public void render(GuiGraphics g,int mx,int my,float delta) {
        renderBackground(g);
        g.fill(x-1,y-1,x+w+1,y+h+1,0xFFAD945E);
        g.fill(x,y,x+w,y+h,0xFF1B2224);
        line(g,10,7,w-20,title.copy().append("   /   "+data.name()),GOLD);
        line(g,10,20,w-20,t("total",data.total()),PAPER);
        line(g,10,33,w-20,t(data.condition(),data.powered()),data.condition().equals("online")?GREEN:RED);
        if (rows.isEmpty()) line(g,12,80,w-24,Component.translatable("hna.tech.empty"),PAPER);
        for(int i=0;i<count && page*count+i<rows.size();i++) {
            Row row=rows.get(page*count+i);
            var p=row.plan();
            int dy=70+i*39;
            g.fill(x+7,y+dy,x+w-7,y+dy+37,i%2==0?0xFF2B3637:0xFF232D2F);
            g.renderItem(row.product(),x+12,y+dy+10);
            String right=data.access().getOrDefault(p.product(),"locked");
            boolean allowed=right.equals("domestic") || right.equals("licensed");
            line(g,35,dy+3,w-44,row.product().getHoverName(),GOLD);
            line(g,35,dy+14,w-44,Component.translatable("hna.tech."+right),allowed?GREEN:RED);
            boolean base=data.bases().contains(p.base()), fitting=data.fittings().contains(p.fitting());
            String state=data.paired().contains(p.product())?"paired":base&&fitting?"split":"need";
            Component inputs=t(state).copy().append(" ").append(row.base().getHoverName()).append(" + ").append(row.fitting().getHoverName());
            line(g,35,dy+25,w-44,inputs,PAPER);
            if (mx>=x+7 && mx<x+w-7 && my>=y+dy && my<y+dy+37) {
                var tip=List.of(t("depot",row.base().getHoverName(),t(base?"seen":"absent")),
                        t("hand",row.fitting().getHoverName(),t(fitting?"seen":"absent")),t("scope"));
                g.pose().pushPose();
                g.pose().translate(0,0,400);
                g.renderComponentTooltip(font,tip,mx,my);
                g.pose().popPose();
            }
        }
        g.drawCenteredString(font,(page+1)+" / "+pages(),x+58,y+h-19,PAPER);
        super.render(g,mx,my,delta);
    }
    @Override public void onClose() { minecraft.setScreen(parent); }
    @Override public boolean isPauseScreen() { return false; }
}
