package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge;
import dev.zeorez.historicalnationsarsenal.config.HnaConfig;
import dev.zeorez.historicalnationsarsenal.content.ContentRegistry;
import dev.zeorez.historicalnationsarsenal.registry.HistoricalItem;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import mcinterface1201.*;
import minecrafttransportsimulator.baseclasses.Point3D;
import minecrafttransportsimulator.entities.components.AEntityE_Interactable;
import minecrafttransportsimulator.entities.instances.*;
import minecrafttransportsimulator.jsondefs.JSONAnimatedObject;
import minecrafttransportsimulator.systems.ConfigSystem;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.sounds.*;
import net.minecraft.tags.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.*;
import net.minecraft.world.phys.*;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.common.util.BlockSnapshot;
import net.minecraftforge.event.*;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.items.*;
import java.util.*;

/**
 * What working vehicles do when they stand or drive with their equipment switched on (0.13.0), for the vehicles of
 * every nation that carry the equipment. The server decides everything and only real contents are used: fuel and
 * water come out of the vehicle's own tank, iron and medical kits out of its own storage, and tipped or lifted goods
 * are the very stacks that were in the bed. One job per vehicle and pulse keeps the cost flat.
 */
public final class VehicleServices {
    private VehicleServices() {}
    private static final int REACH=9, FIRE=12;
    /** German vehicles predate the role value in the catalogue. */
    private static final Map<String,String> GERMAN=Map.of("de_opel_blitz_ambulance","ambulance","de_lanz_bulldog","tractor");
    private static final Map<EntityVehicleF_Physics,State> states=new WeakHashMap<>();
    private static final Map<String,Optional<Tip>> tips=new HashMap<>();
    private static final class State { int raised,said; boolean lift,seen; }
    /** The bed's hinge height and position, and the end it tips towards. */
    private record Tip(double y,double z,int end) {}

    public static void install(){
        MinecraftForge.EVENT_BUS.addListener(VehicleServices::tick);
        MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent e)->states.clear());
    }

    public static String role(EntityVehicleF_Physics v){
        if(!Road.PACKS.contains(v.definition.packID))return "";
        String german=GERMAN.get(v.definition.systemName);
        return german!=null?german:ContentRegistry.catalog().get(v.definition.systemName).map(d->d.gameplay().getString("role","")).orElse("");
    }

    private static void tick(TickEvent.LevelTickEvent e){
        if(e.phase!=TickEvent.Phase.END||!(e.level instanceof ServerLevel level)||!HnaConfig.VEHICLE_SERVICES.get())return;
        List<EntityVehicleF_Physics> all=null;
        long now=level.getGameTime();
        for(var v:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class)){
            if(!v.isValid||v.outOfHealth)continue;
            String role=role(v);
            if(role.isEmpty()||!level.hasChunkAt(at(v.position)))continue;
            int phase=(int)Math.floorMod(now+v.uniqueUUID.hashCode(),20);
            switch(role){
                case "fuel","workshop","repair" -> {
                    if(phase%10!=0||!parked(v))continue;
                    if(all==null)all=new ArrayList<>(WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class));
                    if(role.equals("fuel"))refuel(level,v,all); else if(phase==0)repair(level,v,all);
                }
                case "ambulance" -> { if(phase==0&&now%40<20)treat(level,v); }
                case "fire" -> { if(phase==0)pump(level,v); }
                case "tipper","dumper" -> tip(level,v,now);
                case "roller" -> { if(now%2==0&&on(v,"roll")&&Math.abs(v.velocity)>.01)roll(level,v); }
                case "forklift" -> lift(level,v);
                default -> { if(phase%5==0)field(level,v); }
            }
        }
    }

    // ---- shared helpers -------------------------------------------------------------------------------------------
    static boolean on(EntityVehicleF_Physics v,String variable){return v.getOrCreateVariable(variable).isActive;}
    private static BlockPos at(Point3D p){return BlockPos.containing(p.x,p.y,p.z);}
    private static Vec3 vec(Point3D p){return new Vec3(p.x,p.y,p.z);}
    private static Vec3 world(EntityVehicleF_Physics v,double x,double y,double z){return vec(new Point3D(x,y,z).rotate(v.orientation).add(v.position));}
    private static State state(EntityVehicleF_Physics v){return states.computeIfAbsent(v,k->new State());}
    /** Standing with the handbrake on, or hooked to a vehicle that is. */
    static boolean parked(EntityVehicleF_Physics v){
        if(Math.abs(v.velocity)>.02)return false;
        return v.parkingBrakeVar.isActive||v.towedByConnection!=null&&v.towedByConnection.towingVehicle!=null
            &&v.towedByConnection.towingVehicle.parkingBrakeVar.isActive;
    }
    static PartInteractable part(EntityVehicleF_Physics v,boolean tank){
        for(Object o:v.allParts)if(o instanceof PartInteractable p&&p.isValid&&(tank?p.tank!=null:p.inventory!=null))return p;
        return null;
    }
    private static LivingEntity driver(EntityVehicleF_Physics v){
        for(Object o:v.allParts)if(o instanceof PartSeat s&&s.placementDefinition.isController&&s.rider!=null
            &&v.world instanceof WrapperWorld&&rider(s) instanceof LivingEntity l)return l;
        return null;
    }
    private static Entity rider(PartSeat s){
        var server=net.minecraftforge.server.ServerLifecycleHooks.getCurrentServer();
        if(server==null||s.rider==null)return null;
        for(ServerLevel l:server.getAllLevels()){var e=l.getEntity(s.rider.getID());if(e!=null)return e;}
        return null;
    }
    /** Who answers for the vehicle's work: the player at the wheel, or the player who sent the NPC crew. */
    private static UUID actor(ServerLevel level,EntityVehicleF_Physics v){
        if(driver(v) instanceof ServerPlayer p)return p.getUUID();
        var trip=Fleet.get(level.getServer()).trips.get(v.uniqueUUID);
        return trip==null?null:trip.actor;
    }
    private static boolean permits(ServerLevel level,BlockPos p,UUID actor,boolean storage){
        if(actor==null||!level.hasChunkAt(p)||!level.getWorldBorder().isWithinBounds(p))return false;
        var player=level.getServer().getPlayerList().getPlayer(actor);
        if(player!=null&&!level.mayInteract(player,p))return false;
        return HncBridge.available()?Personnel.permits(level,p,actor,storage):HncBridge.canAssemble(level,p,actor);
    }
    /** Two vehicles share services when either side's owner may use the other's vehicle, or one has no owner at all. */
    private static boolean partners(ServerLevel level,EntityVehicleF_Physics a,EntityVehicleF_Physics b){
        var data=VehicleOwnership.get(level.getServer());
        var x=data.entry(a.uniqueUUID);var y=data.entry(b.uniqueUUID);
        if(x.isEmpty()||y.isEmpty()||x.get().owner().equals(y.get().owner()))return true;
        return VehicleOwnership.canUse(level.getServer(),x.get(),y.get().owner())||VehicleOwnership.canUse(level.getServer(),y.get(),x.get().owner())
            ||driver(b)!=null&&VehicleOwnership.canUse(level.getServer(),x.get(),driver(b).getUUID());
    }
    private static boolean near(EntityVehicleF_Physics a,EntityVehicleF_Physics b){
        return a!=b&&b.isValid&&Math.abs(b.velocity)<.02&&vec(a.position).distanceToSqr(vec(b.position))<REACH*REACH;
    }
    private static void say(ServerLevel level,EntityVehicleF_Physics v,String key,Object... args){
        var s=state(v);int now=(int)level.getGameTime();
        if(now-s.said<30&&now>=s.said)return;
        s.said=now;
        for(var p:level.players())if(p.distanceToSqr(vec(v.position))<REACH*REACH)
            p.displayClientMessage(Component.translatable("hna.service."+key,args).withStyle(ChatFormatting.AQUA),true);
    }
    private static Component name(EntityVehicleF_Physics v){
        return ContentRegistry.catalog().get(v.definition.systemName).<Component>map(d->Component.literal(d.historicalName())).orElse(Component.literal(v.definition.systemName));
    }

    // ---- fuel -----------------------------------------------------------------------------------------------------
    private static void refuel(ServerLevel level,EntityVehicleF_Physics v,List<EntityVehicleF_Physics> all){
        var barrel=part(v,true);
        if(barrel==null||barrel.tank.getFluidLevel()<=0)return;
        for(var o:all){
            if(!near(v,o)||o.outOfHealth||o.engines.isEmpty()||!partners(level,v,o))continue;
            if(!accepts(o,barrel.tank.getFluid()))continue;
            double n=pour(barrel.tank,o.fuelTank,500);
            if(n<=0)continue;
            if(level.getGameTime()%40<20)level.playSound(null,at(o.position),SoundEvents.BUCKET_FILL,SoundSource.BLOCKS,.35f,.8f);
            say(level,v,"refuel",name(o),(int)(100*o.fuelTank.getFluidLevel()/o.fuelTank.getMaxLevel()));
            return;
        }
    }
    private static boolean accepts(EntityVehicleF_Physics v,String fluid){
        for(Object o:v.engines)if(o instanceof PartEngine e){
            var fuels=ConfigSystem.settings.fuel.fuels.get(e.definition.engine.fuelType);
            if(fuels==null||!fuels.containsKey(fluid))return false;
        }
        return true;
    }
    /** Moves real fluid: what leaves one tank is exactly what enters the other. */
    static double pour(EntityFluidTank from,EntityFluidTank to,double most){
        String fluid=from.getFluid(),mod=from.getFluidMod();
        double n=Math.min(to.fill(fluid,mod,most,false),from.drain(fluid,mod,most,false));
        if(n<=0)return 0;
        n=from.drain(fluid,mod,n,true);
        return to.fill(fluid,mod,n,true);
    }

    // ---- workshop -------------------------------------------------------------------------------------------------
    private static void repair(ServerLevel level,EntityVehicleF_Physics v,List<EntityVehicleF_Physics> all){
        var store=part(v,false);
        if(store==null)return;
        for(var o:all){
            if(!near(v,o)||!partners(level,v,o))continue;
            AEntityE_Interactable<?> hurt=o.damageVar.currentValue>0?o:null;
            if(hurt==null)for(Object p:o.allParts)if(p instanceof APart a&&a.damageVar.currentValue>0){hurt=a;break;}
            if(hurt==null)continue;
            var hold=TruckHold.of(store.inventory);
            if(hold==null||!take(hold,Items.IRON_INGOT)){say(level,v,"repair.empty",name(o));return;}
            hurt.damageVar.setTo(Math.max(0,hurt.damageVar.currentValue-10),true);
            level.playSound(null,at(o.position),SoundEvents.ANVIL_USE,SoundSource.BLOCKS,.3f,1.25f);
            var c=vec(o.position);
            level.sendParticles(ParticleTypes.CRIT,c.x,c.y+1,c.z,6,.5,.3,.5,.1);
            double full=Math.max(1,hurt.definition.general.health);
            say(level,v,"repair",name(o),(int)(100-100*hurt.damageVar.currentValue/full));
            return;
        }
    }
    private static boolean take(IItemHandler hold,net.minecraft.world.item.Item item){
        for(int i=0;i<hold.getSlots();i++)if(hold.getStackInSlot(i).is(item))return !hold.extractItem(i,1,false).isEmpty();
        return false;
    }

    // ---- ambulance ------------------------------------------------------------------------------------------------
    private static void treat(ServerLevel level,EntityVehicleF_Physics v){
        for(Object o:v.allParts){
            if(!(o instanceof PartSeat s)||s.placementDefinition.isController||s.rider==null)continue;
            if(!(rider(s) instanceof LivingEntity patient)||!patient.isAlive()||patient.getHealth()>=patient.getMaxHealth())continue;
            var store=part(v,false);
            var hold=store==null?null:TruckHold.of(store.inventory);
            if(hold==null)return;
            for(int i=0;i<hold.getSlots();i++){
                ItemStack kit=hold.getStackInSlot(i);
                if(!(kit.getItem() instanceof HistoricalItem h)||!"medical_kit".equals(h.definition().gameplay().getString("function","")))continue;
                ItemStack used=hold.extractItem(i,1,false);
                if(used.isEmpty())continue;
                if(!used.hurt(1,level.random,null))hold.insertItem(i,used,false);
                patient.heal(4);
                level.playSound(null,patient.blockPosition(),SoundEvents.WOOL_PLACE,SoundSource.NEUTRAL,.6f,1.2f);
                level.sendParticles(ParticleTypes.HEART,patient.getX(),patient.getEyeY()+.3,patient.getZ(),2,.2,.1,.2,0);
                say(level,v,"treat",patient.getDisplayName());
                return;
            }
            say(level,v,"treat.empty");
            return;
        }
    }

    // ---- fire engine ----------------------------------------------------------------------------------------------
    private static void pump(ServerLevel level,EntityVehicleF_Physics v){
        boolean crewed=driver(v) instanceof Mob;
        if(!crewed&&!on(v,"pump"))return;
        var centre=at(v.position);
        if(!level.hasChunksAt(centre.offset(-FIRE,0,-FIRE),centre.offset(FIRE,0,FIRE)))return;
        List<BlockPos> fires=new ArrayList<>();
        for(BlockPos p:BlockPos.betweenClosed(centre.offset(-FIRE,-4,-FIRE),centre.offset(FIRE,10,FIRE)))
            if(level.getBlockState(p).is(BlockTags.FIRE))fires.add(p.immutable());
        var burning=level.getEntitiesOfClass(LivingEntity.class,new AABB(centre).inflate(FIRE,6,FIRE),l->l.isOnFire()&&!l.fireImmune());
        boolean needed=!fires.isEmpty()||!burning.isEmpty();
        if(crewed&&on(v,"pump")!=needed&&v.definition.packID.equals("hna_gb"))v.getOrCreateVariable("pump").setActive(needed,true);
        var barrel=part(v,true);
        var tank=barrel==null?null:barrel.tank;
        BlockPos open=needed&&tank!=null&&tank.getFluidLevel()>=100?null:openWater(level,v);
        if(!needed){
            // nothing burns: the pump draws the tank full from open water
            if(tank!=null&&open!=null&&Math.abs(v.velocity)<.02&&(tank.getFluidLevel()==0||tank.getFluid().equals("water"))
                    &&tank.fill("water","minecraft",1000,false)>0){
                tank.fill("water","minecraft",1000,true);
                say(level,v,"draw",(int)(100*tank.getFluidLevel()/tank.getMaxLevel()));
            }
            return;
        }
        fires.sort(Comparator.comparingDouble(p->p.distSqr(centre)));
        Vec3 nozzle=world(v,0,2.1,.6);
        int jobs=0;
        for(var l:burning){
            if(jobs>=6||!spend(tank,open))break;
            l.clearFire();jet(level,nozzle,l.position().add(0,.8,0));jobs++;
        }
        for(var p:fires){
            if(jobs>=6||!spend(tank,open))break;
            level.removeBlock(p,false);level.levelEvent(1009,p,0);jet(level,nozzle,p.getCenter());jobs++;
        }
        if(jobs==0)say(level,v,"pump.empty"); else say(level,v,"pump",fires.size()+burning.size()-jobs);
    }
    private static boolean spend(EntityFluidTank tank,BlockPos open){
        if(tank!=null&&tank.getFluid().equals("water")&&tank.getFluidLevel()>=100)return tank.drain(100,true)>=100;
        return open!=null;
    }
    /** A pond, river or sea within suction range: two neighbouring source blocks, so the draught never runs it dry. */
    private static BlockPos openWater(ServerLevel level,EntityVehicleF_Physics v){
        var c=at(v.position);
        for(BlockPos p:BlockPos.betweenClosed(c.offset(-5,-4,-5),c.offset(5,1,5))){
            if(!level.getFluidState(p).isSource()||!level.getFluidState(p).is(FluidTags.WATER))continue;
            for(Direction d:Direction.Plane.HORIZONTAL)if(level.getFluidState(p.relative(d)).isSource()&&level.getFluidState(p.relative(d)).is(FluidTags.WATER))return p.immutable();
        }
        return null;
    }
    private static void jet(ServerLevel level,Vec3 a,Vec3 b){
        double lift=.12*a.distanceTo(b);
        for(int i=1;i<=10;i++){
            double t=i/10.;var p=a.lerp(b,t).add(0,lift*4*t*(1-t),0);
            level.sendParticles(ParticleTypes.SPLASH,p.x,p.y,p.z,3,.08,.08,.08,0);
        }
        level.sendParticles(ParticleTypes.CLOUD,b.x,b.y,b.z,4,.25,.2,.25,.01);
    }

    // ---- tipping bodies -------------------------------------------------------------------------------------------
    private static Optional<Tip> tip(EntityVehicleF_Physics v){
        return tips.computeIfAbsent(v.definition.systemName,k->{
            for(Object o:v.definition.rendering.animatedObjects)if(o instanceof JSONAnimatedObject a&&a.animations!=null)for(var m:a.animations)
                if("tip".equals(m.variable))return Optional.of(new Tip(m.centerPoint.y,m.centerPoint.z,m.axis.x>0?1:-1));
            return Optional.empty();
        });
    }
    private static void tip(ServerLevel level,EntityVehicleF_Physics v,long now){
        if(!on(v,"tip")){if(!states.isEmpty()&&states.get(v)!=null)states.get(v).raised=0;return;}
        var s=state(v);
        if(++s.raised<36||now%5!=0||Math.abs(v.velocity)>.12)return;
        var bed=part(v,false);var axis=tip(v).orElse(null);
        if(bed==null||axis==null)return;
        var hold=TruckHold.of(bed.inventory);
        if(hold==null)return;
        for(int i=0;i<hold.getSlots();i++){
            if(hold.getStackInSlot(i).isEmpty())continue;
            Vec3 out=world(v,0,axis.y*.55,axis.z+axis.end*.75);
            UUID who=actor(level,v);
            for(BlockPos p:new BlockPos[]{BlockPos.containing(out),BlockPos.containing(out).below()}){
                var box=container(level,p);
                if(box==null||!permits(level,p,who,true))continue;
                int moved=Cargo.move(hold,box,x->true);
                if(moved>0){level.getBlockEntity(p).setChanged();rattle(level,out);say(level,v,"tip",moved);return;}
                if(moved<0){say(level,v,"tip.full");return;}
            }
            ItemStack load=hold.extractItem(i,64,false);
            if(load.isEmpty())continue;
            var item=new ItemEntity(level,out.x,out.y,out.z,load,0,-.05,0);
            item.setPickUpDelay(20);
            if(!level.addFreshEntity(item))hold.insertItem(i,load,false);
            rattle(level,out);say(level,v,"tip",load.getCount());
            return;
        }
    }
    private static void rattle(ServerLevel level,Vec3 p){
        level.playSound(null,BlockPos.containing(p),SoundEvents.GRAVEL_FALL,SoundSource.BLOCKS,.8f,.8f);
        level.sendParticles(ParticleTypes.POOF,p.x,p.y,p.z,3,.3,.1,.3,.01);
    }
    private static IItemHandler container(ServerLevel level,BlockPos p){
        if(!level.hasChunkAt(p))return null;
        var be=level.getBlockEntity(p);
        if(be==null||be instanceof net.minecraft.world.level.block.entity.BaseContainerBlockEntity c&&c.saveWithoutMetadata().contains("Lock"))return null;
        return be.getCapability(ForgeCapabilities.ITEM_HANDLER,Direction.UP).resolve().orElse(null);
    }

    // ---- road roller ----------------------------------------------------------------------------------------------
    private static void roll(ServerLevel level,EntityVehicleF_Physics v){
        UUID who=actor(level,v);
        var player=who==null?null:level.getServer().getPlayerList().getPlayer(who);
        Set<BlockPos> done=new HashSet<>();
        for(double z:new double[]{1.36,-1.1})for(double x:new double[]{-.8,-.3,.3,.8}){
            BlockPos p=BlockPos.containing(world(v,x,-.4,z));
            if(!done.add(p))continue;
            var old=level.getBlockState(p);
            if(!old.is(Blocks.GRASS_BLOCK)&&!old.is(Blocks.DIRT)&&!old.is(Blocks.COARSE_DIRT)&&!old.is(Blocks.ROOTED_DIRT))continue;
            var over=level.getBlockState(p.above());
            boolean plant=!over.isAir()&&over.canBeReplaced()&&over.getFluidState().isEmpty();
            if(!over.isAir()&&!plant||!permits(level,p,who,false))continue;
            var snapshot=BlockSnapshot.create(level.dimension(),level,p);
            if(plant&&MinecraftForge.EVENT_BUS.post(new net.minecraftforge.event.level.BlockEvent.BreakEvent(level,p.above(),over,
                    player!=null?player:net.minecraftforge.common.util.FakePlayerFactory.getMinecraft(level))))continue;
            if(plant)level.removeBlock(p.above(),false);
            level.setBlock(p,Blocks.DIRT_PATH.defaultBlockState(),3);
            if(ForgeEventFactory.onBlockPlace(player,snapshot,Direction.UP)){snapshot.restore(true,false);continue;}
            level.playSound(null,p,SoundEvents.GRAVEL_STEP,SoundSource.BLOCKS,.5f,.7f);
        }
    }

    // ---- forklift -------------------------------------------------------------------------------------------------
    /** Raising the forks at a store takes its goods onto the pallet; lowering them at a store or vehicle bed sets them down. */
    private static void lift(ServerLevel level,EntityVehicleF_Physics v){
        boolean up=on(v,"lift");var s=state(v);
        if(!s.seen){s.seen=true;s.lift=up;return;}
        if(up==s.lift)return;
        s.lift=up;
        var pallet=part(v,false);
        if(pallet==null)return;
        var load=TruckHold.of(pallet.inventory);
        UUID who=actor(level,v);
        if(load==null||who==null)return;
        IItemHandler other=null;BlockPos found=null;
        for(double reach:new double[]{.7,1.2,1.7}){
            for(double y:new double[]{.4,1.4,2.4}){
                BlockPos p=BlockPos.containing(world(v,0,y,pallet.placementDefinition.pos.z+reach));
                var box=container(level,p);
                if(box!=null&&permits(level,p,who,true)){other=box;found=p;break;}
            }
            if(other!=null)break;
        }
        if(other==null)for(var o:WrapperWorld.getWrapperFor(level).getEntitiesOfType(EntityVehicleF_Physics.class)){
            if(!near(v,o)||o.lockedVar.isActive||!partners(level,v,o))continue;
            var bed=part(o,false);
            if(bed==null||vec(bed.position).distanceTo(world(v,0,1,pallet.placementDefinition.pos.z+1.2))>3.2)continue;
            other=TruckHold.of(bed.inventory);if(other!=null)break;
        }
        if(other==null)return;
        int total=0;
        for(int i=0;i<pallet.inventory.getSize();i++){
            int n=up?Cargo.move(other,load,x->true):Cargo.move(load,other,x->true);
            if(n<=0)break;
            total+=n;
        }
        if(found!=null&&total>0)level.getBlockEntity(found).setChanged();
        if(total>0){
            level.playSound(null,at(v.position),SoundEvents.WOOD_PLACE,SoundSource.BLOCKS,.8f,.7f);
            say(level,v,up?"lift.up":"lift.down",total);
        }
    }

    // ---- field work -----------------------------------------------------------------------------------------------
    /** A hired tractor driver lowers the implement on workable ground and raises it at the headland. */
    private static void field(ServerLevel level,EntityVehicleF_Physics v){
        if(!(driver(v) instanceof Mob))return;
        for(Object o:v.allParts)if(o instanceof PartEffector tool&&tool.placementDefinition.activeAnimations!=null){
            var p=at(tool.position);boolean soil=false;
            for(int y=1;y>=-2&&!soil;y--){
                var b=level.getBlockState(p.above(y));
                soil=b.getBlock() instanceof CropBlock||b.is(Blocks.FARMLAND)||tool.definition.effector.type.name().equals("PLOW")&&b.is(BlockTags.DIRT);
            }
            boolean want=soil&&Math.abs(v.velocity)>.02;
            if(on(v,"implement_down")!=want)v.getOrCreateVariable("implement_down").setActive(want,true);
            return;
        }
    }
    /** Starts an engine from the server. Watching clients turn the key too, so they hear, see and move the vehicle as if a player had started it. */
    public static void start(minecrafttransportsimulator.entities.instances.PartEngine e){
        e.autoStartEngine();
        if(e.magnetoVar.isActive)minecrafttransportsimulator.mcinterface.InterfaceManager.packetInterface.sendToAllClients(
            new minecrafttransportsimulator.packets.instances.PacketPartEngine(e,minecrafttransportsimulator.packets.instances.PacketPartEngine.Signal.AS_ON));
    }
}
