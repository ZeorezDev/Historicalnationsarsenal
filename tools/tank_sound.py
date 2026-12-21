"""Original mono effect. Synthesize only the new event so the existing sound library stays byte-identical."""
import json
from pathlib import Path
import numpy as np
import soundfile as sf

assets=Path(__file__).resolve().parents[1]/'src/main/resources/assets/historical_nations_arsenal'
rate=44100
t=np.arange(2*rate)/rate
rng=np.random.default_rng(812)
noise=rng.normal(size=len(t))
def rumble(width):
    return np.convolve(noise,np.ones(width)/np.sqrt(width),'same')
y=(.7*noise*np.exp(-65*t)+1.3*rumble(33)*np.exp(-14*t)
   +1.1*np.sin(2*np.pi*(44*t+2*(1-np.exp(-48*t))))*np.exp(-6*t)
   +.55*rumble(146)*np.exp(-3.6*t))
y+=.19*np.roll(y,5550)+.1*np.roll(y,9220)
y=np.tanh(.73*y)*np.minimum(1,t*2200)*np.minimum(1,(2-t)*50)*.94
sf.write(assets/'sounds/shot/tank.ogg',y,rate,format='OGG',subtype='VORBIS')
p=assets/'sounds.json'
events=json.loads(p.read_text())
events['shot.tank']=dict(subtitle='subtitles.historical_nations_arsenal.shot.tank',sounds=['historical_nations_arsenal:shot/tank'])
p.write_text(json.dumps(events,indent=1)+'\n')

