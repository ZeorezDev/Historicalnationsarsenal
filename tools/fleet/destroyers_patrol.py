"""German destroyers, torpedo boats, Schnellboot, minesweeper and coastal patrol craft:
- de_z17_1936: Type 1936 destroyer (Atlantic clipper bow, angular bridge, low fore-funnel, 5x 12.7 cm)
- de_z23_1936a: Type 1936A 'Narvik' destroyer (forward twin 15 cm enclosed turret + 3x 15 cm aft, FuMO radar)
- de_t22_1939: Type 1939 Elbing fleet torpedo boat (29 blocks, 4x 10.5 cm, twin triple torpedo banks)
- de_s100: S-100 Schnellboot (16 blocks, armoured Kalotte skullcap bridge, faired bow torpedo tubes, triple screws)
- de_m1935: M-class Minensuchboot 1935 minesweeper (26 blocks, twin upright funnels, sweep winches, paravanes & stern A-frame)
- de_vorpostenboot: Vorpostenboot armed naval patrol trawler (20 blocks, bow 8.8 cm bandstand, tall stovepipe funnel, aft AA)
"""
from naval_build import Layout, build_naval_turret, ring
from fleet.common import (standard_naval_palette, build_lofted_hull, add_walkable_room,
                          add_helm_console, add_ladder, add_lifeboat, add_screws_and_rudders, add_bow_anchor_gear)


def _torpedo_bank(L, grp, y, z, tubes=4):
    L.cyl(grp, 'torp_plinth', 'super_dark', 0, y + .20, z, .72, .40, axis='y', sides=12)
    for k in range(tubes):
        tx = (k - (tubes - 1) * .5) * .27
        L.cyl(grp, 'torp_tube', 'metal', tx, y + .52, z, .12, 3.0, axis='z', sides=10, cap='rubber')
    L.box(grp, 'torp_cupola', 'super', -.30, y + .64, z - .38, .30, y + 1.06, z + .18)
    L.solid(-.68, y, z - 1.45, .68, y + 1.05, z + 1.45)


# ---------------------------------------------------------------------------------------------- 1. Type 1936 Destroyer (1938)
def z17_1936():
    L = Layout('de_z17_1936')
    standard_naval_palette(L, hull_col='#858e97', boot_col='#762820', stripe_col='#22262a',
                           super_col='#969fa8', steel_col='#495056')
    keel, mdeck, fdeck, fbreak = -1.62, 1.12, 1.72, 4.4
    widths = [(-19.5, .62), (-18.5, 1.18), (-16.8, 1.60), (-14.2, 1.94), (-10.5, 2.16), (-6.5, 2.22),
              (fbreak, 2.22), (8.5, 2.10), (12.0, 1.76), (15.2, 1.24), (17.6, .62), (18.9, .20), (19.5, .04)]
    # Prominent Atlantic clipper sheer (+0.48 bow rise) & bow flare
    w_at = build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                             flare_from=7.5, flare=1.14, atlantic_sheer=0.48, boarding_z=(-15.0, -12.5))

    # Forward chartroom / crew quarters (z = 4.5 .. 9.6) + superfiring Bruno pedestal
    add_walkable_room(L, 'super', 'fwd_qtr', -1.56, fdeck, 4.55, 1.56, 3.88, 9.25,
                      door_aft=True, portholes_z=(5.6, 6.9, 8.2))
    L.box('super', 'fwd_step', 'grating', -.60, mdeck, 4.02, .60, mdeck + .32, 4.60, solid=True)
    L.box('super', 'chart_desk', 'wood', -1.32, fdeck, 7.4, -.45, fdeck + .82, 8.6, solid=True)
    L.box('super', 'ammo_chest', 'metal', .62, fdeck, 5.4, 1.32, fdeck + 1.0, 6.6, solid=True)
    L.station('cargo', (.95, fdeck + .85, 6.0))
    L.box('super', 'bruno_base', 'super', -1.24, fdeck, 9.20, 1.24, 3.00, 11.60, solid=True)
    L.box('super', 'bruno_wedge', 'super', -.84, fdeck, 11.55, .84, 3.00, 12.15, solid=True)
    L.box('super', 'bruno_top', 'steeldeck', -1.30, 2.96, 9.18, 1.30, 3.04, 11.66, solid=True)

    # Streamlined angular Type 1936 bridgehouse & director
    by0, by1 = 3.88, 6.04
    add_walkable_room(L, 'bridge', 'pilothouse', -1.36, by0, 5.65, 1.36, by1, 8.75,
                      door_aft=True, windows_front=True, roof_mat='steeldeck')
    # Wedge wind-deflector apron unique to Type 1936
    L.box('bridge', 'wedge_apron', 'super', -1.36, by0, 8.72, 1.36, by0 + 1.04, 9.08, rot=(-16, 0, 0), origin=(0, by0, 8.75))
    add_helm_console(L, 'bridge', 0, by0, 8.05)
    add_ladder(L, 'bridge', -1.22, mdeck, by0, 4.52, face='aft')
    for side in (-1, 1):
        L.box('bridge', 'wing_deck', 'grating', side * 1.36, by0 - .12, 6.4, side * 2.18, by0 + .02, 8.1, solid=True)
        L.box('bridge', 'wing_bulwark', 'super', side * 2.04, by0 + .02, 6.4, side * 2.18, by0 + .95, 8.1, solid=True)
        L.box('bridge', 'nav_lamp', 'red' if side > 0 else 'green', side * 2.18, by0 + .55, 7.3, side * 2.28, by0 + .82, 7.65)
    L.cyl('bridge', 'director', 'turret', 0, by1 + .58, 7.35, .54, 1.15, axis='y', sides=12)
    L.cyl('bridge', 'rf_arms', 'super_dark', 0, by1 + .92, 7.38, .12, 2.35, axis='x', sides=8, cap='white')

    # Tripod foremast & LOWER capped fore-funnel (recognition hallmark of Type 1936 vs 1934)
    L.cyl('masts', 'foremast', 'super_dark', 0, by1 + 2.5, 5.30, .14, 5.5, axis='y', sides=10, r2=.06, rot=(-6, 0, 0))
    for side in (-1, 1):
        L.cyl('masts', 'fore_leg', 'super_dark', side * .44, by0 + 2.5, 4.98, .08, 5.2, axis='y', sides=8, r2=.05, rot=(6, 0, side * 9))
    L.box('masts', 'fore_yard', 'metal', -1.85, by1 + 3.6, 5.05, 1.85, by1 + 3.68, 5.13)

    L.box('amid', 'boiler_f', 'super', -1.20, mdeck, .55, 1.20, 2.42, 4.55, solid=True)
    L.cyl('amid', 'funnel_1', 'funnel', 0, 3.72, 2.35, .76, 2.95, axis='y', sides=14, r2=.68, rot=(-10, 0, 0))
    L.cyl('amid', 'funnel_1_cap', 'rubber', 0, 5.12, 2.10, .72, .22, axis='y', sides=14, rot=(-10, 0, 0))
    L.solid(-.82, 2.42, 1.45, .82, 5.25, 3.15)
    for side in (-1, 1):
        add_lifeboat(L, 'amid', side * 1.68, 2.55, 2.4, length=2.7, half_w=.35, deck_y=mdeck)

    _torpedo_bank(L, 'amid', mdeck, -0.60, tubes=4)
    L.box('amid', 'boiler_a', 'super', -1.24, mdeck, -4.55, 1.24, 2.42, -2.05, solid=True)
    L.box('amid', 'aa_platform', 'grating', -1.94, 2.30, -3.15, 1.94, 2.44, -1.35, solid=True)
    L.cyl('amid', 'funnel_2', 'funnel', 0, 3.66, -3.45, .64, 2.85, axis='y', sides=14, r2=.58, rot=(-10, 0, 0))
    L.cyl('amid', 'funnel_2_cap', 'rubber', 0, 5.02, -3.68, .61, .20, axis='y', sides=14, rot=(-10, 0, 0))
    L.solid(-.72, 2.42, -4.2, .72, 5.15, -2.6)
    _torpedo_bank(L, 'amid', mdeck, -5.75, tubes=4)

    # Walkable aft turbine room + shelter deck for Caesar & Dora
    atop = 3.26
    add_walkable_room(L, 'aft', 'turbine_rm', -1.48, mdeck, -13.45, 1.48, atop, -7.25,
                      floor_mat='grating', door_aft=True, door_stbd=-9.2, portholes_z=(-12.1, -10.6, -8.1))
    L.cyl('aft', 'turbine_hp', 'engine', 0, mdeck + .65, -9.6, .38, 1.6, axis='z', sides=12, cap='metal')
    L.cyl('aft', 'turbine_lp', 'engine', 0, mdeck + .72, -11.2, .44, 1.4, axis='z', sides=12, cap='brass')
    L.solid(-.44, mdeck, -11.9, .44, mdeck + 1.18, -8.7)
    add_ladder(L, 'aft', -1.05, mdeck, atop, -13.48, face='aft')
    L.cyl('masts', 'mainmast', 'super_dark', 0, atop + 2.35, -7.65, .11, 4.7, axis='y', sides=10, r2=.06, rot=(-5, 0, 0))

    add_bow_anchor_gear(L, fdeck + .32, 16.4, 17.8, x_anchor=-.54)
    add_screws_and_rudders(L, -1.05, -17.1, -.76, -18.3, prop_spread=.88)

    # 5x 12.7 cm SK C/34 + 2x twin 3.7 cm AA
    build_naval_turret(L, 'SECONDARY', (0, fdeck + .16, 13.95), barrels=1, length=2.45, axis=.48, arc=(-145, 145), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, 3.04, 10.45), barrels=1, length=2.45, axis=.48, arc=(-145, 145), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -8.55), barrels=1, length=2.45, axis=.48, arc=(38, 322), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -12.05), barrels=1, length=2.45, axis=.48, arc=(35, 325), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, mdeck, -15.75), barrels=1, length=2.45, axis=.48, arc=(32, 328), elev=(-7, 32), style='shield')
    build_naval_turret(L, 'LIGHT', (1.46, 2.44, -2.25), barrels=2, spacing=.18, length=1.35, axis=.52, arc=(12, 168), elev=(-5, 78), style='aa', seat_back=.62)
    build_naval_turret(L, 'LIGHT', (-1.46, 2.44, -2.25), barrels=2, spacing=.18, length=1.35, axis=.52, arc=(-168, -12), elev=(-5, 78), style='aa', seat_back=.62)

    for side in (-1, 1):
        L.station('ladder', (side * 2.26, .65, -13.8), (side * 1.72, mdeck + .03, -13.8))
    L.station('ladder', (1.34, fdeck + .9, 9.15), (.95, 3.06, 9.65))
    L.station('fuel', (.95, mdeck + 1.1, -10.2))
    L.station('repair', (-.45, mdeck + .95, -10.5))
    L.station('info', (0, fdeck + 1.2, 4.50))

    physics = dict(id=L.id, category='military', year=1938, length=39.0, beam=4.4, draft=1.62, height=11.6,
                   mass=710, maxSpeed=.39, reverseSpeed=.16, accel=.0027, turnRate=.54, fuel=68000, burn=2.4,
                   fuelKind='oil', health=590, cargoRows=2, wake=1.38)
    return L, physics


# ---------------------------------------------------------------------------------------------- 2. Type 1936A 'Narvik' Destroyer (1940)
def z23_1936a():
    L = Layout('de_z23_1936a')
    # Wartime Baltic / Norwegian pale-dark grey scheme
    standard_naval_palette(L, hull_col='#7b858e', boot_col='#72261e', stripe_col='#202428',
                           super_col='#8e97a0', steel_col='#464d53',
                           camo=('#7f8992', '#475058', '#cfd4d8'))
    keel, mdeck, fdeck, fbreak = -1.68, 1.15, 1.82, 4.2
    widths = [(-20.0, .65), (-18.8, 1.24), (-17.0, 1.68), (-14.2, 2.04), (-10.2, 2.24), (-6.0, 2.30),
              (fbreak, 2.30), (9.0, 2.18), (13.0, 1.84), (16.2, 1.26), (18.4, .62), (19.5, .20), (20.0, .04)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      flare_from=7.0, flare=1.15, atlantic_sheer=0.45, boarding_z=(-15.5, -13.0))

    # Forward deckhouse + AA bandstand (in 1936A the big twin 15 cm turret sits on the forecastle; forward step carries Flak!)
    add_walkable_room(L, 'super', 'fwd_qtr', -1.62, fdeck, 4.35, 1.62, 3.98, 9.45,
                      wall_mat='super_camo', door_aft=True, portholes_z=(5.6, 7.0, 8.3))
    L.box('super', 'fwd_step', 'grating', -.62, mdeck, 3.82, .62, mdeck + .34, 4.40, solid=True)
    L.box('super', 'flak_bandstand', 'super_camo', -1.15, fdeck, 9.40, 1.15, 2.86, 11.20, solid=True)
    L.box('super', 'flak_deck', 'grating', -1.24, 2.84, 9.38, 1.24, 2.94, 11.26, solid=True)
    L.box('super', 'ammo_locker', 'metal', -1.36, fdeck, 5.4, -.58, fdeck + 1.05, 6.8, solid=True)
    L.station('cargo', (-.95, fdeck + .9, 6.1))

    by0, by1 = 3.98, 6.15
    add_walkable_room(L, 'bridge', 'pilothouse', -1.42, by0, 5.65, 1.42, by1, 8.85,
                      door_aft=True, windows_front=True, roof_mat='steeldeck')
    add_helm_console(L, 'bridge', 0, by0, 8.15)
    add_ladder(L, 'bridge', -1.28, mdeck, by0, 4.32, face='aft')
    for side in (-1, 1):
        L.box('bridge', 'wing_deck', 'grating', side * 1.42, by0 - .12, 6.4, side * 2.26, by0 + .02, 8.2, solid=True)
        L.box('bridge', 'wing_bulwark', 'super', side * 2.12, by0 + .02, 6.4, side * 2.26, by0 + .95, 8.2, solid=True)
    # Director + rectangular FuMO 21 mattress radar antenna (distinctive wartime Narvik feature!)
    L.cyl('bridge', 'director', 'turret', 0, by1 + .58, 7.40, .56, 1.16, axis='y', sides=12)
    L.box('bridge', 'fumo_radar', 'metal', -.95, by1 + 1.16, 7.65, .95, by1 + 1.82, 7.77)

    L.cyl('masts', 'foremast', 'super_dark', 0, by1 + 2.55, 5.25, .15, 5.6, axis='y', sides=10, r2=.07, rot=(-6, 0, 0))
    for side in (-1, 1):
        L.cyl('masts', 'fore_leg', 'super_dark', side * .46, by0 + 2.55, 4.92, .08, 5.3, axis='y', sides=8, r2=.05, rot=(6, 0, side * 9))
    L.box('masts', 'fore_yard', 'metal', -1.95, by1 + 3.7, 5.0, 1.95, by1 + 3.78, 5.08)

    L.box('amid', 'boiler_f', 'super_camo', -1.25, mdeck, .45, 1.25, 2.48, 4.35, solid=True)
    L.cyl('amid', 'funnel_1', 'funnel', 0, 3.85, 2.25, .80, 3.10, axis='y', sides=14, r2=.72, rot=(-9, 0, 0))
    L.cyl('amid', 'funnel_1_cap', 'rubber', 0, 5.35, 2.01, .75, .22, axis='y', sides=14, rot=(-9, 0, 0))
    L.solid(-.86, 2.48, 1.35, .86, 5.45, 3.10)
    for side in (-1, 1):
        add_lifeboat(L, 'amid', side * 1.74, 2.60, 2.3, length=2.8, half_w=.36, deck_y=mdeck)

    _torpedo_bank(L, 'amid', mdeck, -0.75, tubes=4)
    L.box('amid', 'boiler_a', 'super_camo', -1.28, mdeck, -4.75, 1.28, 2.48, -2.20, solid=True)
    L.box('amid', 'aa_platform', 'grating', -2.00, 2.36, -3.35, 2.00, 2.50, -1.45, solid=True)
    L.cyl('amid', 'funnel_2', 'funnel', 0, 3.75, -3.60, .66, 2.90, axis='y', sides=14, r2=.60, rot=(-9, 0, 0))
    L.cyl('amid', 'funnel_2_cap', 'rubber', 0, 5.15, -3.82, .63, .20, axis='y', sides=14, rot=(-9, 0, 0))
    L.solid(-.74, 2.48, -4.35, .74, 5.25, -2.75)
    _torpedo_bank(L, 'amid', mdeck, -5.95, tubes=4)

    atop = 3.30
    add_walkable_room(L, 'aft', 'turbine_rm', -1.52, mdeck, -13.85, 1.52, atop, -7.45,
                      wall_mat='super_camo', floor_mat='grating', door_aft=True, door_stbd=-9.4, portholes_z=(-12.4, -10.9, -8.3))
    L.cyl('aft', 'turbine_hp', 'engine', 0, mdeck + .68, -9.8, .40, 1.7, axis='z', sides=12, cap='metal')
    L.cyl('aft', 'turbine_lp', 'engine', 0, mdeck + .75, -11.5, .46, 1.5, axis='z', sides=12, cap='brass')
    L.solid(-.46, mdeck, -12.3, .46, mdeck + 1.22, -8.9)
    add_ladder(L, 'aft', -1.08, mdeck, atop, -13.88, face='aft')
    L.cyl('masts', 'mainmast', 'super_dark', 0, atop + 2.4, -7.85, .11, 4.8, axis='y', sides=10, r2=.06, rot=(-5, 0, 0))

    add_bow_anchor_gear(L, fdeck + .30, 17.0, 18.4, x_anchor=-.58)
    add_screws_and_rudders(L, -1.08, -17.6, -.80, -18.8, prop_spread=.92)

    # Signature Type 1936A armament: Heavy twin 15 cm enclosed turret forward (MEDIUM) + 3x single 15 cm aft + 3x AA!
    build_naval_turret(L, 'MEDIUM', (0, fdeck + .12, 13.75), barrels=2, spacing=.56, length=3.05, axis=.58,
                       arc=(-142, 142), elev=(-6, 34), style='turret')
    build_naval_turret(L, 'LIGHT', (0, 2.94, 10.35), barrels=2, spacing=.18, length=1.35, axis=.50,
                       arc=(-145, 145), elev=(-5, 80), style='aa', seat_back=.58)
    build_naval_turret(L, 'SECONDARY', (0, atop, -8.75), barrels=1, length=2.75, axis=.52, arc=(38, 322), elev=(-6, 34), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -12.35), barrels=1, length=2.75, axis=.52, arc=(35, 325), elev=(-6, 34), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, mdeck, -16.15), barrels=1, length=2.75, axis=.52, arc=(32, 328), elev=(-6, 34), style='shield')
    build_naval_turret(L, 'LIGHT', (1.52, 2.50, -2.40), barrels=2, spacing=.18, length=1.35, axis=.52, arc=(12, 168), elev=(-5, 78), style='aa', seat_back=.62)
    build_naval_turret(L, 'LIGHT', (-1.52, 2.50, -2.40), barrels=2, spacing=.18, length=1.35, axis=.52, arc=(-168, -12), elev=(-5, 78), style='aa', seat_back=.62)

    for side in (-1, 1):
        L.station('ladder', (side * 2.32, .65, -14.2), (side * 1.78, mdeck + .03, -14.2))
    L.station('fuel', (.98, mdeck + 1.1, -10.5))
    L.station('repair', (-.48, mdeck + .95, -10.8))
    L.station('info', (0, fdeck + 1.2, 4.30))

    physics = dict(id=L.id, category='military', year=1940, length=40.0, beam=4.6, draft=1.68, height=11.8,
                   mass=790, maxSpeed=.37, reverseSpeed=.15, accel=.0025, turnRate=.50, fuel=72000, burn=2.6,
                   fuelKind='oil', health=660, cargoRows=2, wake=1.42)
    return L, physics


# ---------------------------------------------------------------------------------------------- 3. Type 1939 Torpedo Boat (1942)
def t22_1939():
    L = Layout('de_t22_1939')
    standard_naval_palette(L, hull_col='#879098', boot_col='#762a21', stripe_col='#23272b',
                           super_col='#97a0a8', steel_col='#4b5258')
    keel, mdeck, fdeck, fbreak = -1.42, 1.02, 1.58, 3.2
    widths = [(-14.5, .55), (-13.6, 1.05), (-12.0, 1.48), (-9.2, 1.80), (-5.0, 1.92),
              (fbreak, 1.92), (6.8, 1.78), (9.8, 1.40), (12.2, .85), (13.8, .32), (14.5, .04)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      flare_from=5.5, flare=1.10, atlantic_sheer=0.28, boarding_z=(-11.2, -9.2))

    # Compact forward bridge block & walkable wheelhouse
    add_walkable_room(L, 'super', 'fwd_house', -1.36, fdeck, 3.35, 1.36, 3.68, 7.35,
                      door_aft=True, portholes_z=(4.6, 6.1))
    L.box('super', 'fwd_step', 'grating', -.55, mdeck, 2.85, .55, mdeck + .28, 3.40, solid=True)
    L.box('super', 'cargo_locker', 'metal', -1.14, fdeck, 4.4, -.48, fdeck + .95, 5.8, solid=True)
    L.station('cargo', (-.80, fdeck + .85, 5.1))

    by0, by1 = 3.68, 5.76
    add_walkable_room(L, 'bridge', 'wheelhouse', -1.22, by0, 4.35, 1.22, by1, 7.15,
                      door_aft=True, windows_front=True)
    add_helm_console(L, 'bridge', 0, by0, 6.50)
    add_ladder(L, 'bridge', -1.05, mdeck, by0, 3.32, face='aft')
    L.cyl('masts', 'foremast', 'super_dark', 0, by1 + 2.1, 4.25, .11, 4.2, axis='y', sides=8, r2=.05, rot=(-5, 0, 0))
    L.box('masts', 'fore_yard', 'metal', -1.45, by1 + 3.0, 4.1, 1.45, by1 + 3.07, 4.17)

    # Twin capped raked funnels + triple torpedo banks
    L.box('amid', 'boiler_1', 'super', -1.05, mdeck, .45, 1.05, 2.25, 3.35, solid=True)
    L.cyl('amid', 'funnel_1', 'funnel', 0, 3.45, 1.85, .60, 2.65, axis='y', sides=12, r2=.54, rot=(-8, 0, 0))
    L.cyl('amid', 'funnel_1_cap', 'rubber', 0, 4.72, 1.66, .57, .18, axis='y', sides=12, rot=(-8, 0, 0))
    L.solid(-.66, 2.25, 1.15, .66, 4.80, 2.55)
    _torpedo_bank(L, 'amid', mdeck, -0.85, tubes=3)

    L.box('amid', 'boiler_2', 'super', -1.08, mdeck, -4.35, 1.08, 2.25, -2.15, solid=True)
    L.cyl('amid', 'funnel_2', 'funnel', 0, 3.35, -3.25, .52, 2.45, axis='y', sides=12, r2=.47, rot=(-8, 0, 0))
    L.cyl('amid', 'funnel_2_cap', 'rubber', 0, 4.52, -3.42, .50, .18, axis='y', sides=12, rot=(-8, 0, 0))
    L.solid(-.60, 2.25, -3.9, .60, 4.6, -2.6)
    _torpedo_bank(L, 'amid', mdeck, -5.65, tubes=3)

    # Walkable aft engine room + aft gun platform
    atop = 3.12
    add_walkable_room(L, 'aft', 'eng_room', -1.32, mdeck, -10.85, 1.32, atop, -7.05,
                      floor_mat='grating', door_aft=True, portholes_z=(-9.8, -8.2))
    L.cyl('aft', 'turbine', 'engine', 0, mdeck + .62, -9.0, .35, 1.8, axis='z', sides=10, cap='brass')
    L.solid(-.38, mdeck, -9.9, .38, mdeck + 1.05, -8.1)
    add_ladder(L, 'aft', -.92, mdeck, atop, -10.88, face='aft')

    add_bow_anchor_gear(L, fdeck + .20, 12.0, 13.3, x_anchor=-.46)
    add_screws_and_rudders(L, -.92, -12.8, -.68, -13.7, prop_spread=.72, prop_r=.48)

    # 3x 10.5 cm naval guns (bow, aft deckhouse, quarterdeck) + 2x AA
    build_naval_turret(L, 'SECONDARY', (0, fdeck + .08, 9.65), barrels=1, length=2.15, axis=.45, arc=(-145, 145), elev=(-6, 35), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -8.95), barrels=1, length=2.15, axis=.45, arc=(38, 322), elev=(-6, 35), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, mdeck, -12.55), barrels=1, length=2.15, axis=.45, arc=(32, 328), elev=(-6, 35), style='shield')
    build_naval_turret(L, 'LIGHT', (0, 2.25, -2.55), barrels=2, spacing=.16, length=1.25, axis=.48, arc=(-180, 180), elev=(-5, 80), style='aa', seat_back=.56)

    for side in (-1, 1):
        L.station('ladder', (side * 1.95, .60, -10.2), (side * 1.45, mdeck + .03, -10.2))
    L.station('fuel', (.82, mdeck + 1.0, -8.8))
    L.station('repair', (-.42, mdeck + .9, -9.2))
    L.station('info', (0, fdeck + 1.1, 3.30))

    physics = dict(id=L.id, category='military', year=1942, length=29.0, beam=3.85, draft=1.42, height=10.0,
                   mass=480, maxSpeed=.41, reverseSpeed=.16, accel=.0030, turnRate=.62, fuel=46000, burn=1.9,
                   fuelKind='oil', health=420, cargoRows=2, wake=1.25)
    return L, physics


# ---------------------------------------------------------------------------------------------- 4. S-100 Schnellboot (1943)
def s100():
    L = Layout('de_s100')
    # Pale Schnellbootweiss hull with dark grey wood/canvas deck and red-brown bottom
    standard_naval_palette(L, hull_col='#cfd5da', boot_col='#7c2c23', stripe_col='#394046',
                           super_col='#c2c9cf', deck_col='#706b60', steel_col='#555b60')
    keel, mdeck, fdeck, fbreak = -1.15, 0.95, 1.38, 1.2
    widths = [(-8.0, 1.18), (-6.8, 1.42), (-4.0, 1.58), (fbreak, 1.60),
              (3.6, 1.48), (5.6, 1.12), (7.0, .58), (7.8, .16), (8.0, .04)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      stern_cut=1.8, bow_cut=2.4, flare_from=2.5, flare=1.10, rail_h=0.58)

    # Characteristic S-100 recessed bow torpedo tube fairings integrated into the forecastle sides!
    for side in (-1, 1):
        L.cyl('hull', 'bow_torp_tube', 'super', side * .72, 1.16, 4.15, .24, 5.2, axis='z', sides=10, cap='metal')
        L.box('hull', 'torp_door', 'metal', side * .72 - .22, .94, 6.65, side * .72 + .22, 1.38, 6.82)

    # Armoured Kalotte skullcap bridge + walkable low cabin (z = -1.8 .. +2.2)
    add_walkable_room(L, 'bridge', 'kalotte_cabin', -1.12, mdeck, -1.85, 1.12, 3.05, 1.20,
                      floor_mat='wooddeck', roof_mat='super', door_aft=True, windows_front=True)
    # Domed armoured Kalotte brow & sloping glacis plates forward of bridge
    L.box('bridge', 'kalotte_dome', 'super', -.98, 2.92, -.85, .98, 3.30, 1.15, solid=True)
    L.box('bridge', 'kalotte_glacis', 'super', -1.04, fdeck, 1.15, 1.04, 2.98, 2.35, rot=(26, 0, 0), origin=(0, fdeck, 1.85))
    add_helm_console(L, 'bridge', 0, mdeck, 0.45)

    # Amidships engine casing skylights & reload torpedo chocks
    L.box('amid', 'engine_hatch', 'super_dark', -.86, mdeck, -5.05, .86, mdeck + .55, -2.15, solid=True)
    for z in (-4.4, -3.5, -2.6):
        L.box('amid', 'vent_cowl', 'metal', -.65, mdeck + .55, z - .15, .65, mdeck + .74, z + .15)
    # Stern smoke canisters & depth charges
    for side in (-1, 1):
        L.cyl('deckgear', 'smoke_drum', 'super_dark', side * .95, mdeck + .24, -7.25, .18, .48, axis='z', sides=10)

    # Triple high-speed screws + Lürssen effect triple rudders
    add_screws_and_rudders(L, -.74, -7.05, -.58, -7.65, prop_spread=.58, triple=True, prop_r=.38)
    add_bow_anchor_gear(L, fdeck, 5.2, 7.1, x_anchor=-.32)

    # Forward 2 cm Drehkranz bow turret + aft 3.7 cm Flak
    build_naval_turret(L, 'LIGHT', (0, fdeck, 4.15), barrels=1, length=1.25, axis=.44, arc=(-140, 140), elev=(-5, 78),
                       style='aa', seat_back=.55)
    build_naval_turret(L, 'LIGHT', (0, mdeck, -5.95), barrels=1, length=1.55, axis=.52, arc=(30, 330), elev=(-5, 80),
                       style='aa', seat_back=.60)

    for side in (-1, 1):
        L.station('ladder', (side * 1.66, .55, -5.6), (side * 1.15, mdeck + .03, -5.6))
    L.station('cargo', (-.75, mdeck + .65, -.5))
    L.station('fuel', (.65, mdeck + .6, -3.6))
    L.station('repair', (-.65, mdeck + .6, -3.6))
    L.station('info', (0, mdeck + 1.2, -1.90))

    physics = dict(id=L.id, category='military', year=1943, length=16.0, beam=3.2, draft=1.15, height=4.4,
                   mass=160, maxSpeed=.48, reverseSpeed=.18, accel=.0042, turnRate=.88, fuel=22000, burn=1.4,
                   fuelKind='oil', health=210, cargoRows=1, wake=1.30)
    return L, physics


# ---------------------------------------------------------------------------------------------- 5. M-class Minesweeper M-1935 (1938)
def m1935():
    L = Layout('de_m1935')
    standard_naval_palette(L, hull_col='#7e8790', boot_col='#752820', stripe_col='#22262a',
                           super_col='#9099a2', steel_col='#484f55')
    keel, mdeck, fdeck, fbreak = -1.45, 1.05, 1.68, 2.4
    widths = [(-13.0, .95), (-11.8, 1.48), (-9.6, 1.82), (-5.5, 1.98),
              (fbreak, 2.00), (6.0, 1.86), (9.0, 1.42), (11.2, .80), (12.5, .26), (13.0, .04)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      flare_from=4.5, flare=1.12, atlantic_sheer=0.26, boarding_z=(-9.8, -7.8))

    # Forward accommodation & bridge
    add_walkable_room(L, 'super', 'crew_house', -1.38, fdeck, 2.55, 1.38, 3.74, 6.45,
                      door_aft=True, portholes_z=(3.8, 5.2))
    L.box('super', 'fcle_step_c', 'grating', -.55, mdeck, 2.05, .55, mdeck + .32, 2.60, solid=True)
    L.box('super', 'store_locker', 'metal', -1.16, fdeck, 3.6, -.48, fdeck + .95, 5.0, solid=True)
    L.station('cargo', (-.82, fdeck + .85, 4.3))

    by0, by1 = 3.74, 5.82
    add_walkable_room(L, 'bridge', 'wheelhouse', -1.24, by0, 3.65, 1.24, by1, 6.25,
                      door_aft=True, windows_front=True)
    add_helm_console(L, 'bridge', 0, by0, 5.60)
    add_ladder(L, 'bridge', -1.06, mdeck, by0, 2.52, face='aft')
    L.cyl('masts', 'foremast', 'super_dark', 0, by1 + 2.0, 3.55, .11, 4.0, axis='y', sides=8, r2=.05)
    L.box('masts', 'fore_yard', 'metal', -1.45, by1 + 2.9, 3.51, 1.45, by1 + 2.97, 3.58)

    # Twin upright funnels + walkable engine room (-6.2 .. -0.4)
    atop = 3.16
    add_walkable_room(L, 'amid', 'boiler_eng', -1.32, mdeck, -6.25, 1.32, atop, 2.05,
                      floor_mat='grating', door_aft=True, door_stbd=-3.8, portholes_z=(-5.0, -2.0, .4))
    for fz, fh in ((0.65, 2.65), (-2.15, 2.45)):
        L.cyl('amid', 'funnel', 'funnel', 0, atop + fh * .5, fz, .54, fh, axis='y', sides=12, r2=.50)
        L.cyl('amid', 'funnel_cap', 'rubber', 0, atop + fh, fz, .51, .16, axis='y', sides=12)
        L.solid(-.58, atop, fz - .58, .58, atop + fh + .1, fz + .58)
    for side in (-1, 1):
        add_lifeboat(L, 'amid', side * 1.62, atop + .12, -0.8, length=2.6, half_w=.34, deck_y=mdeck)
    add_ladder(L, 'amid', -.95, mdeck, atop, -6.28, face='aft')
    L.cyl('aft', 'steam_engine', 'engine', 0, mdeck + .62, -4.2, .36, 1.8, axis='z', sides=10, cap='brass')
    L.solid(-.40, mdeck, -5.2, .40, mdeck + 1.05, -3.2)

    # Signature minesweeping gear on quarterdeck: cable drum winch, orange Otter paravane floats & stern A-frame gantry!
    L.cyl('deckgear', 'sweep_winch', 'metal', 0, mdeck + .45, -7.75, .36, 1.35, axis='x', sides=12)
    L.solid(-.72, mdeck, -8.15, .72, mdeck + .85, -7.35)
    for side in (-1, 1):
        L.cyl('deckgear', 'otter_float', 'red', side * 1.32, mdeck + .30, -10.2, .18, 1.45, axis='z', sides=10, r2=.09, cap='white')
        L.box('deckgear', 'a_frame_leg', 'metal', side * .85 - .06, mdeck, -12.65, side * .85 + .06, mdeck + 2.15, -12.53,
              rot=(-16, 0, side * 14), origin=(side * .85, mdeck, -12.6))
    L.box('deckgear', 'a_frame_cross', 'metal', -.62, mdeck + 1.92, -13.18, .62, mdeck + 2.04, -13.06)

    add_bow_anchor_gear(L, fdeck + .18, 10.6, 11.8, x_anchor=-.46)
    add_screws_and_rudders(L, -.92, -11.6, -.68, -12.35, prop_spread=.68, prop_r=.46)

    # 2x 10.5 cm guns (bow forecastle & aft shelter roof) + 1x twin AA
    build_naval_turret(L, 'SECONDARY', (0, fdeck + .08, 8.35), barrels=1, length=2.15, axis=.46, arc=(-145, 145), elev=(-6, 35), style='shield')
    build_naval_turret(L, 'SECONDARY', (0, atop, -4.85), barrels=1, length=2.15, axis=.46, arc=(38, 322), elev=(-6, 35), style='shield')
    build_naval_turret(L, 'LIGHT', (0, mdeck, -9.45), barrels=2, spacing=.16, length=1.25, axis=.50, arc=(25, 335), elev=(-5, 80), style='aa', seat_back=.56)

    for side in (-1, 1):
        L.station('ladder', (side * 2.02, .60, -8.8), (side * 1.48, mdeck + .03, -8.8))
    L.station('fuel', (.85, mdeck + 1.0, -4.4))
    L.station('repair', (-.45, mdeck + .9, -4.8))
    L.station('info', (0, fdeck + 1.1, 2.50))

    physics = dict(id=L.id, category='military', year=1938, length=26.0, beam=4.0, draft=1.45, height=9.8,
                   mass=440, maxSpeed=.30, reverseSpeed=.13, accel=.0024, turnRate=.58, fuel=42000, burn=1.5,
                   fuelKind='coal', health=400, cargoRows=2, wake=1.15)
    return L, physics


# ---------------------------------------------------------------------------------------------- 6. Vorpostenboot Coastal Patrol (1939)
def vorpostenboot():
    L = Layout('de_vorpostenboot')
    # Dark Kriegsmarine North Sea slate-grey hull & superstructure
    standard_naval_palette(L, hull_col='#49525b', boot_col='#74271f', stripe_col='#1d2125',
                           super_col='#5c6670', steel_col='#3d4349', funnel_col='#525b64')
    keel, mdeck, fdeck, fbreak = -1.55, 1.05, 1.65, 3.6
    widths = [(-10.0, 1.25), (-8.8, 1.78), (-6.4, 2.08), (-2.0, 2.20),
              (fbreak, 2.18), (6.0, 1.82), (8.0, 1.15), (9.4, .44), (10.0, .05)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      stern_cut=2.5, bow_cut=2.8, flare_from=4.2, flare=1.14,
                      bulwark=True, rail_h=0.72, boarding_z=(-7.0, -5.0))

    # Walkable aft machinery & crew deckhouse (-7.4 .. +0.8) + raised wheelhouse above forward end
    atop = 3.22
    add_walkable_room(L, 'super', 'patrol_house', -1.42, mdeck, -7.25, 1.42, atop, 0.85,
                      floor_mat='wooddeck', door_fwd=True, door_stbd=-4.8, portholes_z=(-6.0, -3.0, -.6))
    L.box('super', 'boiler_block', 'engine', -.45, mdeck, -4.4, .45, mdeck + 1.15, -2.0, solid=True)
    L.box('super', 'sea_chest', 'wood', .58, mdeck, -6.8, 1.18, mdeck + .85, -5.4, solid=True)
    L.station('cargo', (.85, mdeck + .80, -6.1))
    L.station('fuel', (.75, mdeck + 1.0, -3.2))
    L.station('repair', (-.45, mdeck + 1.0, -3.2))

    by0, by1 = atop, atop + 2.08
    add_walkable_room(L, 'bridge', 'wheelhouse', -1.25, by0, -1.55, 1.25, by1, 1.05,
                      door_aft=True, windows_front=True)
    add_helm_console(L, 'bridge', 0, by0, 0.40)
    add_ladder(L, 'bridge', -1.02, mdeck, atop, -7.28, face='aft')

    # Tall slender stovepipe trawler steam funnel + aft AA bandstand
    L.cyl('amid', 'stovepipe_funnel', 'funnel', 0, atop + 1.75, -3.25, .48, 3.5, axis='y', sides=12, r2=.44)
    L.cyl('amid', 'funnel_cap', 'rubber', 0, atop + 3.52, -3.25, .46, .16, axis='y', sides=12)
    L.solid(-.52, atop, -3.78, .52, atop + 3.6, -2.72)
    for side in (-1, 1):
        add_lifeboat(L, 'amid', side * 1.62, atop + .12, -3.3, length=2.4, half_w=.34, deck_y=mdeck)

    # Raised circular bow 8.8 cm gun bandstand platform over forecastle + foremast
    L.cyl('super', 'bow_bandstand_post', 'super_dark', 0, fdeck + .42, 6.25, .62, .84, axis='y', sides=12)
    L.cyl('super', 'bow_bandstand_deck', 'grating', 0, fdeck + .86, 6.25, 1.08, .14, axis='y', sides=14)
    L.solid(-.95, fdeck, 5.35, .95, fdeck + .93, 7.15)
    L.station('ladder', (1.05, fdeck + .5, 5.5), (.65, fdeck + .95, 5.7))

    L.cyl('masts', 'foremast', 'wood', 0, fdeck + 3.2, 2.85, .09, 6.4, axis='y', sides=8, r2=.05)
    L.cyl('masts', 'mizzen', 'wood', 0, atop + 2.1, -6.65, .08, 4.2, axis='y', sides=8, r2=.05)

    add_bow_anchor_gear(L, fdeck + .18, 8.2, 9.1, x_anchor=-.48)
    add_screws_and_rudders(L, -.95, -8.75, -.72, -9.45, prop_spread=0.0, prop_r=.52)

    # Forward 8.8 cm gun on raised bow bandstand + aft 2 cm Flak on deckhouse roof
    build_naval_turret(L, 'SECONDARY', (0, fdeck + .93, 6.25), barrels=1, length=2.05, axis=.46,
                       arc=(-150, 150), elev=(-6, 32), style='shield')
    build_naval_turret(L, 'LIGHT', (0, atop, -5.65), barrels=1, length=1.35, axis=.50,
                       arc=(30, 330), elev=(-5, 80), style='aa', seat_back=.56)

    for side in (-1, 1):
        L.station('ladder', (side * 2.22, .65, -6.0), (side * 1.58, mdeck + .03, -6.0))
    L.station('info', (0, mdeck + 1.2, .92))

    physics = dict(id=L.id, category='military', year=1939, length=20.0, beam=4.4, draft=1.55, height=9.8,
                   mass=320, maxSpeed=.25, reverseSpeed=.11, accel=.0022, turnRate=.62, fuel=34000, burn=1.2,
                   fuelKind='coal', health=340, cargoRows=2, wake=1.08)
    return L, physics


DESTROYERS_PATROL = {
    'de_z17_1936': z17_1936,
    'de_z23_1936a': z23_1936a,
    'de_t22_1939': t22_1939,
    'de_s100': s100,
    'de_m1935': m1935,
    'de_vorpostenboot': vorpostenboot,
}
