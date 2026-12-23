package dev.zeorez.historicalnationsarsenal.crew;

import com.mojang.authlib.GameProfile;
import com.mojang.blaze3d.platform.NativeImage;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.player.PlayerModelPart;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.*;

/** Render-only test. The marker is confined to the skin's four leg UV islands. */
@Mod.EventBusSubscriber(modid=MODID)
public final class WalkTrial {
    private static final String[] LEGS={"shorts","trousers","battle_legs","navy_legs","crew_legs","raf_legs",
            "ats_skirt","waaf_skirt","wrns_skirt","work_legs","skirt"};
    private static final String[] FEET={"boots","gaiters","flying_boots","shoes","work_boots"};
    private static final String[] TOP={"drill","service","battle","sailor","tank","waaf","ats","waaf","wrns","factory","nurse"};
    private static ResourceLocation marker;
    private static RemotePlayer sample, regular;
    private static int frame;
    @SubscribeEvent public static void hideLabel(net.minecraftforge.client.event.RenderNameTagEvent e) {
        if(e.getEntity()==regular || e.getEntity()==sample)
            e.setResult(net.minecraftforge.eventbus.api.Event.Result.DENY);
    }
    private static ItemStack item(String id){return new ItemStack(HnaItems.all().get("gb_"+id).get());}
    private static RemotePlayer actor(Minecraft mc, boolean test) {
        return new RemotePlayer(mc.level,new GameProfile(UUID.randomUUID(),"WalkTest")){
            @Override public ResourceLocation getSkinTextureLocation(){return test?marker:mc.player.getSkinTextureLocation();}
            @Override public String getModelName(){return "default";}
            @Override public boolean isModelPartShown(PlayerModelPart part){return true;}
        };
    }
    @SubscribeEvent public static void render(RenderGuiEvent.Post event){
        var mc=Minecraft.getInstance();
        if(mc.level==null || mc.player==null || mc.screen!=null || mc.player.tickCount<25)return;
        try {
            if(frame==0){
                NativeImage pixels=new NativeImage(64,64,false);
                pixels.fillRect(0,0,64,64,0xff536e83);
                pixels.fillRect(0,16,16,32,0xffff00ff);
                pixels.fillRect(0,48,32,16,0xffff00ff);
                marker=mc.getTextureManager().register("leg_marker",new DynamicTexture(pixels));
                sample=actor(mc,true);
                regular=actor(mc,false);
            }
            boolean test=frame<88;
            int leg=test?frame/8:0;
            var actor=test?sample:regular;
            var g=event.getGuiGraphics();
            g.pose().pushPose();g.pose().translate(0,0,700);
            g.fill(0,0,640,360,0xff435563);
            actor.setItemSlot(EquipmentSlot.HEAD,item("slouch"));
            actor.setItemSlot(EquipmentSlot.CHEST,item(TOP[leg]));
            actor.setItemSlot(EquipmentSlot.LEGS,item(LEGS[leg]));
            actor.walkAnimation.update(test?1f:.76f,1f);
            int cols=test?5:3;
            for(int i=0;i<cols;i++){
                actor.setItemSlot(EquipmentSlot.FEET,item(FEET[test?i:0]));
                float yaw=test?(frame%2==0?1.65f:-1.65f):(i-1)*1.42f;
                InventoryScreen.renderEntityInInventoryFollowsAngle(g,(2*i+1)*320/cols,304,test?112:127,yaw,-.19f,actor);
            }
            g.pose().popPose();g.flush();
            String file=(test?"marker_":"walk_")+frame+".png";
            Screenshot.grab(mc.gameDirectory,file,mc.getMainRenderTarget(),msg->{});
            if(++frame==148){LOGGER.info("GB-WALK rendered all {} frames",frame);mc.stop();}
        }catch(Throwable t){LOGGER.error("GB-WALK failed",t);mc.stop();}
    }
}
