"""Merchant fleet. Shared shipwright fittings, separate deck arrangements."""
from functools import partial
from fleet.common import *


def merchant(name, year, length, w, hull, offset):
    L = Layout('de_'+name)
    liner = name in ('bremen','europa')
    ferry = name=='ferry'
    small = length<30
    standard_naval_palette(L,hull_col=hull,super_col='#e5e1d3' if name!='transport' else '#858c83',
                           funnel_col='#dbad54' if liner else '#b16039')
    h = length/2
    d = 2.6 if liner else 1 if small else 1.62
    draft = d+.45
    stern = name=='transport'
    profile = [(-h,w*(.8 if stern else .24)),(-.88*h,w*.77),(-.68*h,w*.96),(-.48*h,w),
               (.48*h,w),(.68*h,w*.91),(.88*h,w*(.83 if stern else .48)),(h,w*.75 if stern else .06)]
    build_lofted_hull(L,profile,-draft,d,deck_mat='wooddeck' if liner or small else 'steeldeck',
                      boarding_z=(-1,1),stern_cut=h*.14,bow_cut=h*.15,atlantic_sheer=.28 if not stern else 0)
    add_bow_anchor_gear(L,d,h*.79,h*.91)
    add_screws_and_rudders(L,-draft*.6,-.86*h,-draft*.51,-.94*h,
                           w*.36 if liner or ferry else 0,prop_r=draft*.31)
    for s in (-1,1):
        L.station('ladder',(s*w,.64,0),(s*(w-.43),d+.03,0))
    a = -h*.66 if liner else offset
    b = h*.58 if liner else a+(11 if ferry else 4.25 if small else 6)
    width = w-.98
    roof = d+2.26
    add_walkable_room(L,'super','saloon',-width,d,a,width,roof,b,door_aft=True,door_fwd=True,
                      door_port=(a+b)*.5,door_stbd=(a+b)*.5,portholes_z=range(int(a)+1,int(b),2))
    L.station('info',(0,d+1,b))
    L.station('cargo',(width-.25,d+.74,b-1))
    L.box('super','locker','wood',width-.55,d,b-1.5,width-.18,d+.83,b-.25,solid=True)
    L.cyl('super','boiler','engine',-width+.49,d+.61,a+1,.31,1.38,axis='z',cap='brass')
    L.station('repair',(-width+.5,d+.76,a+.4))
    L.station('fuel',(-width+.5,d+.76,a+1.7))
    add_ladder(L,'super',width-.26,d,roof,a)
    if liner:
        for tier in range(2):
            start,end = a+2+tier*4,b-1-tier*2
            add_walkable_room(L,'super','promenade',-width+.28,roof,start,width-.28,roof+2.26,end,
                              door_aft=True,door_fwd=True,door_port=0,door_stbd=0,
                              portholes_z=range(int(start)+1,int(end)))
            add_ladder(L,'super',2,roof,roof+2.26,start)
            for s in (-1,1):
                for z in range(int(start)+1,int(end),3):
                    x=s*(width-.75)
                    L.box('super','sofa','wood',x-.23,roof,z-.44,x+.23,roof+.39,z+.44,solid=True)
                    if z%2==0 and abs(z)>1:
                        L.station('seat_salon',(x,roof+.72,z),(x,roof+.41,z))
            roof+=2.26
        for s in (-1,1):
            for z in range(-15,14,4):
                add_lifeboat(L,'super',s*(width-.55),roof+.32,z,length=3.5,deck_y=roof)
            for y in (.84,1.76):
                for z in range(-18,19):
                    L.box('hull','cabin_light','porthole',s*(w-.23),y,z-.16,s*(w+.026),y+.32,z+.16)
    if ferry or small:
        for s in (-1,1):
            for i in range(4 if ferry else 1):
                x,z=s*(width-.36),a+2.4+i*1.28
                L.box('super','bench','wood',x-.19,d,z-.42,x+.19,d+.36,z+.42,solid=True)
                L.station('seat_ferry',(x,d+.64,z),(x,d+.37,z))
    bridge=b-4 if liner else b-.15
    bw=width-.12
    add_walkable_room(L,'bridge','wheelhouse',-bw,roof,bridge-3,bw,roof+2.25,bridge,
                      door_aft=True,windows_front=True,portholes_z=(bridge-1,))
    add_helm_console(L,'bridge',0,roof,bridge-.74)
    L.cyl('bridge','whistle','brass',.51,roof+2.58,bridge-1,.09,.7)
    for z in ((-9,7) if liner else (bridge-2.38,) if small else (a+1,)):
        r=2.03 if liner else .38 if small else .76
        fy=roof if liner else roof+2.25 if small else roof
        x=0 if liner or small else -width*.53
        ht=5.25 if name=='europa' else 4.75 if liner else 1.7 if small else 3.5
        L.cyl('amid','stack','funnel',x,fy+ht/2,z,r,ht,sides=18)
        L.cyl('amid','black_cap','stripe',x,fy+ht,z,r+.05,.44,cap='metal',sides=18)
        L.cyl('amid','band','white',x,fy+ht-.74,z,r+.012,.24,sides=18)
    if liner:
        add_floatplane_catapult(L,'amid',roof,offset,span=6)
    for z in ([-.73*h,.69*h] if liner else [h*.63]):
        ht=14 if liner else 6.5
        L.cyl('hull','foremast','wood',0,d+ht/2,z,.13,ht,r2=.064)
        for i in (1,2):
            L.cyl('hull','yard','metal',0,d+ht-i,z,.055,1.2*i,axis='x')
    if name=='tanker':
        for i in range(-2,6):
            z=i*3
            L.cyl('hull','tank_hatch','metal',0,d+.23,z,1.23,.46,cap='steeldeck')
            for s in (-1,1):
                L.cyl('hull','valve','brass',s*1.66,d+.54,z,.15,1.08)
        for x in (-1.66,1.66):
            L.cyl('hull','manifold','engine',x,d+.69,4,.13,24,axis='z')
        for z in (-6,0,6,12):
            L.box('hull','catwalk_support','metal',-.28,d+.43,z-.12,.28,d+1.04,z+.12)
        L.box('hull','catwalk','grating',-.48,d+1,-8,.48,d+1.12,16,solid=True)
    elif stern:
        for s in (-1,1):
            L.box('hull','well_side','hull',s*(w-.74),d,-5,s*(w-.48),d+1.32,h*.86,solid=True)
        L.box('hull','bow_ramp','grating',-w*.74,d,h-.55,w*.74,d+1.9,h,solid=True)
    elif name=='trawler':
        for x in (-1.54,1.54):
            L.stations.append(dict(kind='deckhand', at=[x,1.8,-6.24],to=[x,1.02,-6.24]))
        for s in (-1,1):
            x=s*(w-.58)
            L.box('hull','gallows','metal',x-.09,d,3,x+.09,d+3,3.16)
            L.box('hull','drum_base','metal',x-.31,d,1.65,x+.31,d+.19,2.08)
            L.cyl('hull','net_drum','rope',x,d+.46,1.86,.38,.68,axis='x')
        L.cyl('hull','trawl_beam','metal',0,d+3,3.08,.1,w*1.67,axis='x')
    elif not ferry and not liner:
        for z in ([1,7,13,-13] if name=='hansa_a' else [-12,6,12] if name=='cargo_steamer' else [2,6]):
            L.box('hull','coaming','metal',-w*.55,d,z-1.72,w*.55,d+.45,z+1.72,solid=True)
            L.box('hull','hold_cover','wood',-w*.54,d+.45,z-1.68,w*.54,d+.55,z+1.68)
            add_boat_crane(L,'hull',-w*.62,d,z-1.8,boom_len=3.4,yaw_deg=22)
    if not liner and not small:
        add_lifeboat(L,'super',width-.42,roof+.25,a+1.62,deck_y=roof)
    return L,dict(id=L.id,category='civilian',year=year,length=length,beam=w*2,draft=draft,height=18 if liner else 10,
                  mass=length*w*4.8,maxSpeed=.38 if liner else .24,reverseSpeed=.1,accel=.064/length,
                  turnRate=14/length,fuel=length*1500,burn=length*.068,fuelKind='coal' if name in ('cargo_steamer','trawler','hansa_a') else 'oil',
                  health=length*18,cargoRows=3 if small else 6,wake=.68+length*.015)


CIVILIANS = {'de_'+a[0]: partial(merchant,*a) for a in [
    ('trawler',1936,16,2.35,'#244b51',-5),('ferry',1936,26,3,'#29405d',-6),
    ('cargo_steamer',1936,48,3.7,'#303333',-5),('tanker',1936,56,4.26,'#363834',-16),
    ('transport',1941,32,3.45,'#5c625c',-11),('hansa_a',1943,50,3.96,'#4b5057',-8),
    ('bremen',1936,83,5.44,'#242930',-1),('europa',1936,82,5.38,'#202534',-18),
    ('coaster',1949,24,2.52,'#235264',-8)]}
