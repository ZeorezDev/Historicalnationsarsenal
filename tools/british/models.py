"""Produce parameters for the live Blockbench MCP execute_script tool. No model is built here."""
import json,sys,subprocess
from pathlib import Path
base=Path(__file__).parent
def rows():
    for line in (base/'weapons.txt').read_text('utf8').splitlines():
        i,c,date,t,*_=line.split()
        yield [i,'gun',t,'','']
    for line in (base/'equipment.txt').read_text('utf8').splitlines():
        yield [line.split()[0],'gear','','','']
    for line in (base/'clothing.txt').read_text('utf8').splitlines():
        if ' ' not in line:
            slot=line.removeprefix('civil_')
            continue
        i,c,date,m,t,detail,*_=line.split()
        yield [i,slot,m,t,detail]
if __name__=='__main__':
    for folder in ['build/gb-review','art/blockbench/british']:
        Path(folder).mkdir(exist_ok=True,parents=True)
    selected=[r for r in rows() if len(sys.argv)==1 or r[0] in sys.argv[1:] or r[1] in sys.argv[1:]]
    for n in range(0,len(selected),8):
        p=Path('build/gb-review')/f'batch{n//8}.json'
        p.write_text(json.dumps(dict(params=dict(rows=selected[n:n+8]),code=(base/'blockbench.js').read_text('utf8'))),'utf8')
        print(p)
