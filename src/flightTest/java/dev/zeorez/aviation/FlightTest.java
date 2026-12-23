package dev.zeorez.aviation;

import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.core.*;
import net.minecraft.world.*;
import net.minecraft.world.item.*;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.*;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import com.mojang.authlib.GameProfile;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.HistoricalNationsArsenal.LOGGER;

@Mod.EventBusSubscriber(modid=Aviation.ID)
public class FlightTest {
    static final boolean CABIN=Boolean.getBoolean("hna.cabinTest");
    static final boolean LAND=Boolean.getBoolean("hna.landingTest");
    static final boolean GROUND=Boolean.getBoolean("hna.groundTest") || LAND;
    /** Comma separated aircraft ids: gallery, cabin checks and sorties for one shard of the fleet. */
    static final Set<String> FLEET=Set.of(System.getProperty("hna.fleet","").split(","));
    static final boolean SHARD=!FLEET.contains("");
    static volatile int t=GROUND || SHARD?354:0;
    static volatile String gallery="",captured="";
    static int index;
    static volatile int age;
    static volatile int run=-1;
    static double forward,reverse,peak;
    static float yaw,bank;
    static boolean raised;
    static volatile boolean flying;
    static final List<Airframe> frames=Airframe.ALL.values().stream().filter(f->!LAND || f.pitch()==0 || f.id().equals("de_ju87")).filter(f->!SHARD || FLEET.contains(f.id())).toList();
    record Sortie(Airframe frame,boolean water){}
    /** Wheeled sorties first, then every seaplane from a lake dug over the strip. */
    static final List<Sortie> sorties=new ArrayList<>();
    static {
        for(var f:frames) if(!f.seaplane() || f.amphibian()) sorties.add(new Sortie(f,false));
        for(var f:frames) if(f.seaplane()) sorties.add(new Sortie(f,true));
    }
    static volatile boolean water;
    static int hold;
    /** Throttle-back tick: a hull or a heavy bomber needs a longer run. */
    static int cut() {return water || plane!=null && plane.frame().span()>32?240:170;}
    static boolean lake;
    static void lake(net.minecraft.server.level.ServerLevel level) {
        lake=true;
        for(int x=-52;x<=148;x++) for(int z=96;z<=420;z++) for(int y=-62;y<=-61;y++)
            level.setBlock(new BlockPos(x,y,z),Blocks.WATER.defaultBlockState(),2);
        level.setBlock(new BlockPos(48,-61,95),Blocks.IRON_BLOCK.defaultBlockState(),2);
    }
    static void dock(net.minecraft.server.level.ServerPlayer p,Airframe f) {
        var level=p.serverLevel();
        var quay=new BlockPos(48,-61,95);
        p.connection.teleport(48.5,-60,93.5,0,0);
        p.setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(HnaItems.all().get(f.id()).get()));
        check(Aviation.readySeaplaneDock(level,quay,p,f)==Direction.SOUTH,"dock clear "+f.id());
        level.setBlock(quay.offset(0,2,6),Blocks.STONE.defaultBlockState(),2);
        check(Aviation.readySeaplaneDock(level,quay,p,f)==null,"dock obstruction rejected "+f.id());
        level.setBlock(quay.offset(0,2,6),Blocks.AIR.defaultBlockState(),2);
        var ctx=new UseOnContext(p,InteractionHand.MAIN_HAND,new BlockHitResult(Vec3.atCenterOf(quay),Direction.UP,quay,false));
        boolean ok=Aviation.assemble(ctx)==InteractionResult.CONSUME;
        var built=level.getEntitiesOfClass(Aviation.Storch.class,new AABB(quay).inflate(40));
        check(ok && built.size()==1 && built.get(0).frame()==f,"dock assembly "+f.id());
        if(!built.isEmpty()){
            var moored=built.get(0);
            level.setBlock(quay,Blocks.ANVIL.defaultBlockState(),2);
            level.setBlock(quay.above(),Blocks.BARREL.defaultBlockState(),2);
            var barrel=(net.minecraft.world.level.block.entity.BarrelBlockEntity)level.getBlockEntity(quay.above());
            barrel.setItem(0,new ItemStack(Items.IRON_INGOT));
            moored.setHealth(.6f);
            level.setBlock(quay.offset(0,1,-5),Blocks.STONE.defaultBlockState(),2); // the field behind the quay is a valid land strip
            level.setBlock(quay.offset(0,0,20),Blocks.STONE.defaultBlockState(),2);
            check(!Airfield.service(p,quay.above(),barrel,moored),"blocked water runway refused "+f.id());
            level.setBlock(quay.offset(0,0,20),Blocks.WATER.defaultBlockState(),2);
            check(Airfield.service(p,quay.above(),barrel,moored) && barrel.isEmpty() && moored.getHealth()>.7,"dock service "+f.id());
            level.setBlock(quay.offset(0,1,-5),Blocks.AIR.defaultBlockState(),2);
            level.setBlock(quay.above(),Blocks.AIR.defaultBlockState(),2);
            level.setBlock(quay,Blocks.IRON_BLOCK.defaultBlockState(),2);
        }
        built.forEach(net.minecraft.world.entity.Entity::discard);
        p.setItemInHand(InteractionHand.MAIN_HAND,ItemStack.EMPTY);
    }
    static Aviation.Storch plane;
    static FakePlayer stranger;
    static final BlockPos C=new BlockPos(48,-61,48);
    static Item ammo(Airframe f) {return HnaItems.all().get(f.id().startsWith("su_")?"su_rifle_ammo":"de_rifle_ammo").get();}
    static void check(boolean pass,String label) { LOGGER.info("[flight] {} {}",pass?"PASS":"FAIL",label); }
    @SubscribeEvent public static void tick(TickEvent.ServerTickEvent e) {
        if (!Boolean.getBoolean("hna.flightTest") || e.phase!=TickEvent.Phase.END) return;
        var players=e.getServer().getPlayerList().getPlayers();
        if (players.isEmpty()) return;
        var p=players.get(0);
        var level=p.serverLevel();
        if (++t==10) {
            p.stopRiding();
            p.connection.teleport(49,-60,49,0,0);
            level.setDayTime(1000);
        }
        if (t==52) {
            for(var old:level.getEntitiesOfClass(Aviation.Storch.class,new AABB(C).inflate(39))) old.discard();
            for(int x=-9;x<=9;x++) for(int z=-7;z<=7;z++) {
                var b=C.offset(x,0,z);
                level.setBlock(b,(x==0&&z==0?Blocks.IRON_BLOCK:Blocks.STONE).defaultBlockState(),2);
                for(int h=1;h<6;h++) level.setBlock(b.above(h),(Math.abs(x)==9&&Math.abs(z)==7?Blocks.IRON_BLOCK:Blocks.AIR).defaultBlockState(),2);
                level.setBlock(b.above(6),Blocks.SMOOTH_STONE.defaultBlockState(),2);
            }
            p.setGameMode(GameType.SURVIVAL);
            p.setItemInHand(InteractionHand.MAIN_HAND,new ItemStack(HnaItems.all().get("de_fi156").get()));
            var ctx=new UseOnContext(p,InteractionHand.MAIN_HAND,new BlockHitResult(Vec3.atCenterOf(C),Direction.UP,C,false));
            level.setBlock(C.above(6),Blocks.AIR.defaultBlockState(),2);
            check(Aviation.assemble(ctx)==InteractionResult.FAIL && !p.getMainHandItem().isEmpty(),"incomplete roof rejected");
            level.setBlock(C.above(6),Blocks.STONE.defaultBlockState(),2);
            level.setBlock(C.above(3),Blocks.STONE.defaultBlockState(),2);
            check(!Aviation.ready(level,C,p),"obstruction rejected");
            level.setBlock(C.above(3),Blocks.AIR.defaultBlockState(),2);
            check(Aviation.assemble(ctx)==InteractionResult.CONSUME && p.getMainHandItem().isEmpty(),"one kit consumed");
            plane=level.getEntitiesOfClass(Aviation.Storch.class,new AABB(C).inflate(9)).stream().findFirst().orElse(null);
            check(plane!=null && plane.getPassengerSpace()==2,"two seats");
            check(!Aviation.ready(level,C,p),"overlap rejected");
            p.setGameMode(GameType.CREATIVE);
            p.connection.teleport(54,-60,62,154,0);
        }
        if(t==355) {
            if(GROUND){flying=!CABIN;p.setGameMode(GameType.CREATIVE);}
            p.stopRiding();
            if(plane!=null) plane.discard();
            plane=null;
            p.setItemInHand(InteractionHand.MAIN_HAND,ItemStack.EMPTY);
            p.connection.teleport(49,-60,111,150,0);
            level.setDayTime(2000);
            level.setWeatherParameters(6000,0,false,false);
        }
        if(t>=380){
            if(plane==null) {
                if(index>=(flying?sorties.size():frames.size())){
                    if(!flying && !CABIN){index=0;flying=true;gallery="";}
                    else {gallery="done";return;}
                }
                water=flying && sorties.get(index).water();
                var f=flying?sorties.get(index).frame():frames.get(index);
                index++;
                if(water) {
                    if(!lake) lake(level);
                    dock(p,f);
                }
                for(var old:level.getEntitiesOfClass(Aviation.Storch.class,new AABB(48,-60,110,49,-59,111).inflate(12))) old.discard();
                plane=Aviation.PLANES.get(f.id()).get().create(level);
                plane.moveTo(48,water?-60.3:-59.985,110,0,water?-2.5f:-f.pitch());
                check(level.addFreshEntity(plane),"spawn "+f.id());
                VehicleOwnership.get(p.server).registerPlaced(plane.getUUID(),p.getUUID(),f.id(),level.getGameTime());
                p.connection.teleport(48-f.span()*.12,-60,110+f.nose()+.2,-43,0);
                if(flying){
                    run=0; peak=-60;bank=0;raised=false;
                    p.connection.teleport(48,-60,110,0,0);
                    p.startRiding(plane,true);
                }else gallery=f.id();
                age=0;
            }
            // A hull glides on before it backs up: hold the reverse key 25 ticks longer on water.
            if(flying && water && age==48 && hold<25)hold++; else age++;
            if(age==1)hold=0;
            if(flying) {
                var f=plane.frame();
                run=age;
                // Keys follow the client clock, so take the furthest point instead of the position on one server tick.
                if(age==1)forward=plane.getZ();
                if(age<=50)forward=Math.max(forward,plane.getZ());
                if(age==50)reverse=plane.getZ();
                if(GROUND && !LAND && f.pitch()>0 && f.span()<19 && age==51) {
                    LOGGER.info("[ground] {} W={} S={}",f.id(),forward-110,reverse-forward);
                    check(forward>110.1 && reverse<forward-.1,"taxi "+f.id());
                    p.stopRiding();
                    plane.discard();
                    plane=null;
                    run=-1;
                    p.connection.teleport(48,-60,110,0,0);
                    return;
                }
                if(age>=52 && age<cut())plane.setEngineTarget(1);
                if(age>=cut())plane.setEngineTarget(0);
                if(SHARD && f.armed() && age==cut()-62) plane.setItem(plane.getContainerSize()-1,new ItemStack(ammo(f),8));
                if(SHARD && f.armed() && age>=cut()-60 && age<cut()-44) plane.trigger(p);
                peak=Math.max(peak,plane.getY());
                raised|=plane.getEntityData().get(Aviation.Storch.UP);
                bank=Math.max(bank,Math.abs(plane.getRoll()));
                boolean down=water?plane.seaplaneOnWater() && plane.getY()<-59.8:plane.onGround() && plane.getY()<-59.92;
                if(age>=cut()+20 && down || age>=(SHARD?520:390)){
                    LOGGER.info("[sortie] {} W={} S={} peak={} yaw={} roll={} gear={} end={} ticks={} rider={}",f.id(),forward-110,reverse-forward,peak+60,plane.getYRot(),bank,raised,plane.position(),age,p.getVehicle()==plane);
                    check(forward>110.1 && reverse<forward-.1,"taxi "+f.id());
                    check(peak>-58 && plane.getZ()>125,(water?"water flight ":"flight ")+f.id());
                    check(peak>-58 && down && plane.isAlive() && p.getVehicle()==plane,(water?"water landing ":"landing ")+f.id());
                    if(SHARD && f.armed()) check(plane.getItem(plane.getContainerSize()-1).getCount()<8,"fired in flight "+f.id());
                    if(SHARD && f.retractable()) check(raised,"gear retracted "+f.id());
                    p.stopRiding();
                    plane.discard();
                    plane=null;
                    run=-1;
                    p.connection.teleport(48,-60,110,0,0);
                }
                return;
            }
            if(CABIN && gallery.equals(captured)) {
                if(!p.isPassenger()){
                    p.connection.teleport(48,-60,110,0,0);
                    check(p.startRiding(plane,true),"cabin "+plane.frame().id());
                    age=0;
                }
                if(age<16)return;
                p.stopRiding();
                plane.discard();
                plane=null;
                return;
            }
            if(age>200 || gallery.equals(captured)){
                var f=plane.frame();
                check(gallery.equals(captured),"render "+f.id());
                check(plane.getPassengerSpace()==f.seats() && plane.getShapes().size()>=8 && Math.abs(plane.getY()+60)<.2,"parked shapes and seats "+f.id());
                if(index==1){
                    var saved=VehicleOwnership.get(p.server).save(new net.minecraft.nbt.CompoundTag());
                    check(VehicleOwnership.load(saved).entry(plane.getUUID()).filter(r->r.owner().equals(p.getUUID())).isPresent(),"owner NBT round trip");
                    BlockPos b=new BlockPos(48,-60,114);
                    level.setBlock(b,Blocks.BARREL.defaultBlockState(),3);
                    var barrel=(net.minecraft.world.level.block.entity.BarrelBlockEntity)level.getBlockEntity(b);
                    level.setBlock(b.below(),Blocks.ANVIL.defaultBlockState(),3);
                    plane.setHealth(.6f);
                    barrel.setItem(0,new ItemStack(Items.IRON_INGOT));
                    check(Airfield.service(p,b,barrel,plane) && plane.getHealth()>.7 && barrel.isEmpty(),"maintenance");
                    level.setBlock(b.below(),Blocks.BLAST_FURNACE.defaultBlockState(),3);
                    barrel.setItem(0,new ItemStack(Items.COAL));
                    check(Airfield.service(p,b,barrel,plane) && barrel.isEmpty(),"refuel");
                    level.setBlock(b.below(),Blocks.GOLD_BLOCK.defaultBlockState(),3);
                    barrel.setItem(0,new ItemStack(Items.APPLE,3));
                    check(Airfield.service(p,b,barrel,plane) && barrel.isEmpty(),"cargo");
                    level.setBlock(b,Blocks.AIR.defaultBlockState(),3);
                    level.setBlock(b.below(),Blocks.GRASS_BLOCK.defaultBlockState(),3);
                }
                check(p.startRiding(plane,true) && plane.getControllingPassenger()==p,"pilot "+f.id());
                int slot=plane.getContainerSize()-1;
                plane.setItem(slot,new ItemStack(ammo(f),2));
                plane.trigger(p);
                plane.trigger(p);
                check(plane.getItem(slot).getCount()==(f.armed()?1:2) && (plane.reload()>0)==f.armed(),"ammo and cooldown "+f.id());
                if(SHARD) {
                    var body=new AirCrew(plane);
                    check(body.roles().size()==f.seats() && body.roles().get(0).equals("pilot") && plane.getControllingPassenger()==p,"crew stations "+f.id());
                    int riders=1;
                    for(int i=1;i<f.seats();i++) {
                        var npc=net.minecraft.world.entity.EntityType.VILLAGER.create(level);
                        npc.moveTo(plane.position());
                        level.addFreshEntity(npc);
                        if(npc.startRiding(plane,true)) riders++;
                    }
                    Set<String> places=new HashSet<>();
                    plane.getPassengers().forEach(e2->{plane.positionRider(e2);places.add(e2.position().toString());});
                    check(riders==f.seats() && places.size()==f.seats(),"every seat occupied "+f.id());
                    for(var rider:List.copyOf(plane.getPassengers())) if(rider!=p) rider.discard();
                    var hold=body.hold();
                    if(hold!=null) hold.extractItem(0,64,false); // the maintenance check above may have loaded cargo here
                    var before=hold==null?ItemStack.EMPTY:hold.getStackInSlot(0).copy();
                    var left=hold==null?null:hold.insertItem(0,new ItemStack(Items.WHEAT,16),false);
                    var taken=hold==null?null:hold.extractItem(0,16,false);
                    check(left!=null && left.isEmpty() && taken.getCount()==16,"cargo hold "+f.id()+" slots="+(hold==null?0:hold.getSlots())+" before="+before+" left="+left+" taken="+taken);
                    var tag=new net.minecraft.nbt.CompoundTag();
                    plane.setItem(slot,new ItemStack(Items.COAL,7));
                    check(plane.save(tag),"save "+f.id());
                    var copy=(Aviation.Storch)net.minecraft.world.entity.EntityType.create(tag,level).orElseThrow();
                    check(copy.frame()==f && copy.getItem(slot).getCount()==7,"entity NBT round trip "+f.id());
                    var stranger=FakePlayerFactory.get(level,new GameProfile(UUID.fromString("00000000-0000-4000-8000-0000000f1156"),"HnaStranger"));
                    check(!Aviation.mayFly(stranger,plane),"stranger refused "+f.id());
                }
                p.stopRiding();
                plane.discard();
                plane=null;
            }
            return;
        }
        if (plane==null) return;
        var reg=VehicleOwnership.get(level.getServer());
        if (t==60) {
            check(reg.entry(plane.getUUID()).map(x->x.owner().equals(p.getUUID())).orElse(false),"registered to the assembling player");
            stranger=FakePlayerFactory.get(level,new GameProfile(UUID.fromString("00000000-0000-4000-8000-0000000f1156"),"HnaStranger"));
            stranger.moveTo(plane.getX()+1,plane.getY(),plane.getZ());
            check(plane.interact(stranger,InteractionHand.MAIN_HAND)==InteractionResult.FAIL && stranger.getVehicle()==null,"stranger refused the pilot seat");
            check(stranger.startRiding(plane,true) && plane.getControllingPassenger()==stranger,"stranger forced into pilot seat");
        }
        if (t==75) check(stranger.getVehicle()==null,"tick guard lifted stranger out of pilot seat");
        if (t==80) {
            var old=reg.entry(plane.getUUID()).get();
            reg.put(plane.getUUID(),new VehicleOwnership.Entry(old.kind(),old.owner(),new LinkedHashSet<>(List.of(stranger.getUUID())),old.vehicle(),old.registered()));
            check(plane.interact(stranger,InteractionHand.MAIN_HAND)!=InteractionResult.FAIL && stranger.getVehicle()==plane,"named driver admitted as pilot");
            stranger.stopRiding();
            reg.put(plane.getUUID(),old);
        }
        if (t==140) {
            check(plane.interact(stranger,InteractionHand.MAIN_HAND)!=InteractionResult.FAIL && stranger.getVehicle()==plane
                    && plane.getControllingPassenger()==p,"stranger admitted as passenger behind the owner");
            stranger.stopRiding();
            stranger.setShiftKeyDown(true);
            check(plane.interact(stranger,InteractionHand.MAIN_HAND)==InteractionResult.FAIL && p.getVehicle()==plane,"stranger cannot eject the pilot");
            stranger.setShiftKeyDown(false);
        }
        if (t==137) {
            p.connection.teleport(49,-60,50,0,0);
            check(p.startRiding(plane,true),"pilot mounted");
        }
        if (t>150 && t<348) plane.setEngineTarget(1);
        if (t%40==0) LOGGER.info("[flight] t={} pos={} power={} pitch={} pilot={}",t,plane.position(),plane.getEnginePower(),plane.getXRot(),plane.isVehicle());
        if (t==342) {
            check(plane.getZ()>62,"powered rollout");
            check(plane.getY()>-58,"airborne");
            check(plane.getYRot()<-5,"left bank turns left (yaw "+plane.getYRot()+")");
        }
    }
}
