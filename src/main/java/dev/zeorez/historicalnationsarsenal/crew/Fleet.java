package dev.zeorez.historicalnationsarsenal.crew;

import net.minecraft.core.BlockPos;
import net.minecraft.nbt.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;
import java.util.*;

/** Logical server only. Identity and orders live here. Cargo always lives on the vehicle. */
public final class Fleet extends SavedData {
    public enum Mode { IDLE, BOARD, ROUTE, HOME, FISH, HAUL, UNLOAD, FOLLOW, WAIT, PAUSED }
    public enum Policy { PASS, LOAD, DROP, PORT, GROUND, AIRPORT }
    public record Member(UUID citizen, UUID entity, String name, int seat) {}
    public record Stop(BlockPos pos, BlockPos store, Policy policy) {}
    public static final class Trip {
        public UUID actor, vehicle, body, follow;
        public String dim="", name="", warning="";
        public Mode mode=Mode.IDLE, resume=Mode.IDLE;
        public boolean repeat, manual;
        public int fare;
        public int leg, delay=100, timer, runs, deliveries;
        public final int[] caught=new int[4];
        public final List<Stop> stops=new ArrayList<>();
        public final Map<Integer,Member> crew=new TreeMap<>();
        public final Deque<String> ledger=new ArrayDeque<>();
        transient int stalled;
        transient double previous=Double.MAX_VALUE;
        public boolean active(){return mode!=Mode.IDLE && mode!=Mode.PAUSED;}
        public boolean fishing(){return stops.size()>1 && stops.get(0).policy==Policy.PORT && stops.get(stops.size()-1).policy==Policy.GROUND;}
        public void record(int amount){
            if(ledger.size()>=12) ledger.removeFirst();
            ledger.addLast(UUID.randomUUID()+" "+amount);
        }
        CompoundTag save(){
            var t=new CompoundTag();
            t.putUUID("owner",actor); t.putUUID("vehicle",vehicle); t.putUUID("body",body);
            if(follow!=null)t.putUUID("follow",follow);
            t.putString("dim",dim); t.putString("name",name);
            t.putString("mode",mode.name()); t.putString("resume",resume.name());
            t.putBoolean("repeat",repeat);t.putBoolean("manual",manual);
            t.putInt("fare",fare);t.putInt("leg",leg);t.putInt("delay",delay);t.putInt("timer",timer);
            t.putInt("runs",runs);t.putInt("deliveries",deliveries);t.putIntArray("caught",caught);
            var list=new ListTag();
            for(Member m:crew.values()){
                var v=new CompoundTag();v.putUUID("citizen",m.citizen);v.putUUID("entity",m.entity);
                v.putInt("seat",m.seat);v.putString("name",m.name);list.add(v);
            }
            t.put("crew",list);
            list=new ListTag();
            for(Stop s:stops){
                var v=new CompoundTag();v.putLong("pos",s.pos.asLong());v.putString("policy",s.policy.name());
                if(s.store!=null)v.putLong("store",s.store.asLong());
                list.add(v);
            }
            t.put("stops",list);
            list=new ListTag();for(String line:ledger)list.add(StringTag.valueOf(line));t.put("ledger",list);
            return t;
        }
        static Trip read(CompoundTag t){
            Trip r=new Trip(); r.actor=t.getUUID("owner");r.vehicle=t.getUUID("vehicle");r.body=t.getUUID("body");
            if(t.hasUUID("follow"))r.follow=t.getUUID("follow");
            r.dim=t.getString("dim");r.name=t.getString("name");r.mode=Mode.valueOf(t.getString("mode"));
            r.resume=Mode.valueOf(t.getString("resume"));r.repeat=t.getBoolean("repeat");r.manual=t.getBoolean("manual");
            r.fare=t.getInt("fare");r.leg=t.getInt("leg");r.delay=t.getInt("delay");r.timer=t.getInt("timer");
            r.runs=t.getInt("runs");r.deliveries=t.getInt("deliveries");
            int[] counts=t.getIntArray("caught");System.arraycopy(counts,0,r.caught,0,Math.min(4,counts.length));
            for(Tag row:t.getList("crew",10)){
                var v=(CompoundTag)row;int seat=v.getInt("seat");
                r.crew.put(seat,new Member(v.getUUID("citizen"),v.getUUID("entity"),v.getString("name"),seat));
            }
            for(Tag row:t.getList("stops",10)){
                var v=(CompoundTag)row;
                r.stops.add(new Stop(BlockPos.of(v.getLong("pos")),v.contains("store")?BlockPos.of(v.getLong("store")):null,Policy.valueOf(v.getString("policy"))));
            }
            for(Tag row:t.getList("ledger",8))r.ledger.add(row.getAsString());
            return r;
        }
    }
    public final Map<UUID,Trip> trips=new LinkedHashMap<>();
    public final CompoundTag pressure=new CompoundTag();
    private final Map<UUID,UUID> duty=new HashMap<>();
    public static Fleet get(MinecraftServer s){
        return s.overworld().getDataStorage().computeIfAbsent(Fleet::load,Fleet::new,"hna_fleet");
    }
    public boolean assigned(UUID id){return duty.containsKey(id);}
    public boolean assign(Trip trip,Member m){
        if(duty.containsKey(m.citizen)||duty.containsKey(m.entity)||trip.crew.containsKey(m.seat))return false;
        duty.put(m.citizen,trip.vehicle);duty.put(m.entity,trip.vehicle);trip.crew.put(m.seat,m);setDirty();return true;
    }
    public void release(Trip t,int seat){
        Member m=t.crew.remove(seat);
        if(m!=null){duty.remove(m.citizen);duty.remove(m.entity);setDirty();}
    }
    public void remove(Trip t){
        for(int seat:List.copyOf(t.crew.keySet()))release(t,seat);
        trips.remove(t.vehicle);setDirty();
    }
    @Override public CompoundTag save(CompoundTag root){
        var list=new ListTag();for(Trip trip:trips.values())list.add(trip.save());
        root.put("trips",list);root.put("pressure",pressure.copy());return root;
    }
    public static Fleet load(CompoundTag root){
        var data=new Fleet();data.pressure.merge(root.getCompound("pressure"));
        for(Tag tag:root.getList("trips",10)){
            Trip r=Trip.read((CompoundTag)tag);
            if(data.trips.putIfAbsent(r.vehicle,r)!=null)continue;
            var members=List.copyOf(r.crew.values());r.crew.clear();
            for(Member m:members)if(!data.assign(r,m))r.mode=Mode.PAUSED;
        }
        return data;
    }
}
