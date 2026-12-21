package dev.zeorez.historicalnationsarsenal.navaltest;

import java.io.IOException;
import java.nio.ByteBuffer;
import net.minecraft.client.Minecraft;
import org.lwjgl.opengl.GL11;

/** Test only. Read exclusively the game's own framebuffer, never other windows or microphone. */
final class GameplayCapture {
    private static Process encoder;
    private static ByteBuffer pixels;
    private static byte[] bytes;
    private static int frame;
    static void frame(Minecraft mc,String scene,int age) {
        try {
            var rt=mc.getMainRenderTarget();
            if(encoder==null) {
                encoder=new ProcessBuilder("ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgba","-s",
                    rt.width+"x"+rt.height,"-r","20","-i","pipe:0","-vf","vflip","-pix_fmt","yuv420p","-c:v","libx264",
                    "-preset","veryfast","-crf","16","naval-raw.mp4").redirectError(ProcessBuilder.Redirect.INHERIT).start();
                pixels=org.lwjgl.BufferUtils.createByteBuffer(rt.width*rt.height*4);
                bytes=new byte[pixels.capacity()];
            }
            if(age==1) NavalTest.log("capture audioBytes {}",new java.io.File("naval-audio.wav").length());
            if(age==1) NavalTest.log("capture {} frame {} time {}",scene,frame,System.currentTimeMillis());
            rt.bindRead();
            GL11.glGetTexImage(GL11.GL_TEXTURE_2D,0,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,pixels);
            rt.unbindRead();
            pixels.get(0,bytes);
            encoder.getOutputStream().write(bytes);
            frame++;
        } catch(IOException e) { throw new IllegalStateException(e); }
    }
    static void close() {
        if(encoder==null) return;
        try { encoder.getOutputStream().close(); encoder.waitFor(15,java.util.concurrent.TimeUnit.SECONDS); }
        catch(Exception e) { throw new IllegalStateException(e); }
        NavalTest.log("capture done frame {} time {}",frame,System.currentTimeMillis());
    }
}
