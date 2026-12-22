package dev.zeorez.aviation;

import com.google.gson.Gson;
import dev.zeorez.historicalnationsarsenal.registry.HnaItems;
import net.minecraft.world.item.ItemStack;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public record Airframe(String id,float span,float length,float height,float body,float y,float nose,float pitch,
                       int seats,boolean fixed,boolean armed,boolean jet,
                       boolean seaplane,boolean amphibian,int engines,
                       List<String> crewRoles,List<float[]> muzzles,List<float[]> exhausts,
                       String gunSound,Map<String,float[]> pivots) {
    static final Map<String,Airframe> ALL;
    static {
        Map<String,Airframe> frames=new LinkedHashMap<>();
        try(var in=new InputStreamReader(Objects.requireNonNull(Airframe.class.getResourceAsStream("/airframes.json")),StandardCharsets.UTF_8)) {
            for(var f:new Gson().fromJson(in,Airframe[].class))
                if(frames.put(f.id,f)!=null) throw new IllegalStateException(f.id);
        } catch(IOException ex) {throw new UncheckedIOException(ex);}
        ALL=Collections.unmodifiableMap(frames);
    }
    public enum Role { PILOT, CREW, PASSENGER }
    public int engineCount() { return Math.max(1,engines); }
    public boolean retractable() { return !fixed && (!seaplane || amphibian); }
    public List<String> resolvedRoles() {
        if(crewRoles!=null && crewRoles.size()==seats) return List.copyOf(crewRoles);
        var list=new ArrayList<>(Collections.nCopies(seats,"passenger"));
        list.set(0,"pilot");
        if((armed || span>20) && list.size()>=2) list.set(1,"copilot");
        return Collections.unmodifiableList(list);
    }
    public Role role(int seat) {
        Objects.checkIndex(seat,seats);
        String r=resolvedRoles().get(seat);
        return seat==0 || "pilot".equals(r)?Role.PILOT:"passenger".equals(r)?Role.PASSENGER:Role.CREW;
    }
    public boolean validAmmo(ItemStack stack) {
        if(stack.isEmpty()) return false;
        if(id.startsWith("su_")) {
            var rifle=HnaItems.all().get("su_rifle_ammo");
            var post=HnaItems.all().get("su_service_ammo");
            return (rifle!=null && stack.is(rifle.get())) || (post!=null && stack.is(post.get()));
        }
        var de=HnaItems.all().get("de_rifle_ammo");
        return de!=null && stack.is(de.get());
    }
    int halfWidth(){return id.equals("de_fi156")?9:Math.max(9,(int)Math.ceil(span/2)+2);}
    int halfDepth(){return Math.max(7,(int)Math.ceil(length/2)+2);}
    int roof(){return Math.max(6,(int)Math.ceil(height)+2);}
}
