package dev.zeorez.aviation;

import com.google.gson.Gson;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public record Airframe(String id,float span,float length,float height,float body,float y,float nose,float pitch,
                       int seats,boolean fixed,boolean armed,boolean jet,Map<String,float[]> pivots) {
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
    public Role role(int seat) {
        Objects.checkIndex(seat,seats);
        return seat==0?Role.PILOT:armed || (seat==1 && span>20)?Role.CREW:Role.PASSENGER;
    }
    int halfWidth(){return id.equals("de_fi156")?9:Math.max(9,(int)Math.ceil(span/2)+2);}
    int halfDepth(){return Math.max(7,(int)Math.ceil(length/2)+2);}
    int roof(){return Math.max(6,(int)Math.ceil(height)+2);}
}
