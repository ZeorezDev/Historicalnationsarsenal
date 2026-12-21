"""Two original procedural variations for each gameplay class."""
import numpy as np, soundfile as sf,json
from pathlib import Path
root=Path('src/main/resources/assets/historical_nations_arsenal')
events=json.loads((root/'sounds.json').read_text('utf8'))
rng=np.random.default_rng(120)
sr=44100
for kind,tone,decay in [('rifle',81,.14),('pistol',142,.068),('smg',122,.08),('mg',61,.151),('assault',94,.115)]:
    files=[]
    for index in [1,2]:
        t=np.arange(sr)/sr
        noise=rng.standard_normal(sr)
        thud=np.sin((tone+index*3)*6.28*t+6*(1-np.exp(-60*t)))*np.exp(-t*32)
        body=np.convolve(noise,np.ones(30)/6,'same')*np.exp(-t/decay)
        click=np.sin((1170+tone*4)*6.28*t)*np.exp(-np.abs(t-.052)*240)
        y=noise*np.exp(-t*111)*.54+.6*thud+.42*body+.18*click
        for dt,g in [(0.081,.16),(.174,.08),(.26,.035)]:
            start=int(dt*sr)
            y[start:]+=g*y[:-start]
        name=f'shot/su_{kind}{index}'
        sf.write(root/f'sounds/{name}.ogg',np.tanh(y)*.83,sr)
        files.append('historical_nations_arsenal:'+name)
    events['shot.su_'+kind]=dict(subtitle=events['shot.'+kind]['subtitle'],sounds=files)
(root/'sounds.json').write_text(json.dumps(events,indent=2,ensure_ascii=False)+'\n','utf8')
