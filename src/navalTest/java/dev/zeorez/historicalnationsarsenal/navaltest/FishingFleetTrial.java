package dev.zeorez.historicalnationsarsenal.navaltest;

import dev.zeorez.historicalnationsarsenal.crew.*;
import dev.zeorez.historicalnationsarsenal.naval.*;
import dev.zeorez.historicalnationsarsenal.vehicle.VehicleOwnership;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.*;
import net.minecraft.world.Container;
import net.minecraft.world.item.*;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import java.util.*;
import static dev.zeorez.historicalnationsarsenal.navaltest.NavalTest.*;

/** Six Soviet fishing vessels with NPC captains, fishermen and engineers work six grounds at once and repeat the trip. */
final class FishingFleetTrial {
    static final String[] SHIPS={"su_trawler_rt","su_seiner","su_motobot","su_trawler_rt","su_seiner","su_motobot"};
    static final List<Fleet.Trip> trips=new ArrayList<>();
    static final List<NavalVessel> ships=new ArrayList<>();
    static double worst,sum;static int samples;
    static boolean finished,shot;static final Set<Integer> netted=new HashSet<>();
    static int laneX(int i){return -40+i*16;}
    static BlockPos dock(int i){return new BlockPos(laneX(i)+(SHIPS[i].equals("su_motobot")?2:3),60,0);}

    static void server(ServerPlayer p,ServerLevel l)throws Exception{
        if(finished)return;
        if(t==31){
            p.setGameMode(net.minecraft.world.level.GameType.CREATIVE);p.getAbilities().flying=true;p.onUpdateAbilities();
            p.connection.teleport(0,72,-14,0,30);l.setDayTime(2000);
            for(int x=-52;x<=52;x++)for(int z=-18;z<=56;z++)for(int y=50;y<60;y++)
                l.setBlock(new BlockPos(x,y,z),(y==50||Math.abs(x)==52||z==-18||z==56?Blocks.STONE:Blocks.WATER).defaultBlockState(),18);
        }
        if(t==60){
            var data=Fleet.get(p.server);
            for(int i=0;i<SHIPS.length;i++){
                var spec=HullSpec.get(SHIPS[i]);
                for(int z=-4;z<5;z++)l.setBlock(dock(i).offset(0,0,z),Blocks.OAK_PLANKS.defaultBlockState(),3);
                l.setBlock(dock(i),Blocks.BARREL.defaultBlockState(),3);
                var v=NavalRegistry.VESSEL.get().create(l);v.setup(spec,0);v.setPos(laneX(i)+.5,59.89,.5);l.addFreshEntity(v);v.setFuelForAdmin(8000);
                VehicleOwnership.get(p.server).registerPlaced(v.getUUID(),p.getUUID(),"naval:"+spec.id(),l.getGameTime());
                var trip=new Fleet.Trip();trip.actor=p.getUUID();trip.body=trip.vehicle=v.getUUID();trip.name="Murmansk "+(i+1);trip.dim=l.dimension().location().toString();trip.repeat=true;
                trip.stops.add(new Fleet.Stop(new BlockPos(laneX(i),60,0),dock(i),Fleet.Policy.PORT));
                trip.stops.add(new Fleet.Stop(new BlockPos(laneX(i),60,34),null,Fleet.Policy.GROUND));
                data.trips.put(trip.vehicle,trip);ships.add(v);trips.add(trip);
                CrewTrial.trip=trip;
                var roles=Vehicle.Adapters.find(v).roles();
                int engineer=roles.indexOf("engineer");
                check(engineer>0,spec.id()+" offers an engineer post",roles);
                CrewTrial.seed(p,l,data,0,v.position().add(.4,1,0));CrewTrial.seed(p,l,data,1,v.position().add(.6,1,-1));
                if(engineer>1)CrewTrial.seedAt(p,l,data,engineer,v.position().add(.2,1,-.6));
                trip.mode=Fleet.Mode.BOARD;data.setDirty();
            }
        }
        if(t<61)return;
        for(int i=0;i<trips.size();i++){
            var trip=trips.get(i);
            if(trip.mode==Fleet.Mode.IDLE&&trip.runs==0&&ships.get(i).getPassengers().size()==trip.crew.size()){trip.mode=Fleet.Mode.ROUTE;trip.leg=0;}
            if(ships.get(i).net()>.8)netted.add(i);
        }
        if(t>300){double ms=p.server.getAverageTickTime();worst=Math.max(worst,ms);sum+=ms;samples++;}
        if(t%200==0)for(int i=0;i<trips.size();i++)log("FLEET {} {} {} {} runs {} net {} catch {} crew {}/{} at {}",t,SHIPS[i],trips.get(i).mode,trips.get(i).warning,trips.get(i).runs,ships.get(i).net(),Arrays.toString(trips.get(i).caught),ships.get(i).getPassengers().size(),trips.get(i).crew.size(),ships.get(i).position());
        boolean all=trips.stream().allMatch(x->x.runs>=2);
        if(all||t>4200){
            for(int i=0;i<trips.size();i++){
                String id=SHIPS[i]+" #"+(i+1);int landed=0,hold=0;boolean vanilla=true;
                var barrel=(Container)l.getBlockEntity(dock(i));
                for(int k=0;k<barrel.getContainerSize();k++){var s=barrel.getItem(k);if(!s.isEmpty()){landed+=s.getCount();vanilla&=s.is(Items.COD)||s.is(Items.SALMON)||s.is(Items.TROPICAL_FISH)||s.is(Items.PUFFERFISH);}}
                for(int k=0;k<ships.get(i).cargo().getContainerSize();k++)hold+=ships.get(i).cargo().getItem(k).getCount();
                int caught=Arrays.stream(trips.get(i).caught).sum();
                check(trips.get(i).runs>=2,id+" repeats the expedition",trips.get(i).runs,trips.get(i).mode,trips.get(i).warning);
                check(netted.contains(i)&&landed>0&&vanilla&&landed+hold==caught,id+" lands every caught vanilla fish",landed,hold,caught);
                check(ships.get(i).engineerAboard()&&ships.get(i).fuel()<8000,id+" engineer on watch, fuel burned",ships.get(i).fuel());
            }
            log("FLEET BENCH ships {} npcs {} mspt mean {} worst {} ticks {}",ships.size(),trips.stream().mapToInt(x->x.crew.size()).sum(),String.format("%.2f",sum/samples),String.format("%.2f",worst),t);
            log("CREW FINISHED {} failures",fails);finished=true;
        }
    }
    static void client(Minecraft mc){
        if(finished){mc.stop();return;}
        mc.options.hideGui=true;
        if(!shot&&netted.size()>=5){shot=true;NavalTestClient.shot("fishing_fleet");log("fps {}",mc.getFps());}
    }
}
