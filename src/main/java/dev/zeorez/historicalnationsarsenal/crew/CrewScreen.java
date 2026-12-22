package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal;
import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import net.minecraft.client.*;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.*;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import java.util.*;

@Mod.EventBusSubscriber(modid=HistoricalNationsArsenal.MODID,value=Dist.CLIENT)
public final class CrewScreen extends Screen {
    public static final KeyMapping KEY=new KeyMapping("hna.crew.key",org.lwjgl.glfw.GLFW.GLFW_KEY_K,"key.categories.misc");
    private static Component tr(String id,Object... args){return Component.translatable("hna.crew."+id,args);}
    private static void open(boolean pinned){HnaNetwork.sendToServer(new Console.Input(pinned?"pinned":"open",new UUID(0,0),0,""));}
    @SubscribeEvent public static void keys(TickEvent.ClientTickEvent e){
        if(e.phase!=TickEvent.Phase.END)return;
        while(KEY.consumeClick())if(Minecraft.getInstance().screen==null&&Minecraft.getInstance().player!=null)open(hasShiftDown());
    }
    @SubscribeEvent public static void link(ScreenEvent.Init.Post e){
        String name=e.getScreen().getClass().getName();
        if(!name.startsWith("dev.zeorez.historicalnations.")&&!name.startsWith("com.talhanation.workers."))return;
        if(name.endsWith("PoliticalMapScreen")){MapToolbar.add(e,tr("crew"),()->open(hasShiftDown()));return;}
        if(name.endsWith("MilitaryScreen")||name.endsWith("PoliticalPanel")||name.endsWith("WorkerScreen"))
            e.addListener(Button.builder(tr("crew"),b->open(hasShiftDown())).bounds(4,e.getScreen().height-23,85,19).build());
    }
    private CompoundTag n;
    private int tab,seat,person,policy,page,ticks,left,top;
    private EditBox titleField;
    CrewScreen(CompoundTag n){super(tr("crew"));this.n=n;}
    public static void show(CompoundTag n){
        var mc=Minecraft.getInstance();
        if(mc.screen instanceof CrewScreen s&&s.n.getUUID("vehicle").equals(n.getUUID("vehicle"))){
            s.n=n;
            if(s.titleField==null||!s.titleField.isFocused())s.rebuildWidgets();
        }else if(!n.getBoolean("updateOnly"))mc.setScreen(new CrewScreen(n));
    }
    private void send(String action,int index,String val){HnaNetwork.sendToServer(new Console.Input(action,n.getUUID("vehicle"),index,val));}
    private void send(String action){send(action,0,"");}
    private Button button(int x,int y,int w,String key,Runnable cb){
        return addRenderableWidget(Button.builder(tr(key),b->cb.run()).bounds(left+x,top+y,w,18).build());
    }
    private void act(int x,int y,int w,String key){button(x,y,w,key,()->send(key));}
    private void cycle(int x,int y,int w,String key,int val,int len,java.util.function.IntConsumer setter){
        button(x,y,w,key,()->{setter.accept((val+1)%Math.max(1,len));rebuildWidgets();});
    }
    private ListTag people(){return n.getList("people",10);}
    private ListTag roles(){return n.getList("roles",8);}
    private ListTag stops(){return n.getList("stops",10);}
    private String kind(){return Fleet.Policy.values()[policy].name().toLowerCase(Locale.ROOT);}
    @Override protected void init(){
        left=(width-314)/2;top=(height-222)/2;titleField=null;
        if(!n.getBoolean("manage")){
            if(n.getBoolean("transit"))button(10,173,294,"buy",()->send("buy",n.getInt("fare"),""));
            return;
        }
        String[] tabs={"crew","orders","logistics","fishing"};
        int count=n.getBoolean("trawler")?4:3;
        for(int i=0;i<count;i++){
            int k=i;button(8+i*(298/count),26,296/count,tabs[i],()->{tab=k;rebuildWidgets();}).active=tab!=i;
        }
        if(tab==0){
            seat%=Math.max(1,roles().size());person%=Math.max(1,people().size());
            cycle(9,52,88,"seat",seat,roles().size(),i->seat=i);
            cycle(9,100,88,"candidate",person,people().size(),i->person=i);
            button(9,137,144,"assign",()->send("assign",seat,""+people().getCompound(person).getInt("id"))).active=!people().isEmpty();
            button(157,137,147,"release",()->send("release",seat,""));
            act(9,161,144,"board");act(157,161,147,"leave");
        }else if(tab==1){
            cycle(9,49,87,kind(),policy,Fleet.Policy.values().length,i->policy=i);
            button(99,49,58,"mark",()->send("mark",policy,"")).setTooltip(Tooltip.create(tr("markhint")));
            if(RouteMapLayer.canOpen()){
                act(160,49,45,"undo");act(207,49,49,"follow");
                button(258,49,46,"map_layer",()->RouteMapLayer.openMap(this));
            }else{
                act(160,49,55,"undo");act(218,49,86,"follow");
            }
            act(9,141,72,"move");act(84,141,71,"start");act(158,141,70,"home");act(231,141,73,"cancel");
            act(9,163,95,"pause");act(107,163,95,"resume");act(205,163,99,"repeat");
        }else if(tab==2){
            titleField=new EditBox(font,left+10,top+52,208,16,tr("rename"));titleField.setMaxLength(32);titleField.setValue(n.getString("name"));
            addRenderableWidget(titleField);button(224,51,80,"rename",()->{send("rename",0,titleField.getValue());titleField.setFocused(false);});
            act(9,163,95,"delay");if(n.getBoolean("transit"))act(107,163,95,"fare");
            cycle(205,163,99,"page",page,(n.getList("cargo",10).size()+14)/15,i->page=i);
        }else{
            act(9,143,144,"manual");act(157,143,147,"start");
            act(9,165,69,"pause");act(81,165,70,"resume");act(154,165,71,"home");act(228,165,76,"cancel");
        }
    }
    @Override public boolean isPauseScreen(){return false;}
    @Override public void tick(){if(++ticks%40==0&&(titleField==null||!titleField.isFocused()))send("refresh");}
    private void label(GuiGraphics g,int x,int y,String value,int color){
        g.drawString(font,font.plainSubstrByWidth(value,304-x),left+x,top+y,color,false);
    }
    private String point(int i){
        if(i<0||i>=stops().size())return "—";
        var row=stops().getCompound(i);
        var pos=BlockPos.of(row.getLong("pos"));
        return tr(row.getString("policy").toLowerCase(Locale.ROOT)).getString()+" "+pos.getX()+", "+pos.getZ();
    }
    private void map(GuiGraphics g){
        int x=left+10,y=top+72;
        g.fill(x,y,x+145,y+64,0xff152b31);
        if(stops().isEmpty())return;
        var pts=new ArrayList<BlockPos>();
        for(Tag row:stops())pts.add(BlockPos.of(((CompoundTag)row).getLong("pos")));
        var xs=pts.stream().mapToInt(BlockPos::getX).summaryStatistics();
        var zs=pts.stream().mapToInt(BlockPos::getZ).summaryStatistics();
        double scale=Math.min(132.0/Math.max(1,xs.getMax()-xs.getMin()),49.0/Math.max(1,zs.getMax()-zs.getMin()));
        int px=0,py=0;
        for(int i=0;i<pts.size();i++){
            int bx=x+6+(int)((pts.get(i).getX()-xs.getMin())*scale),by=y+6+(int)((pts.get(i).getZ()-zs.getMin())*scale);
            if(i>0)for(int k=0;k<150;k++){
                int dx=px+(bx-px)*k/150,dy=py+(by-py)*k/150;g.fill(dx,dy,dx+1,dy+1,0xff7db9ad);
            }
            boolean fish=stops().getCompound(i).getString("policy").equals("GROUND");
            g.fill(bx-2,by-2,bx+3,by+3,fish?0xff4dcfff:i==n.getInt("leg")?0xffffcb67:0xffeeeeee);
            if(fish)g.drawString(font,"≈",bx+3,by-5,0xff4dcfff,false);
            px=bx;py=by;
        }
    }
    @Override public void render(GuiGraphics g,int mx,int my,float dt){
        renderBackground(g);
        int gold=0xffebc782,white=0xffe6f1ed,green=0xff96d3c1;
        g.fill(left,top,left+314,top+222,0xff0c1c24);g.fill(left,top,left+314,top+2,gold);
        g.fill(left+6,top+46,left+308,top+185,0xff20363e);
        String name=n.getString("name");
        if(n.contains("model"))name+="   ·   "+Component.translatable(n.getString("model")).getString();
        label(g,10,10,name,gold);
        String state=tr(n.getString("mode").toLowerCase(Locale.ROOT)).getString();
        String ticket=n.getInt("fare")+" "+(n.contains("currency")?n.getString("currency"):"TRY");
        if(!n.getBoolean("manage")){
            label(g,13,64,tr("next",point(n.getInt("leg"))).getString(),white);
            if(n.contains("eta"))label(g,13,112,tr("eta",n.getInt("eta")).getString(),gold);
            label(g,13,89,tr("service",n.getInt("seats"),ticket).getString(),green);
        }else if(tab==0){
            if(!roles().isEmpty())label(g,103,57,(seat+1)+"/"+roles().size()+"   "+tr(roles().getString(seat)).getString(),gold);
            String who="—";
            for(Tag row:n.getList("crew",10)){
                var m=(CompoundTag)row;
                if(m.getInt("seat")==seat){
                    who=m.getString("name")+" · "+tr(m.getBoolean("aboard")?"aboard":"ashore").getString();
                    if(minecraft.level.getEntity(m.getInt("id")) instanceof LivingEntity e)
                        InventoryScreen.renderEntityInInventoryFollowsMouse(g,left+278,top+93,21,left+278-mx,top+77-my,e);
                }
            }
            label(g,11,80,who,white);
            if(!people().isEmpty()){
                var m=people().getCompound(person);
                label(g,102,106,m.getString("name"),white);
                if(minecraft.level.getEntity(m.getInt("id")) instanceof LivingEntity e)
                    InventoryScreen.renderEntityInInventoryFollowsMouse(g,left+280,top+132,26,left+280-mx,top+111-my,e);
            }else label(g,102,106,tr("none").getString(),green);
        }else if(tab==1){
            map(g);
            label(g,162,79,tr("stops",stops().size()).getString(),gold);
            label(g,162,97,point(n.getInt("leg")),white);
            if(n.contains("eta"))label(g,162,127,tr("eta",n.getInt("eta")).getString(),white);
            label(g,162,114,tr(n.getBoolean("repeat")?"loop":"once").getString(),green);
        }else if(tab==2){
            label(g,10,76,tr("capacity",n.getInt("used"),n.getInt("slots"),n.getInt("deliveries")).getString(),white);
            var list=n.getList("cargo",10);
            for(int i=0;i<15&&i+page*15<list.size();i++){
                var s=list.getCompound(i+page*15);
                var item=ForgeRegistries.ITEMS.getValue(ResourceLocation.tryParse(s.getString("item")));
                if(item==null)continue;
                var stack=new ItemStack(item,s.getInt("count"));int x=left+11+i*19;
                g.renderItem(stack,x,top+91);g.renderItemDecorations(font,stack,x,top+91);
                if(mx>=x&&mx<x+18&&my>top+90&&my<top+109)g.renderTooltip(font,stack,mx,my);
            }
            label(g,10,116,tr("schedule",n.getInt("delay")/20,ticket,(int)(100*n.getDouble("health"))).getString(),green);
            var log=n.getList("ledger",8);
            if(!log.isEmpty())label(g,10,131,"# "+log.getString(log.size()-1),white);
            label(g,10,146,tr("next",point(n.getInt("leg"))).getString(),gold);
        }else{
            StringJoiner team=new StringJoiner(" · ");
            for(Tag row:n.getList("crew",10)){
                var m=(CompoundTag)row;if(m.getInt("seat")<3)team.add(m.getString("name"));
            }
            label(g,10,52,team.toString(),white);
            label(g,10,68,point(0)+" → "+point(stops().size()-1),green);
            int[] fish=n.getIntArray("fish");
            if(fish.length==4)label(g,10,85,tr("catch",fish[0],fish[1],fish[2],fish[3]).getString(),white);
            label(g,10,103,tr("yield",(int)(100*n.getDouble("yield")),n.getInt("runs")).getString(),gold);
            label(g,10,120,tr("capacity",n.getInt("used"),n.getInt("slots"),n.getInt("deliveries")).getString(),green);
        }
        label(g,10,190,state+(n.getBoolean("manage")?"   ·   "+tr("reserve",(int)n.getDouble("fuel")).getString():""),gold);
        String error=n.getString("error");
        label(g,10,205,tr(error.isBlank()?"hint":error).getString(),error.isBlank()?green:0xffffae8d);
        super.render(g,mx,my,dt);
    }
}
