package dev.zeorez.historicalnationsarsenal.smoke;

import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnations.api.EconomyApi;
import dev.zeorez.historicalnations.core.*;
import dev.zeorez.historicalnations.geography.Geography;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.country.NationEquipmentProfiles;
import dev.zeorez.historicalnationsarsenal.technology.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import java.util.UUID;

@Mod.EventBusSubscriber(modid="historical_nations_arsenal")
public final class LicenseSmoke {
    private static ServerPlayer player(MinecraftServer s, String name) {
        return new ServerPlayer(s, s.overworld(), new GameProfile(UUID.nameUUIDFromBytes(name.getBytes()),name));
    }

    private static UUID found(WorldRegistry w, ServerPlayer p, int index) throws Exception {
        var ctor = Geography.Founding.class.getDeclaredConstructor(int.class,String.class);
        ctor.setAccessible(true); // Supply a synthetic settlement in the isolated flat world.
        var town = UUID.randomUUID();
        w.createTownWithTerritory(town,p.getUUID(),ctor.newInstance(index,"City"+index),
                new Territory.Location(Level.OVERWORLD.location(),index,0),new Territory(town,p.getUUID(),index));
        return w.createNation(p.getUUID(),"Nation"+index).id();
    }

    private static void expect(boolean value, String step) {
        if (!value) throw new AssertionError(step);
    }

    @SubscribeEvent
    public static void run(ServerStartedEvent event) {
        MinecraftServer s = event.getServer();
        if (!Boolean.getBoolean("hna.licenseSmoke") || !s.getWorldData().getLevelName().equals("smoke05")) return;
        try {
            var w = WorldRegistry.get(s);
            var a = player(s,"Seller");
            var b = player(s,"Buyer");
            var db = LicenseBook.get(s);
            var date = w.chronicle.calendar().currentDate();
            var item = ContentRegistry.catalog().sorted().stream().filter(d -> d.category().itemBacked()
                    && !d.retired() && d.availability().availableOn(date)).findFirst().orElseThrow();
            String key = item.id();
            if (!w.nations().isEmpty()) {
                var buyer = w.getPlayerNation(b.getUUID()).orElseThrow().id();
                expect(Technology.production(s,buyer,key)==Technology.Access.LICENSED,"restart grant");
                expect(w.nationTreasuryBalance(buyer,"TRY")==65,"restart balance");
                var active = db.visible(buyer,date.toEpochDay()).get(0);
                expect(db.act(a,"close",active.id(),"",0,0,false),"revocation");
                expect(!Technology.production(s,buyer,key).allowed(),"revoke right");
                System.out.println("LICENSE RESTART PASS");
                return;
            }
            var seller = found(w,a,1);
            var buyer = found(w,b,2);
            NationEquipmentProfiles.get(s).set(seller,item.country(),a.getUUID(),date.toString());
            DailyFinance.login(new PlayerEvent.PlayerLoggedInEvent(b));
            expect(Technology.production(s,seller,key)==Technology.Access.DOMESTIC,"domestic");
            expect(!db.act(b,"offer",seller,key,35,30,true),"unauthorized resale");
            expect(db.act(a,"offer",buyer,key,35,30,true),"offer");
            var id = db.visible(buyer,date.toEpochDay()).get(0).id();
            expect(!db.act(a,"accept",id,"",0,0,false),"self acceptance");
            expect(!db.act(b,"accept",id,"",0,0,false),"insufficient funds");
            EconomyApi.get(s).deposit(b,EconomyApi.Bank.NATION,100,"TRY");
            expect(db.act(b,"accept",id,"",0,0,false),"paid acceptance");
            expect(!db.act(b,"accept",id,"",0,0,false),"replay");
            expect(Technology.production(s,buyer,key)==Technology.Access.LICENSED,"access");
            expect(w.nationTreasuryBalance(buyer,"TRY")==65 && w.nationTreasuryBalance(seller,"TRY")==35,"conservation");
            expect(a.getInventory().isEmpty() && b.getInventory().isEmpty(),"inventory unchanged");
            System.out.println("LICENSE PAYMENT PASS");
        } catch (Throwable t) {
            System.err.println("LICENSE TEST FAILED");
            t.printStackTrace();
        }
    }
}
