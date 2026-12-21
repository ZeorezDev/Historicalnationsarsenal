package dev.zeorez.historicalnationsarsenal.client;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.content.*;
import dev.zeorez.historicalnationsarsenal.network.*;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import dev.zeorez.historicalnationsarsenal.technology.*;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraftforge.fml.ModList;
import java.util.*;
import java.util.List;

public final class TechnologyScreen extends Screen {
    private final TechSnapshot data;
    private int x,y,w,h,tab,page,partner;
    private boolean revocable, offering;
    private String query = "", price = "0", days = "0";
    private ContentDefinition selected;
    private static final int GOLD = 0xEAC789, PAPER = 0xE5E5DA;
    private static Component t(String key, Object... args) {
        return Component.translatable("hna.tech." + key, args);
    }
    public TechnologyScreen(TechSnapshot data) {
        super(t("title"));
        this.data = data;
    }
    private void button(int dx, int dy, int size, Component label, boolean enabled, Runnable action) {
        Button b = Button.builder(label, ignored -> action.run()).bounds(x+dx,y+dy,size,18).build();
        b.active = enabled;
        addRenderableWidget(b);
    }
    private EditBox field(int dx, int dy, int size, String label, String value, boolean number) {
        EditBox box = new EditBox(font,x+dx,y+dy,size,16,t(label));
        box.setHint(t(label));
        box.setMaxLength(number ? 9 : 48);
        if (number) box.setFilter(v -> v.matches("[0-9]*"));
        box.setValue(value);
        return addRenderableWidget(box);
    }
    private static int group(ContentDefinition d) {
        return switch(d.category()) {
            case INDUSTRIAL_CLOTHING -> 1;
            case GROUND_VEHICLE, ARMORED_VEHICLE -> 2;
            case AIRCRAFT, NAVAL_VEHICLE -> 3;
            default -> 0;
        };
    }
    @Override protected void init() {
        w = Math.min(width-10, 526);
        h = Math.min(height-8, tab == 4 || offering ? 218 : 300);
        x = (width-w)/2;
        y = (height-h)/2;
        for (int i=0;i<5;i++) {
            int n = i;
            button(5+i*(w-10)/5,26,(w-10)/5-2,t("tab"+i),tab!=i || offering,() -> {
                tab=n; page=0; offering=false; rebuildWidgets();
            });
        }
        button(w-25,4,20,Component.literal("×"),true,this::onClose);
        button(w-104,h-24,98,t("refresh"),true,() -> HnaNetwork.sendToServer(TechRequest.open()));
        if (tab == 4) { contracts(); return; }
        if (offering) { offer(); return; }
        EditBox search = field(9,51,w-18,"search",query,false);
        search.setResponder(v -> {
            // EditBox fires this for cursor moves too; only a real text change rebuilds the list.
            if (v.equals(query)) return;
            query=v; page=0;
            int cursor=search.getCursorPosition();
            rebuildWidgets();
            for (var child:children()) if (child instanceof EditBox b) {
                setFocused(b);
                b.setCursorPosition(cursor);   // unlike moveCursorTo, does not re-fire the responder
                b.setHighlightPos(cursor);
            }
        });
        var list = ContentRegistry.catalog().sorted().stream().filter(d -> group(d)==tab && data.rights().containsKey(d.id()))
                .filter(d -> (d.historicalName()+" "+Component.translatable(d.translationKey()).getString()+" "+d.id())
                        .toLowerCase(Locale.ROOT).contains(query.toLowerCase(Locale.ROOT))).toList();
        paging(list.size());
        selected = list.isEmpty() ? null : list.get(page);
        int rows = Math.min(list.size(),(h-199)/20);
        int start = Math.max(0,Math.min(page-rows/2,list.size()-rows));
        for (int i=0;i<rows;i++) {
            int index = start+i;
            var row = list.get(index);
            var label = Component.literal(row.availability().introducedText()+"   ")
                    .append(Component.translatable(row.translationKey()));
            button(10,154+i*20,w-20,label,index!=page,() -> {page=index; rebuildWidgets();});
        }
        if (selected != null && data.leader())
            button(w-113,124,103,t("offer"),data.rights().get(selected.id())==Technology.Access.DOMESTIC
                    && !data.partners().isEmpty() && !data.currency().isBlank(),() -> { offering=true; rebuildWidgets(); });
    }
    private void paging(int count) {
        page = Math.max(0,Math.min(page,count-1));
        button(7,h-24,25,Component.literal("<"),page>0,() -> { page--; rebuildWidgets(); });
        button(95,h-24,25,Component.literal(">"),page+1<count,() -> { page++; rebuildWidgets(); });
        button(33,h-24,61,Component.literal((count==0?0:page+1)+" / "+count),false,() -> {});
    }
    private void offer() {
        var partnerRef=data.partners().get(partner);
        button(10,69,w-20,t("partner",partnerRef.name()),true,() -> {
            partner=(partner+1)%data.partners().size(); rebuildWidgets();
        });
        field(10,105,w/2-16,"price",price,true).setResponder(v -> price=v);
        field(w/2+5,105,w/2-16,"days",days,true).setResponder(v -> days=v);
        button(10,128,w-20,t(revocable?"revocable":"fixed"),true,() -> {
            revocable=!revocable; rebuildWidgets();
        });
        button(10,h-24,83,t("back"),true,() -> {offering=false; rebuildWidgets();});
        button(98,h-24,98,t("send"),true,() -> {
            if (!price.isEmpty() && !days.isEmpty())
                HnaNetwork.sendToServer(new TechRequest("offer",partnerRef.id(),selected.id(),
                        Integer.parseInt(price),Integer.parseInt(days),revocable));
        });
    }
    private void contracts() {
        paging(data.contracts().size());
        if (data.contracts().isEmpty() || !data.leader()) return;
        var l = data.contracts().get(page);
        button(9,h-47,96,t("accept"),l.state()==License.State.OFFER && l.buyer().equals(data.nation()),
                () -> HnaNetwork.sendToServer(new TechRequest("accept",l.id(),"",0,0,false)));
        button(110,h-47,108,t(l.state()==License.State.ACTIVE?"revoke":"cancel"),l.canClose(data.nation()),
                () -> HnaNetwork.sendToServer(new TechRequest("close",l.id(),"",0,0,false)));
    }
    private void line(GuiGraphics g,int dx,int dy,Component c,int color) {
        g.drawString(font,font.plainSubstrByWidth(c.getString(),w-dx-8),x+dx,y+dy,color);
    }
    private String name(UUID id) {
        if (id.equals(data.nation())) return data.name();
        return data.partners().stream().filter(n -> n.id().equals(id)).map(HncBridge.NationRef::name)
                .findFirst().orElse(id.toString());
    }
    @Override public void render(GuiGraphics g,int mx,int my,float delta) {
        renderBackground(g);
        g.fill(x-1,y-1,x+w+1,y+h+1,0xFFAD945E);
        g.fill(x,y,x+w,y+h,0xFF202A2C);
        if (ModList.get().isLoaded(HncBridge.MODID)) {
            dev.zeorez.historicalnations.client.Hoi4Assets.drawTiledPanel(g,x,y,w,h);
            dev.zeorez.historicalnations.client.Hoi4Assets.drawHeaderBar(g,x,y,w,24);
        }
        line(g,9,9,title.copy().append("   "+data.date()+"   "+data.name()),GOLD);
        if (tab==4 && !data.contracts().isEmpty()) {
            var l=data.contracts().get(page);
            line(g,12,54,Component.translatable("item.historical_nations_arsenal."+l.item()),GOLD);
            line(g,12,70,Component.literal(name(l.seller())+" → "+name(l.buyer())),PAPER);
            line(g,12,86,t(l.state().name().toLowerCase(Locale.ROOT)).copy().append("   "+l.price()+" "+l.currency()),GOLD);
            line(g,12,102,t(l.revocable()?"revocable":"fixed"),PAPER);
            line(g,12,118,l.days()==0?t("permanent"):l.state()==License.State.ACTIVE?
                    t("until",java.time.LocalDate.ofEpochDay(l.start()+l.days()).toString()):t("term",l.days()),PAPER);
        } else if (tab==4 || selected==null) line(g,12,83,t("empty"),PAPER);
        else if (offering) {
            line(g,10,53,Component.literal(selected.historicalName()),GOLD);
            line(g,10,92,t("price").copy().append(" "+data.currency()),PAPER);
            line(g,w/2+5,92,t("days"),PAPER);
        } else {
            var access=data.rights().get(selected.id());
            g.fill(x+10,y+75,x+54,y+119,0x88000000);
            g.pose().pushPose();
            g.pose().translate(x+16,y+81,0);
            g.pose().scale(2,2,1);
            g.renderItem(HnaItems.all().get(selected.id()).get().getDefaultInstance(),0,0);
            g.pose().popPose();
            line(g,63,77,Component.translatable(selected.translationKey()),GOLD);
            line(g,63,91,Component.literal(selected.historicalName()),PAPER);
            line(g,63,105,Component.translatable("hna.country."+selected.country()).copy()
                    .append("   ·   "+selected.availability().introducedText()),PAPER);
            line(g,12,126,data.date().isEmpty()?t("calendar"):data.nation()==null?
                    Component.translatable("hna.screen.profile.no_nation"):t(access.name().toLowerCase(Locale.ROOT)),
                    access.allowed()?0xA9DEAA:0xFFB28D);
            if (data.imports().contains(selected.id())) line(g,12,140,t("import"),GOLD);
        }
        if (!data.result().isEmpty() && tab!=4 && !offering) line(g,10,h-40,t(data.result()),GOLD);
        super.render(g,mx,my,delta);
    }
    @Override public boolean isPauseScreen() { return false; }
}
