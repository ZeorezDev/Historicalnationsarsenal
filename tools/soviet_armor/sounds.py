"""Original procedural mono engine, track, turret drive and latch recordings."""
from pathlib import Path
import numpy as np
import soundfile as sf
out=Path('vehicles/hna_su/assets/hna_su/sounds')
rng=np.random.default_rng(412)
rate=44100
def tone(t,f):return np.sin(2*np.pi*f*t)
def save(key,data):
    data[:160]*=np.linspace(0,1,160)
    data[-160:]*=np.linspace(1,0,160)
    sf.write(out/(key+'.ogg'),data,rate,format='OGG',subtype='VORBIS')
for name,duration in [('run',4),('start',1.4),('stop',1.54)]:
    t=np.arange(int(duration*rate))/rate
    a=t/duration
    f={'run':np.ones_like(t),'start':.34+.69*a,'stop':1-.82*a}[name]
    u=np.cumsum(f)/rate
    pulse=np.exp(-13*((40*u)%1))
    roar=.23*tone(u,40)+.14*tone(u,80)+.09*tone(u,121)+.19*pulse*tone(u,241)
    roar+=rng.normal(size=len(t))*(.043+.074*pulse)
    env={'run':1,'start':np.minimum(a*9,1),'stop':1-a}[name]
    save('engine_armor_'+name,roar*env)
for name,duration,freq,rate2 in [('tracks',3,524,9),('traverse',1,310,26),('spring',1,158,4),('hatch',.42,642,5)]:
    t=np.arange(int(duration*rate))/rate
    env=np.exp(-6*((t*rate2)%1))
    sample=.098*tone(t,freq)+.061*tone(t,freq*2)+.12*rng.normal(size=len(t))
    if name=='traverse':sample=.04*tone(t,freq)+.03*tone(t,2*freq)+.017*rng.normal(size=len(t))
    save('armor_'+name,sample*(.49+.45*env if name=='traverse' else env))
