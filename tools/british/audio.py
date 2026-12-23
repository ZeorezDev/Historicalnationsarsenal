"""Two original procedural variations for each gameplay class."""
import numpy as np, soundfile as sf,json
from pathlib import Path
root=Path('src/main/resources/assets/historical_nations_arsenal')
events=json.loads((root/'sounds.json').read_text('utf8'))
rng=np.random.default_rng(130)
sr=44100
for kind,tone,decay in [('rifle',96,.123),('pistol',152,.082),('smg',112,.072),('mg',68,.136),('launcher',48,.205)]:
    files=[]
    for index in [1,2]:
        t=np.arange(sr)/sr
        noise=rng.standard_normal(sr)
        thud=np.sin((tone+index*3)*6.28*t+6*(1-np.exp(-60*t)))*np.exp(-t*32)
        body=np.convolve(noise,np.ones(30)/6,'same')*np.exp(-t/decay)
        click=np.sin((1170+tone*4)*6.28*t)*np.exp(-np.abs(t-.066)*240)
        y=noise*np.exp(-t*111)*.54+.6*thud+.42*body+.18*click
        for dt,g in [(0.081,.16),(.174,.08),(.26,.035)]:
            start=int(dt*sr)
            y[start:]+=g*y[:-start]
        name=f'shot/gb_{kind}{index}'
        dest=root/f'sounds/{name}.ogg'
        sf.write(dest,np.tanh(y)*.71,sr)
        decoded,rate=sf.read(dest)
        assert rate==sr and .01<np.std(decoded) and np.max(np.abs(decoded))<.98
        files.append('historical_nations_arsenal:'+name)
    events['shot.gb_'+kind]=dict(subtitle=events['shot.'+kind]['subtitle'],sounds=files)
(root/'sounds.json').write_text(json.dumps(events,indent=2,ensure_ascii=False)+'\n','utf8')

