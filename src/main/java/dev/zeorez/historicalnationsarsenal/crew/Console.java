package dev.zeorez.historicalnationsarsenal.crew;

import dev.zeorez.historicalnationsarsenal.network.HnaNetwork;
import dev.zeorez.historicalnationsarsenal.naval.NavalVessel;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.*;
import net.minecraft.world.phys.*;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.network.NetworkEvent;
import java.util.*;
import java.util.function.Supplier;
import static dev.zeorez.historicalnationsarsenal.crew.Fleet.*;

public final class Console {
    public record Input(String action,UUID vehicle,int index,String value) {
        public void encode(FriendlyByteBuf b){b.writeUtf(action,24).writeUUID(vehicle).writeInt(index);b.writeUtf(value,32);}
        public static Input decode(FriendlyByteBuf b){return new Input(b.readUtf(24),b.readUUID(),b.readInt(),b.readUtf(32));}
        public void handle(Supplier<NetworkEvent.Context> context){
            var ctx=context.get();var player=ctx.getSender();
            ctx.enqueueWork(()->{if(player!=null&&!player.isSpectator())process(player,this);});
            ctx.setPacketHandled(true);
        }
    }
    public record View(CompoundTag data){
        public void encode(FriendlyByteBuf b){b.writeNbt(data);}
        public static View decode(FriendlyByteBuf b){return new View(b.readNbt());}
        public void handle(Supplier<NetworkEvent.Context> context){
            context.get().enqueueWork(()->DistExecutor.unsafeRunWhenOn(Dist.CLIENT,()->()->{
                if(data!=null&&data.getBoolean("mapView"))RouteMapLayer.update(data);
                else CrewScreen.show(data);
            }));
            context.get().setPacketHandled(true);
        }
    }
    static Vehicle near(ServerPlayer p,UUID excluded){
        return p.serverLevel().getEntities(p,new AABB(p.blockPosition()).inflate(14)).stream()
            .map(Vehicle.Adapters::find).filter(Objects::nonNull).filter(v->!v.id().equals(excluded)&&v.within(p.position(),10))
            .min(Comparator.comparingDouble(v->v.body().distanceToSqr(p))).orElse(null);
    }
    private static void fail(ServerPlayer p,String reason){p.displayClientMessage(Component.translatable("hna.crew."+reason),true);}
    static void process(ServerPlayer p,Input a){
        var tag=p.getPersistentData();long time=p.server.overworld().getGameTime();
        if(tag.getLong("HnaCrewPacket")==time)return;
        tag.putLong("HnaCrewPacket",time);
        var data=Fleet.get(p.server);
        if(a.action.equals("map")||a.action.equals("mapselect")||a.action.equals("mapmark")){
            handleMap(p,data,a,tag);
            return;
        }
        boolean open=a.action.equals("open"),pinned=a.action.equals("pinned");
        UUID id=pinned&&tag.hasUUID("HnaSelected")?tag.getUUID("HnaSelected"):a.vehicle;
        var t=data.trips.get(id);
        Vehicle v=open?near(p,null):Dispatch.resolve(p.serverLevel(),t);
        if(v!=null){
            id=v.id();t=data.trips.get(id);
            if(!open&&!id.equals(a.vehicle)&&!pinned)return;
        }
        boolean manage=Dispatch.manager(p.server,id,p.getUUID());
        if(open&&v!=null&&manage){
            if(t==null){
                t=new Trip();t.actor=p.getUUID();t.vehicle=id;t.name=v.body().getName().getString();
                t.dim=p.level().dimension().location().toString();
                data.trips.put(id,t);
            }
            t.body=v.body().getUUID();tag.putUUID("HnaSelected",id);data.setDirty();
        }
        if(t==null||!t.dim.equals(p.level().dimension().location().toString())||(!manage&&
            (v==null||!v.within(p.position(),10)))){fail(p,"unavailable");return;}
        String error="";
        if(!open&&!pinned&&!a.action.equals("refresh")){
            if(a.action.equals("buy")){
                if(!Fares.buy(v,p,a.index))error="denied";
            }else if(!manage)error="denied";
            else error=change(p,data,t,v,a);
            data.setDirty();
        }
        var view=snapshot(p,t,v,manage,data);
        if(!error.isEmpty())view.putString("error",error);
        view.putBoolean("updateOnly",a.action.equals("refresh"));
        HnaNetwork.sendTo(p,new View(view));
    }
    static void handleMap(ServerPlayer p,Fleet data,Input a,CompoundTag tag){
        String dim=p.level().dimension().location().toString();
        if(a.action.equals("mapselect")){
            var tr=data.trips.get(a.vehicle);
            if(tr!=null&&tr.dim.equals(dim)&&Dispatch.manager(p.server,a.vehicle,p.getUUID()))
                tag.putUUID("HnaSelected",a.vehicle);
        }else if(a.action.equals("mapmark")){
            String note=mapMark(p,data,a,tag,dim);
            var view=mapSnapshot(p,data,tag);
            view.putString("note",note.isEmpty()?"map_added":note);view.putBoolean("noteOk",note.isEmpty());
            if(note.isEmpty())view.putString("notePolicy",Policy.values()[a.index].name());
            HnaNetwork.sendTo(p,new View(view));
            return;
        }
        HnaNetwork.sendTo(p,new View(mapSnapshot(p,data,tag)));
    }
    /** Adds a map stop. Returns "" or the lang suffix explaining the refusal, shown on the map card. */
    static String mapMark(ServerPlayer p,Fleet data,Input a,CompoundTag tag,String dim){
        UUID id=tag.hasUUID("HnaSelected")?tag.getUUID("HnaSelected"):a.vehicle;
        var t=data.trips.get(id);
        if(t==null||!t.dim.equals(dim)||!Dispatch.manager(p.server,id,p.getUUID()))return "denied";
        if(t.active()||t.mode==Mode.PAUSED)return "busy";
        if(t.stops.size()>=32)return "stops_full";
        if(a.index<0||a.index>=Policy.values().length)return "invalid";
        Policy pol=Policy.values()[a.index];
        if(pol!=Policy.PASS&&pol!=Policy.AIRPORT&&pol!=Policy.GROUND)return "storage";
        if(t.stops.stream().anyMatch(st->st.policy()==Policy.GROUND))return pol==Policy.GROUND?"ground_exists":"ground_last";
        String[] parts=a.value.split(",");
        if(parts.length!=2)return "invalid";
        int wx,wz;
        try{wx=Integer.parseInt(parts[0].trim());wz=Integer.parseInt(parts[1].trim());}
        catch(NumberFormatException ex){return "invalid";}
        var l=p.serverLevel();
        Vehicle v=Dispatch.resolve(l,t);
        boolean naval=v instanceof Sea;
        if(pol==Policy.GROUND&&(v==null||!(v instanceof Sea s)||!s.body().specId().equals("de_trawler")))return "ground_vessel";
        if(pol==Policy.GROUND&&(t.stops.isEmpty()||t.stops.get(0).policy()!=Policy.PORT))return "ground_port";
        BlockPos pos;
        if(l.hasChunkAt(new BlockPos(wx,0,wz))){
            pos=new BlockPos(wx,l.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,wx,wz),wz);
            if(!Personnel.permits(l,pos,p.getUUID(),false))return "denied";
            if(pol==Policy.GROUND&&!deep(l,pos))return "ground_shallow";
        }else{
            // Far map points are not loaded. Ships navigate by horizontal position only, so record the sea surface.
            // Water depth and protection are checked by the dispatcher when the vessel reaches loaded terrain there.
            if(!naval)return "map_unloaded";
            pos=new BlockPos(wx,l.getSeaLevel()-1,wz);
        }
        if(pol==Policy.GROUND&&t.stops.get(0).pos().getCenter().subtract(pos.getCenter()).horizontalDistance()<24)return "ground_near";
        if(!t.actor.equals(p.getUUID())){
            if(!t.crew.isEmpty())return "denied";
            t.actor=p.getUUID();
        }
        String conflict=stopConflict(t,pol,pos);
        if(!conflict.isEmpty())return conflict;
        t.stops.add(new Stop(pos,null,pol));
        data.setDirty();
        return "";
    }
    /**
     * A fishing route has exactly one fishing ground and it is the last stop, because expeditions fish at the final
     * stop. Position-only stops also may not be stacked on the previous stop.
     */
    static String stopConflict(Trip t,Policy pol,BlockPos pos){
        boolean hasGround=t.stops.stream().anyMatch(s->s.policy()==Policy.GROUND);
        if(hasGround)return pol==Policy.GROUND?"ground_exists":"ground_last";
        if(!t.stops.isEmpty()&&(pol==Policy.PASS||pol==Policy.GROUND||pol==Policy.AIRPORT)){
            var last=t.stops.get(t.stops.size()-1);
            if(last.pos().getCenter().subtract(pos.getCenter()).horizontalDistance()<4)return "stop_duplicate";
        }
        return "";
    }
    /** True when the column at pos holds at least the configured fishing depth of open water. */
    static boolean deep(net.minecraft.server.level.ServerLevel l,BlockPos pos){
        BlockPos at=pos;
        // Allow marking while flying or in a boat: look down through air to the water surface.
        for(int i=0;i<48&&!l.getFluidState(at).is(net.minecraft.tags.FluidTags.WATER)&&l.getBlockState(at).getCollisionShape(l,at).isEmpty();i++)at=at.below();
        int depth=0;
        while(depth<CrewConfig.DEPTH.get()&&l.getFluidState(at.below(depth)).is(net.minecraft.tags.FluidTags.WATER)
                &&l.getBlockState(at.below(depth)).getCollisionShape(l,at.below(depth)).isEmpty())depth++;
        return depth>=CrewConfig.DEPTH.get();
    }
    static CompoundTag mapSnapshot(ServerPlayer p,Fleet data,CompoundTag tag){
        CompoundTag out=new CompoundTag();
        out.putBoolean("mapView",true);
        String dim=p.level().dimension().location().toString();
        long now=p.level().getGameTime();
        if(tag.hasUUID("HnaSelected")){
            UUID sel=tag.getUUID("HnaSelected");
            var t=data.trips.get(sel);
            if(t!=null&&t.dim.equals(dim)&&Dispatch.manager(p.server,sel,p.getUUID())){
                out.putUUID("selected",sel);
                out.putString("selectedName",t.name);
                Vehicle sv=Dispatch.resolve(p.serverLevel(),t);
                out.putString("selectedKind",sv instanceof Sea ss?(ss.body().specId().equals("de_trawler")?"trawler":"sea"):sv==null?"":sv.aircraft()?"air":"road");
            }
        }
        ListTag routes=new ListTag();
        for(Trip t:data.trips.values()){
            if(!t.dim.equals(dim))continue;
            boolean manage=Dispatch.manager(p.server,t.vehicle,p.getUUID());
            Vehicle v=Dispatch.resolve(p.serverLevel(),t);
            if(!manage&&(t.stops.isEmpty()||!t.active()||(v!=null&&!v.hasPassengers())))continue;
            if(routes.size()>=64)break;
            CompoundTag r=new CompoundTag();
            r.putUUID("vehicle",t.vehicle);
            r.putString("name",t.name);
            r.putString("mode",t.mode.name());
            r.putBoolean("manage",manage);
            r.putInt("fare",t.fare);
            r.putString("currency",Fares.currency(p.server,dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership.get(p.server).entry(t.vehicle).orElse(null)));
            r.putInt("runs",t.runs);
            r.putInt("deliveries",t.deliveries);
            if(manage&&t.crew.containsKey(0))r.putString("operator",t.crew.get(0).name());
            if(v!=null){
                r.putLong("location",v.body().blockPosition().asLong());
                r.putInt("seats",v.roles().size());
                if(v instanceof Sea s){
                    r.putString("model",dev.zeorez.historicalnationsarsenal.naval.NavalRegistry.nameKey(s.body().specId()));
                    if(manage)r.putDouble("yield",Fishery.productivity(data,s.body()));
                }
                if(t.leg>=0&&t.leg<t.stops.size()&&v.speed()>.01)
                    r.putInt("eta",(int)Math.ceil(v.distance(t.stops.get(t.leg).pos().getCenter())/(20*v.speed())));
            }
            ListTag stops=new ListTag();
            for(Stop s:t.stops){
                CompoundTag sr=new CompoundTag();
                sr.putLong("pos",s.pos().asLong());
                sr.putString("policy",s.policy().name());
                if(manage&&s.policy()==Policy.GROUND)
                    sr.putInt("yield",(int)Math.round(100*Fishery.productivityAt(data,dim,s.pos(),now)));
                stops.add(sr);
            }
            r.put("stops",stops);
            routes.add(r);
        }
        out.put("routes",routes);
        return out;
    }
    static String change(ServerPlayer p,Fleet data,Trip t,Vehicle v,Input a){
        UUID actor=p.getUUID();
        if(a.action.equals("cancel")){
            if(t.active()&&v==null)return "unloaded";
            Dispatch.stop(t,v,false);return "";
        }
        if(a.action.equals("pause")&&t.active()){
            if(v==null)return "unloaded";
            Dispatch.stop(t,v,true);return "";
        }
        if(a.action.equals("home")&&t.active()&&!t.stops.isEmpty()&&v!=null&&t.actor.equals(actor)){
            if(v instanceof Sea sea)sea.body().net(0);
            if(t.fishing())Routes.home(t);else Routes.order(t,Mode.HOME,0);
            return "";
        }
        if(t.active())return "busy";
        if(a.action.equals("resume")&&t.mode==Mode.PAUSED){
            if(!Dispatch.capacity(data,t)||v==null||!t.actor.equals(actor))return "unavailable";
            t.mode=t.resume;t.stalled=0;t.warning="";return "";
        }
        if(t.mode==Mode.PAUSED)return "busy";
        if(!t.actor.equals(actor)){
            if(!t.crew.isEmpty()&&!a.action.equals("release"))return "denied";
            t.actor=actor;
        }
        switch(a.action){
            case "rename"->{if(!a.value.isBlank())t.name=net.minecraft.SharedConstants.filterText(a.value);}
            case "repeat"->t.repeat=!t.repeat;
            case "delay"->t.delay=t.delay>=1200?100:t.delay+100;
            case "fare"->{if(v==null||!v.hasPassengers()||!dev.zeorez.historicalnationsarsenal.compat.hnc.HncBridge.available())return "invalid";t.fare=t.fare>=50?0:t.fare+5;}
            case "undo"->{if(!t.stops.isEmpty())t.stops.remove(t.stops.size()-1);t.leg=0;}
            case "mark"->{
                if(t.stops.size()>=32||a.index<0||a.index>=Policy.values().length)return "invalid";
                Policy policy=Policy.values()[a.index];BlockPos store=null;
                if(t.stops.stream().anyMatch(st->st.policy()==Policy.GROUND))return policy==Policy.GROUND?"ground_exists":"ground_last";
                var pos=p.blockPosition();
                if(policy==Policy.LOAD||policy==Policy.DROP||policy==Policy.PORT){
                    if(!(p.pick(6,0,false) instanceof BlockHitResult hit)||hit.getType()!=HitResult.Type.BLOCK)return "storage";
                    store=hit.getBlockPos();
                    if(!Personnel.permits(p.serverLevel(),store,actor,true)||p.level().getBlockEntity(store)==null)return "storage";
                    if(v!=null&&v.body().getBoundingBox().inflate(5).contains(p.position()))pos=v.body().blockPosition();
                }
                if(!Personnel.permits(p.serverLevel(),pos,actor,false))return "denied";
                if(policy==Policy.GROUND){
                    if(!(v instanceof Sea s)||!s.body().specId().equals("de_trawler"))return "ground_vessel";
                    if(t.stops.isEmpty()||t.stops.get(0).policy()!=Policy.PORT)return "ground_port";
                    if(t.stops.get(0).pos().getCenter().subtract(pos.getCenter()).horizontalDistance()<24)return "ground_near";
                    if(!deep(p.serverLevel(),pos))return "ground_shallow";
                }
                String conflict=stopConflict(t,policy,pos);
                if(!conflict.isEmpty())return conflict;
                t.stops.add(new Stop(pos,store,policy));
            }
            case "release","assign","leave"->{
                if(v==null||v.speed()>.04||!v.within(p.position(),12))return "unavailable";
                if(a.action.equals("assign")){
                    if(!(p.level().getEntity(parseId(a.value)) instanceof Mob mob)||mob.distanceTo(p)>20||mob.isPassenger())return "unavailable";
                    var member=Personnel.lookup(v,mob,a.index,actor);
                    if(member==null||!data.assign(t,member))return "denied";
                    UniformIssue.crew(p,v,mob,a.index);
                }else for(Member m:List.copyOf(t.crew.values())){
                    if(a.action.equals("release")&&m.seat()!=a.index)continue;
                    if(p.serverLevel().getEntity(m.entity()) instanceof Mob mob)v.leave(mob,m.seat());
                    if(a.action.equals("release"))data.release(t,m.seat());
                }
            }
            case "start","board","home","manual","follow","move"->{
                if(v==null||!Dispatch.capacity(data,t))return "unavailable";
                t.manual=a.action.equals("manual");
                if(a.action.equals("board")){Routes.order(t,Mode.BOARD,0);return "";}
                if(!t.manual&&!t.crew.containsKey(0))return "needcrew";
                if(a.action.equals("follow")){
                    var lead=near(p,t.vehicle);
                    if(lead==null||!Dispatch.manager(p.server,lead.id(),actor))return "denied";
                    t.follow=lead.body().getUUID();Routes.order(t,Mode.FOLLOW,0);return "";
                }
                if(t.stops.isEmpty()||t.manual&&!t.fishing())return "invalid";
                if(t.fishing()&&(!(v instanceof Sea s)||!s.body().specId().equals("de_trawler")))return "invalid";
                if(a.action.equals("home"))Routes.order(t,Mode.HOME,0);
                else Routes.order(t,Mode.ROUTE,a.action.equals("move")?t.stops.size()-1:0);
            }
            default->{return "invalid";}
        }
        return "";
    }
    private static int parseId(String s){try{return Integer.parseInt(s);}catch(NumberFormatException e){return -1;}}
    static CompoundTag snapshot(ServerPlayer p,Trip t,Vehicle v,boolean manage,Fleet data){
        CompoundTag n=t.save();n.putBoolean("manage",manage);n.putString("error",t.warning);
        if(!manage){
            for(String key:List.of("crew","ledger","owner","follow","body","caught"))n.remove(key);
            for(Tag row:n.getList("stops",10))((CompoundTag)row).remove("store");
        }
        if(v==null){n.putString("error","unloaded");return n;}
        n.putBoolean("trawler",v instanceof Sea s&&s.body().specId().equals("de_trawler"));
        n.putBoolean("ship",v instanceof Sea);
        n.putBoolean("transit",v.hasPassengers());
        n.putString("currency",Fares.currency(p.server,dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership.get(p.server).entry(t.vehicle).orElse(null)));
        n.putInt("seats",v.roles().size());n.putInt("passengers",v.occupants());
        if(t.leg>=0&&t.leg<t.stops.size()&&v.speed()>.01){
            n.putInt("eta",(int)Math.ceil(v.distance(t.stops.get(t.leg).pos().getCenter())/(20*v.speed())));
        }
        if(!manage)return n;
        if(v instanceof Sea s)n.putString("model",dev.zeorez.historicalnationsarsenal.naval.NavalRegistry.nameKey(s.body().specId()));
        n.putDouble("fuel",v.fuel());n.putDouble("health",v.condition());
        if(v instanceof Sea s)n.putDouble("yield",Fishery.productivity(data,s.body()));
        n.putLong("location",v.body().blockPosition().asLong());
        ListTag roles=new ListTag();
        for(String role:v.roles())roles.add(StringTag.valueOf(role));n.put("roles",roles);
        ListTag people=new ListTag();
        for(Mob m:p.level().getEntitiesOfClass(Mob.class,p.getBoundingBox().inflate(20))){
            if(people.size()>=32)break;
            if(m.isPassenger()||data.assigned(m.getUUID())||!m.getPersistentData().hasUUID("HncCitizen"))continue;
            CompoundTag row=new CompoundTag();row.putInt("id",m.getId());row.putString("name",m.getName().getString());people.add(row);
        }
        n.put("people",people);
        for(Tag row:n.getList("crew",10)){
            var member=(CompoundTag)row;var e=p.serverLevel().getEntity(member.getUUID("entity"));
            if(e!=null){member.putInt("id",e.getId());member.putBoolean("aboard",v.aboard(e,member.getInt("seat")));}
        }
        var h=v.hold();
        if(h!=null){
            var list=new ListTag();int total=0;int[] fish=new int[4];
            for(int i=0;i<h.getSlots();i++){
                var st=h.getStackInSlot(i);
                if(st.isEmpty())continue;
                total++;int k=Fishery.species(st);if(k>=0)fish[k]+=st.getCount();
                if(list.size()<54){var item=new CompoundTag();item.putString("item",net.minecraftforge.registries.ForgeRegistries.ITEMS.getKey(st.getItem()).toString());
                    item.putInt("count",st.getCount());list.add(item);}
            }
            n.putInt("used",total);n.putInt("slots",h.getSlots());n.putIntArray("fish",fish);n.put("cargo",list);
        }
        return n;
    }
}
