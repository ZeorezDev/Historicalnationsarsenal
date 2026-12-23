"""Fetches Wikipedia infobox data for the British vehicle roster into build/gb_vehicles/refs (research aid only)."""
import json,re,sys,time,urllib.request,urllib.parse,urllib.error
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8')
out=Path('build/gb_vehicles/refs')
T='''Austin 7|Austin 8|Austin 10|Austin 12|Austin A40|Morris Eight|Morris Ten|Morris Minor|Ford Model Y|Ford Prefect|Ford Anglia|Hillman Minx|Standard Eight|Standard Vanguard|Rover 10|Rover P3|Vauxhall 10-4|Rolls-Royce Phantom III|Bentley Mark VI|Land Rover series|Tilly (vehicle)|Humber Heavy Utility|Humber Super Snipe|Ford Pilot|Willys MB|Dodge WC series|Bedford MW|Bedford OY|Bedford OX|Bedford QL|Austin K2/Y|Austin K3|Austin K5|Morris CS8|Morris C8|Morris Commercial C8|Fordson WOT|Fordson WOT2|Leyland Retriever|Leyland Hippo|AEC Matador|AEC Marshal|Scammell Pioneer|Scammell R100|Albion BY5|Albion Motors|Crossley Q-type|Crossley Motors|Foden Trucks|Foden DG|Canadian Military Pattern truck|AEC Regent|AEC Regent III RT|AEC Regal|Leyland Titan (front-engined double-decker)|Leyland Tiger|Bedford OB|Bristol K|Daimler CW|Daimler CV|AEC Regent II|Guy Arab|BSA M20|Norton 16H|Norton Big 4|Matchless G3/L|Matchless G3|Triumph 3HW|Triumph Speed Twin|Royal Enfield WD/RE|Royal Enfield WD/CO|Fordson|Fordson Model F|Fordson Major|Ferguson TE20|David Brown VAK1|David Brown Cropmaster|Field Marshall|Vickers VR180 Vigor|Aveling-Barford|Coventry Climax|Muir-Hill|Dennis Specialised Vehicles|Green Goddess|Wolseley 18/85|Morris Z|Morris Eight Series Z|Austin FX3|Austin K4|Karrier|Dennis Lance|Commer|Scammell Scarab|Holden|Bren Gun Carrier|Ariel W/NG|Velocette MAF|BSA Gold Star|BSA A7|BSA Bantam|Leyland PD1|Leyland Comet|Thornycroft|Guy Motors'''.split('|')
def batch(ts):
    """One request for many titles; waits as the server asks."""
    q=urllib.parse.urlencode(dict(action='query',titles='|'.join(ts),prop='revisions',rvprop='content',rvslots='main',format='json',formatversion=2,redirects=1,maxlag=5))
    for _ in range(4):
        try:
            r=urllib.request.Request('https://en.wikipedia.org/w/api.php?'+q,headers={'User-Agent':'reference-reader/1.0','Accept-Encoding':'identity'})
            d=json.load(urllib.request.urlopen(r,timeout=40))['query']
            m={x['from']:x['to'] for k in ('normalized','redirects') for x in d.get(k,[])}
            pages={p['title']:p for p in d['pages']}
            for t in ts:
                n=t
                while n in m and m[n]!=n:n=m[n]
                p=pages.get(n,{})
                yield t,(n if 'revisions' in p else None),(p['revisions'][0]['slots']['main']['content'] if 'revisions' in p else None)
            return
        except urllib.error.HTTPError as e:
            if e.code!=429:raise
            time.sleep(min(30,int(e.headers.get('Retry-After') or 10)))
    for t in ts:yield t,None,'rate limited'
def results():
    todo=[t for t in T if not (out/(re.sub(r'\W+','_',t)+'.txt')).exists()]
    for i in range(0,len(todo),25):
        got=list(batch(todo[i:i+25]))
        for t,title,w in got:
            if title:(out/(re.sub(r'\W+','_',t)+'.txt')).write_text(title+'\n'+w,encoding='utf8')
        yield from got;time.sleep(3)
keep=re.compile(r'^\s*\|\s*(name|production|manufacturer|model_years|wheelbase|length|width|height|weight|engine|body_style|assembly|introduced|vehicle_range|part_length|crew|top_speed|displacement|power|tyres|dimensions)\s*=\s*(.+)',re.I)
if True:
    for t,title,w in results():
        if not title:print('--',t,(w or 'missing')[:80]);continue
        (out/(re.sub(r'\W+','_',t)+'.txt')).write_text(title+'\n'+w,encoding='utf8')
        L=[]
        for l in w.splitlines():
            m=keep.match(l)
            if m:
                v=re.sub(r'<ref.*?(/>|</ref>)|\[\[(?:[^|\]]*\|)?|\]\]|<[^>]+>|\{\{(?:convert|cvt)\||\}\}',' ',m[2]);L.append(m[1][:7]+'='+re.sub(r'\s+',' ',v).strip()[:70])
        print('##',t,'->',title,'|',' ; '.join(L)[:520])
