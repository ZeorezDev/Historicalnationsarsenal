"""Atlantic-bow capital ships, gameplay dimensions in blocks."""
from functools import partial
from fleet.common import *
from fleet.cruisers import _cruiser_citadel_interiors


def capital(name, year, length, w, camo=None):
    L = Layout('de_' + name)
    standard_naval_palette(L, hull_col='#767f87', super_col='#a5aeb3', camo=camo)
    mat = 'super_camo' if camo else 'super'
    h, d = length / 2, 2.4
    big = length > 80
    build_lofted_hull(L, [(-h,.9),(-h+2,2.4),(-h+7,3.7),(-21,w-.45),(-12,w),(12,w),
                          (21,w-.38),(h-10,3.65),(h-4,1.86),(h-1,.52),(h,.08)],
                      -3.25,d,stern_cut=6,bow_cut=6,deck_mat='wooddeck',flare_from=21,
                      atlantic_sheer=.78,boarding_z=(-20,-17))
    roof = _cruiser_citadel_interiors(L,d,5,16,-16,-6,2.85,mat)
    L.box('amid','uptake','super_dark',-2.6,d,-2,2.6,roof,4,solid=True)
    add_walkable_room(L,'bridge','navigation',-2.4,roof,8,2.4,roof+2.25,14,mat,
                      windows_front=True,door_aft=True,portholes_z=(10,12))
    add_helm_console(L,'bridge',0,roof,13)
    add_ladder(L,'super',-2,d,roof,5)
    add_ladder(L,'aft',2,d,roof,-16)
    for s in (-1,1):
        L.station('ladder',(s*w,.7,-18.5),(s*(w-.95),d+.03,-18.5))
        for i in range(-12,13):
            L.cyl('hull','scuttle','porthole',s*(interp_profile([(-21,w-.45),(-12,w),(12,w),(21,w-.38)],i*1.55)-.08),1.64,i*1.55,.10,.22,axis='x',sides=8)
        add_boat_crane(L,'amid',s*2.3,roof,-7,boom_len=4.55,yaw_deg=23*s)
        for z in (0,3):
            add_lifeboat(L,'amid',s*2.25,roof+.52,z,length=2.74,deck_y=roof)
        for z in (-12,0,12):
            build_naval_turret(L,'SECONDARY',(s*(w-1.1),d,z),barrels=2,length=2.6,
                               arc=(22,158) if s>0 else (-158,-22),style='turret')
        for z in (-14,):
            build_naval_turret(L,'SECONDARY',(s*1.95,roof,z),barrels=2,length=1.38,
                               arc=(12,168) if s>0 else (-168,-12),style='aa')
        if name in ('tirpitz','gneisenau'):
            for j in range(4):
                L.cyl('amid','tube','metal',s*(3.15+j*.23),d+.45,-6,.108,2.1,axis='z')
            L.box('amid','tube_bed',mat,s*3,d,-6.8,s*4,d+.38,-5.2)
        L.station('seat_lookout',(s*1.52,roof+.7,12),(s*1.52,roof+.05,12))
    L.station('info',(0,d+1.12,5))
    for z, step in [(h-14,0),(h-20,1.67),(-h+14,0)]+([(-h+20,1.67)] if big else []):
        if step:
            L.cyl('hull','barbette',mat,0,d+step/2,z,1.66,step,sides=20)
            L.solid(-1.45,d,z-1.45,1.45,d+step,z+1.45)
        build_naval_turret(L,'HEAVY',(0,d+step,z),barrels=2 if big else 3,
                           length=6.15 if big else 5.3,spacing=.72,axis=.9,style='turret',
                           arc=(-145,145) if z>0 else (35,325),seat_back=2)
    for z,y in ((11,roof+2.25),(-11,roof)):
        for i,r in enumerate((1.77,1.36,.96)):
            L.cyl('super','armoured_tower',mat,0,y+.78+i*1.56,z,r,1.56,r2=r-.14)
            L.cyl('super','gallery','steeldeck',0,y+1.51+i*1.56,z,r+.32,.13)
        L.cyl('super','rangefinder','metal',0,y+4.94,z,.25,4.1,axis='x')
        L.box('super','radar','grating',-1.22,y+5.16,z-.12,1.22,y+6.12,z+.12)
    for z in (7, -1.8 if name=='gneisenau' else -8.4):
        L.cyl('super','mast','metal',0,roof+5.6,z,.17,11.2,r2=.063)
        for i in range(3):
            L.cyl('super','yard','metal',0,roof+7.7+i*1.35,z,.057,5.4-i*1.4,axis='x')
    L.cyl('amid','funnel','funnel',0,roof+2.8,1,1.57,5.6,sides=18,r2=1.39)
    L.cyl('amid','hood','metal',0,roof+5.96,1,1.53,.74,r2=1.15,cap='stripe')
    L.cyl('amid','collar','steeldeck',0,roof+4,1,1.92,.16)
    L.box('amid','catapult_base',mat,-1.7,d,-5.5,1.7,roof,-2.65,solid=True)
    add_floatplane_catapult(L,'amid',roof,-4,span=w*1.8)
    add_bow_anchor_gear(L,d,h-8,h-4)
    add_screws_and_rudders(L,-2.04,-h+6,-1.62,-h+3,1.82,True,big,.91)
    return L,dict(id=L.id,category='military',year=year,length=length,beam=w*2,draft=3.25,height=17,
                  mass=4300 if big else 3450,maxSpeed=.29 if big else .33,reverseSpeed=.105,accel=.0011,
                  turnRate=.20,fuel=225000,burn=5.8,fuelKind='oil',health=2950 if big else 2400,cargoRows=6,wake=2.2)


CAPITAL = {'de_'+a[0]:partial(capital,*a) for a in [
    ('bismarck',1940,84,5.95),('tirpitz',1941,84,5.95,('#78818a','#495761','#bbc2be')),
    ('scharnhorst',1939,76,5.32),('gneisenau',1938,75,5.28,('#8a9298','#58656f','#b0b9c2'))]}
