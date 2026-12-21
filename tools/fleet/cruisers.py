"""German Heavy Cruisers, Panzerschiffe and Light Cruisers (48-59 blocks):
- de_admiral_hipper: Heavy cruiser Admiral Hipper (1939, 58 blocks, 4x2 20.3 cm, Atlantic bow, raked capped funnel, hangar & catapult)
- de_prinz_eugen: Heavy cruiser Prinz Eugen (1940, 59 blocks, Baltic splinter camo, sharper clipper bow, enclosed bridge Flak tubs, degaussing strake)
- de_admiral_graf_spee: Panzerschiff Admiral Graf Spee (1936, 52 blocks, 2x3 28 cm triple turrets, monolithic rectangular armoured tower bridge)
- de_deutschland: Panzerschiff Deutschland / Lützow (1933/1936, 52 blocks, tubular pole-tower bridge with cantilevered galleries, forward catapult)
- de_nuernberg: Light cruiser Nürnberg (1935, 50 blocks, 1 fwd + 2 aft 15 cm triple turrets, wide bridge, lateral funnel searchlight wings)
- de_leipzig: Light cruiser Leipzig (1931/1936, 48 blocks, compact bridge + tall tripod mast, clean funnel without lateral wings, 3x3 15 cm)
"""
from naval_build import Layout, build_naval_turret
from fleet.common import (standard_naval_palette, build_lofted_hull, add_walkable_room,
                          add_helm_console, add_ladder, add_lifeboat, add_floatplane_catapult,
                          add_boat_crane, add_screws_and_rudders, add_bow_anchor_gear)


def _cruiser_citadel_interiors(L, deck_y, fwd_z0, fwd_z1, aft_z0, aft_z1, half_w, wall_mat='super'):
    """Builds 3 distinct walkable deckhouse compartments (Forward Officer Quarters/Chartroom, Amidships Crew Mess,
    and Aft Turbine/Diesel Engine Control Room) with interior furnishings and stations."""
    h1 = deck_y + 2.25
    # 1. Forward Officer Quarters & Chartroom
    add_walkable_room(L, 'super', 'officer_qtr', -half_w, deck_y, fwd_z0, half_w, h1, fwd_z1,
                      wall_mat=wall_mat, roof_mat='wooddeck', door_aft=True,
                      portholes_z=(fwd_z0 + 1.4, (fwd_z0 + fwd_z1) * .5, fwd_z1 - 1.4))
    L.box('super', 'map_table', 'wood', -half_w + .25, deck_y, fwd_z1 - 2.2, -.45, deck_y + .84, fwd_z1 - .8, solid=True)
    L.box('super','bunk_base','wood',.58,deck_y,fwd_z0+1.04,half_w-.27,deck_y+.39,fwd_z0+3.17)
    L.box('super', 'officer_bunk', 'canvas', .55, deck_y + .38, fwd_z0 + 1.0, half_w - .25, deck_y + .50, fwd_z0 + 3.2, solid=True)
    L.box('super', 'cargo_vault', 'metal', -half_w + .25, deck_y, fwd_z0 + 1.0, -.55, deck_y + 1.15, fwd_z0 + 2.4, solid=True)
    L.station('cargo', (-half_w + .65, deck_y + .95, fwd_z0 + 1.7))

    # 2. Aft Machinery / Turbine Control Room
    add_walkable_room(L, 'aft', 'engine_ctrl', -half_w, deck_y, aft_z0, half_w, h1, aft_z1,
                      wall_mat=wall_mat, roof_mat='steeldeck', floor_mat='grating',
                      door_aft=True, door_port=(aft_z0 + aft_z1) * .5, door_stbd=(aft_z0 + aft_z1) * .5,
                      portholes_z=(aft_z0 + 1.3, aft_z1 - 1.3))
    mid_e = (aft_z0 + aft_z1) * .5
    L.box('aft','machinery_bed','metal',-.41,deck_y,mid_e-2,.41,deck_y+.39,mid_e+2)
    for dz in (-1.1,1.1):
        L.cyl('aft','header_drop','brass',.36,deck_y+1.21,mid_e+dz,.066,.88,sides=8)
    L.cyl('aft', 'main_turbine_1', 'engine', 0, deck_y + .72, mid_e + 1.1, .48, 2.0, axis='z', sides=12, cap='metal')
    L.cyl('aft', 'main_turbine_2', 'engine', 0, deck_y + .78, mid_e - 1.1, .54, 1.8, axis='z', sides=12, cap='brass')
    L.solid(-.55, deck_y, mid_e - 2.1, .55, deck_y + 1.32, mid_e + 2.1)
    L.cyl('aft', 'steam_header', 'brass', .36, deck_y + 1.65, mid_e, .08, (aft_z1 - aft_z0) * .7, axis='z', sides=8)
    L.station('fuel', (.85, deck_y + 1.05, mid_e - 1.4))
    L.station('repair', (-.85, deck_y + 1.05, mid_e - 1.4))
    return h1


# ---------------------------------------------------------------------------------------------- 1 & 2. Admiral Hipper & Prinz Eugen
def _hipper_family(id_name, year, half_len, camo_cols=None, eugen_details=False):
    L = Layout(id_name)
    standard_naval_palette(L, hull_col='#879099', boot_col='#772920', stripe_col='#22262a',
                           super_col='#98a1aa', deck_col='#aa8e60', steel_col='#4c5359', camo=camo_cols)
    wmat = 'super_camo' if camo_cols else 'super'
    keel, mdeck, fdeck, fbreak = -2.15, 1.45, 2.05, 8.5
    widths = [(-half_len, .85), (-half_len + 2.0, 1.85), (-half_len + 5.5, 2.75), (-16.0, 3.25), (-8.0, 3.40),
              (fbreak, 3.40), (15.5, 3.15), (21.0, 2.45), (25.2, 1.45), (half_len - 1.4, .45), (half_len, .05)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      stern_cut=5.0, bow_cut=5.2, flare_from=12.0, flare=1.16 if eugen_details else 1.12,
                      atlantic_sheer=0.58 if eugen_details else 0.45, deck_mat='wooddeck', fdeck_mat='wooddeck',
                      boarding_z=(-20.0, -17.0))

    if eugen_details:
        # External degaussing cable belt along Prinz Eugen's hull sides
        for side in (-1, 1):
            L.box('hull', 'degauss_cable', 'metal', side * 3.36, 1.15, -14.0, side * 3.45, 1.27, 8.4)

    # Walkable Forward Quarters (+3.0 .. +11.5) & Aft Engine Room (-15.5 .. -7.2), plus Bruno & Caesar superfiring barbettes
    L.box('super', 'fcle_step_mid', 'grating', -.75, mdeck, 7.9, .75, mdeck + .32, 8.55, solid=True)
    h1 = _cruiser_citadel_interiors(L, fdeck, 8.6, 14.8, -15.2, -7.8, 2.15, wall_mat=wmat)
    # Adjust aft engine room down to mdeck since aft_z is behind fbreak!
    # Wait: _cruiser_citadel_interiors placed aft room at fdeck! Notice aft_z0..-7.8 sits on mdeck (1.45), so let's add a
    # shelter deck pedestal (-2.25..2.25, mdeck..fdeck, -16.8..8.5) representing the cruiser's full-length amidships shelter deck!
    L.box('super', 'amid_casemate', wmat, -2.28, mdeck, -16.6, 2.28, fdeck + .02, 8.62, solid=True)
    add_ladder(L, 'super', -1.65, mdeck, fdeck, -16.64, face='aft')

    # Superfiring Bruno (+16.4) & Caesar (-17.4) pedestals
    L.box('super', 'bruno_barbette_house', wmat, -1.75, fdeck, 14.75, 1.75, 3.45, 18.2, solid=True)
    L.box('super', 'caesar_barbette_house', wmat, -1.75, mdeck, -19.2, 1.75, 2.85, -15.15, solid=True)

    # Armoured Pagoda Fore-Tower & Walkable Navigation Bridge (y = h1 .. h1 + 2.2)
    by0, by1 = h1, h1 + 2.18
    add_walkable_room(L, 'bridge', 'nav_bridge', -1.78, by0, 9.6, 1.78, by1, 13.8,
                      wall_mat=wmat, door_aft=True, windows_front=True)
    add_helm_console(L, 'bridge', 0, by0, 13.0)
    add_ladder(L, 'bridge', -1.45, fdeck, by0, 8.56, face='aft')
    for side in (-1, 1):
        L.box('bridge', 'wing', 'grating', side * 1.78, by0 - .14, 10.6, side * 2.95, by0 + .02, 12.8, solid=True)
        L.box('bridge', 'wing_wall', wmat, side * 2.80, by0 + .02, 10.6, side * 2.95, by0 + .96, 12.8, solid=True)
        if eugen_details:
            L.cyl('bridge', 'eugen_flak_tub', wmat, side * 2.55, by0 + .48, 10.1, .52, .96, axis='y', sides=10)
    # Upper armoured tower tiers & big 10.5 m stereocopic rangefinder cupola (Vormars)
    L.box('bridge', 'upper_conning', wmat, -1.22, by1, 10.1, 1.22, by1 + 2.15, 12.8, solid=True)
    L.cyl('bridge', 'vormars_tower', wmat, 0, by1 + 3.1, 11.3, .85, 2.0, axis='y', sides=12)
    L.cyl('bridge', 'vormars_director', 'turret', 0, by1 + 4.4, 11.3, .76, .85, axis='y', sides=12)
    L.cyl('bridge', 'vormars_rf', 'super_dark', 0, by1 + 4.5, 11.35, .16, 3.6, axis='x', sides=10, cap='white')
    L.cyl('masts', 'fore_topmast', 'super_dark', 0, by1 + 6.5, 10.6, .13, 4.6, axis='y', sides=8, r2=.06)
    L.box('masts', 'fore_yard', 'metal', -2.4, by1 + 7.2, 10.55, 2.4, by1 + 7.30, 10.65)

    # Massive Raked Silver-Capped Funnel + Flanking Aircraft Hangar + Catapult + Heavy Cranes
    L.box('amid', 'hangar_block', wmat, -2.05, fdeck, -2.8, 2.05, fdeck + 2.35, 7.6, solid=True)
    L.cyl('amid', 'main_funnel', 'funnel', 0, fdeck + 4.4, 3.8, 1.18, 4.4, axis='y', sides=16, r2=1.02, rot=(-11, 0, 0))
    L.cyl('amid', 'funnel_cap', 'metal', 0, fdeck + 6.55, 3.38, 1.06, .32, axis='y', sides=16, rot=(-11, 0, 0))
    L.solid(-1.2, fdeck + 2.35, 2.2, 1.2, fdeck + 6.7, 5.1)
    add_floatplane_catapult(L, 'amid', fdeck + .02, -4.85, span=5.8, with_plane=True)
    for side in (-1, 1):
        add_boat_crane(L, 'amid', side * 2.10, fdeck + 2.35, -1.6, boom_len=4.2, yaw_deg=-side * 160)
        add_lifeboat(L, 'amid', side * 2.68, fdeck + .18, 3.6, length=3.6, half_w=.46, deck_y=fdeck)
        add_lifeboat(L, 'amid', side * 2.68, fdeck + .18, -0.6, length=3.2, half_w=.42, deck_y=fdeck)

    # Aft director & tripod mainmast
    L.cyl('aft', 'aft_director', 'turret', 0, h1 + .65, -9.4, .68, 1.3, axis='y', sides=12)
    L.cyl('aft', 'aft_rf', 'super_dark', 0, h1 + .95, -9.4, .14, 3.1, axis='x', sides=8, cap='white')
    L.cyl('masts', 'mainmast', 'super_dark', 0, h1 + 3.6, -8.1, .14, 7.2, axis='y', sides=10, r2=.06, rot=(-5, 0, 0))
    L.box('masts', 'main_yard', 'metal', -2.1, h1 + 5.2, -8.28, 2.1, h1 + 5.30, -8.18)

    add_bow_anchor_gear(L, fdeck + .35, half_len - 4.2, half_len - 2.0, x_anchor=-.86)
    add_screws_and_rudders(L, -1.45, -half_len + 2.8, -1.05, -half_len + 1.2, prop_spread=1.35, triple=True, prop_r=.66)

    # 4x2 20.3 cm SK C/34 twin main turrets (Anton, Bruno, Caesar, Dora) + 4x2 10.5 cm heavy AA wing mounts
    build_naval_turret(L, 'MEDIUM', (0, fdeck + .12, 21.2), barrels=2, spacing=.64, length=3.65, axis=.68, arc=(-145, 145), elev=(-6, 35), style='turret')
    build_naval_turret(L, 'MEDIUM', (0, 3.45, 16.4), barrels=2, spacing=.64, length=3.65, axis=.68, arc=(-145, 145), elev=(-6, 35), style='turret')
    build_naval_turret(L, 'MEDIUM', (0, 2.85, -17.4), barrels=2, spacing=.64, length=3.65, axis=.68, arc=(36, 324), elev=(-6, 35), style='turret')
    build_naval_turret(L, 'MEDIUM', (0, mdeck, -22.4), barrels=2, spacing=.64, length=3.65, axis=.68, arc=(32, 328), elev=(-6, 35), style='turret')
    for side, arc in ((1, (15, 165)), (-1, (-165, -15))):
        build_naval_turret(L, 'SECONDARY', (side * 2.45, fdeck, 6.2), barrels=2, spacing=.36, length=2.15, axis=.50, arc=arc, elev=(-6, 65), style='shield')
        build_naval_turret(L, 'SECONDARY', (side * 2.45, fdeck, -11.2), barrels=2, spacing=.36, length=2.15, axis=.50, arc=arc, elev=(-6, 65), style='shield')

    for side in (-1, 1):
        L.station('ladder', (side * 3.42, .75, -18.5), (side * 2.75, mdeck + .03, -18.5))
    L.station('ladder', (-1.90, fdeck + 1.0, 14.7), (-1.45, 3.48, 15.2))
    L.station('ladder', (-1.90, mdeck + 1.0, -19.25), (-1.45, 2.88, -18.7))
    L.station('info', (0, fdeck + 1.2, 8.55))

    physics = dict(id=L.id, category='military', year=year, length=half_len * 2.0, beam=6.8, draft=2.15, height=16.5,
                   mass=1650, maxSpeed=.35, reverseSpeed=.14, accel=.0019, turnRate=.36, fuel=135000, burn=4.2,
                   fuelKind='oil', health=1350, cargoRows=4, wake=1.70)
    return L, physics


def admiral_hipper():
    return _hipper_family('de_admiral_hipper', 1939, 29.0, camo_cols=None, eugen_details=False)


def prinz_eugen():
    return _hipper_family('de_prinz_eugen', 1940, 29.5,
                          camo_cols=('#8a939c', '#2e343a', '#e6e8ea'), eugen_details=True)


# ---------------------------------------------------------------------------------------------- 3 & 4. Graf Spee & Deutschland
def _panzerschiff(id_name, year, monolithic_tower=True):
    L = Layout(id_name)
    standard_naval_palette(L, hull_col='#848d96' if monolithic_tower else '#919aa2',
                           boot_col='#762820', stripe_col='#22262a',
                           super_col='#969fa8' if monolithic_tower else '#a6aeb6',
                           deck_col='#a88c5e', steel_col='#4b5258')
    keel, mdeck, fdeck, fbreak = -2.10, 1.42, 1.98, 6.0
    half_len = 26.0
    widths = [(-26.0, .95), (-24.2, 2.05), (-20.5, 2.85), (-14.0, 3.32), (-6.0, 3.42),
              (fbreak, 3.42), (13.5, 3.10), (19.0, 2.32), (23.2, 1.28), (25.2, .42), (26.0, .05)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      stern_cut=4.6, bow_cut=4.8, flare_from=10.5, flare=1.12,
                      atlantic_sheer=0.38 if monolithic_tower else 0.18,
                      deck_mat='wooddeck', fdeck_mat='wooddeck', boarding_z=(-18.0, -15.0))

    L.box('super', 'casemate_deck', 'super', -2.35, mdeck, -13.8, 2.35, fdeck + .02, 6.1, solid=True)
    add_ladder(L, 'super', -1.72, mdeck, fdeck, -13.84, face='aft')
    h1 = _cruiser_citadel_interiors(L, fdeck, 5.2, 11.6, -13.4, -6.2, 2.12)

    by0, by1 = h1, h1 + 2.16
    add_walkable_room(L, 'bridge', 'nav_bridge', -1.82, by0, 6.4, 1.82, by1, 10.8,
                      door_aft=True, windows_front=True)
    add_helm_console(L, 'bridge', 0, by0, 10.0)
    add_ladder(L, 'bridge', -1.48, fdeck, by0, 5.16, face='aft')

    if monolithic_tower:
        # Admiral Graf Spee's unmistakable tall rectangular armoured slab tower!
        L.box('bridge', 'spee_monolith', 'super', -1.35, by1, 7.2, 1.35, by1 + 4.45, 9.8, solid=True)
        L.box('bridge', 'spee_gallery_1', 'grating', -2.35, by1 + 1.65, 7.0, 2.35, by1 + 1.85, 10.1, solid=True)
        L.box('bridge', 'spee_gallery_2', 'grating', -1.95, by1 + 3.45, 7.1, 1.95, by1 + 3.65, 9.9, solid=True)
        L.cyl('bridge', 'spee_director_dome', 'turret', 0, by1 + 5.15, 8.5, .92, 1.4, axis='y', sides=14)
        L.cyl('bridge', 'spee_giant_rf', 'super_dark', 0, by1 + 5.35, 8.55, .18, 4.4, axis='x', sides=10, cap='white')
        L.cyl('masts', 'spee_topmast', 'super_dark', 0, by1 + 7.2, 7.6, .11, 3.6, axis='y', sides=8, r2=.05)
        cat_z = -3.6
    else:
        # Deutschland / Lützow's distinctive heavy tubular pole-mast bridge tower with open circular galleries!
        L.cyl('bridge', 'deu_tube_mast', 'super', 0, by1 + 2.6, 8.4, .58, 5.2, axis='y', sides=12, r2=.46)
        for side in (-1, 1):
            L.cyl('bridge', 'deu_tripod_leg', 'super_dark', side * .92, by1 + 2.2, 7.5, .16, 4.6, axis='y', sides=8, rot=(9, 0, side * 11))
        L.cyl('bridge', 'deu_obs_platform', 'grating', 0, by1 + 2.35, 8.4, 1.55, .20, axis='y', sides=12)
        L.cyl('bridge', 'deu_top_cupola', 'turret', 0, by1 + 5.5, 8.4, .88, 1.1, axis='y', sides=12)
        L.cyl('bridge', 'deu_rf', 'super_dark', 0, by1 + 5.6, 8.4, .17, 4.2, axis='x', sides=10, cap='white')
        cat_z = 2.6  # Deutschland mounted its catapult forward of the funnel!

    # Single upright MAN diesel exhaust funnel + catapult + heavy crane
    fz = -0.4 if monolithic_tower else -1.6
    L.box('amid', 'diesel_casing', 'super', -1.85, fdeck, fz - 2.2, 1.85, fdeck + 1.85, fz + 2.2, solid=True)
    L.cyl('amid', 'diesel_funnel', 'funnel', 0, fdeck + 3.85, fz, 1.05, 4.1, axis='y', sides=14, r2=.96, rot=(-4, 0, 0))
    L.box('amid', 'funnel_flat_cap', 'rubber', -1.02, fdeck + 5.82, fz - 1.15, 1.02, fdeck + 6.08, fz + .98)
    L.solid(-1.1, fdeck + 1.85, fz - 1.1, 1.1, fdeck + 6.1, fz + 1.1)
    add_floatplane_catapult(L, 'amid', fdeck + .02, cat_z, span=5.6, with_plane=True)
    add_boat_crane(L, 'amid', -1.95, fdeck + 1.85, fz - 1.5, boom_len=4.4, yaw_deg=155)
    for side in (-1, 1):
        add_lifeboat(L, 'amid', side * 2.68, fdeck + .18, fz + .4, length=3.5, half_w=.45, deck_y=fdeck)

    L.cyl('masts', 'mainmast', 'super_dark', 0, h1 + 3.2, -7.2, .13, 6.4, axis='y', sides=10, r2=.06)
    add_bow_anchor_gear(L, fdeck + (.28 if monolithic_tower else .10), 22.0, 23.8, x_anchor=-.84)
    add_screws_and_rudders(L, -1.42, -23.4, -1.02, -24.8, prop_spread=1.25, prop_r=.64)

    # Signature Panzerschiff armament: 2x3 28 cm SK C/28 TRIPLE HEAVY TURRETS + 4x1 15 cm side casemate shields + 2x2 AA!
    build_naval_turret(L, 'HEAVY', (0, fdeck + .10, 16.6), barrels=3, spacing=.66, length=4.35, axis=.78,
                       arc=(-145, 145), elev=(-6, 36), style='turret')
    build_naval_turret(L, 'HEAVY', (0, mdeck, -18.4), barrels=3, spacing=.66, length=4.35, axis=.78,
                       arc=(35, 325), elev=(-6, 36), style='turret')
    for side, arc in ((1, (18, 162)), (-1, (-162, -18))):
        for sz in (3.2, -5.2):
            build_naval_turret(L, 'SECONDARY', (side * 2.52, fdeck, sz), barrels=1, length=2.55, axis=.48,
                               arc=arc, elev=(-5, 32), style='shield')
    build_naval_turret(L, 'LIGHT', (0, h1, -9.8), barrels=2, spacing=.24, length=1.65, axis=.52,
                       arc=(35, 325), elev=(-5, 78), style='aa', seat_back=.65)

    for side in (-1, 1):
        L.station('ladder', (side * 3.44, .75, -16.5), (side * 2.75, mdeck + .03, -16.5))
    L.station('info', (0, fdeck + 1.2, 5.15))

    physics = dict(id=L.id, category='military', year=year, length=52.0, beam=6.8, draft=2.10, height=16.2,
                   mass=1520, maxSpeed=.32, reverseSpeed=.13, accel=.0019, turnRate=.38, fuel=145000, burn=3.6,
                   fuelKind='oil', health=1420, cargoRows=4, wake=1.65)
    return L, physics


def admiral_graf_spee():
    return _panzerschiff('de_admiral_graf_spee', 1936, monolithic_tower=True)


def deutschland():
    return _panzerschiff('de_deutschland', 1936, monolithic_tower=False)


# ---------------------------------------------------------------------------------------------- 5 & 6. Nürnberg & Leipzig
def _light_cruiser(id_name, year, half_len, nuernberg_style=True):
    L = Layout(id_name)
    standard_naval_palette(L, hull_col='#8d969f', boot_col='#782a22', stripe_col='#24282c',
                           super_col='#9ea7b0', deck_col='#a98d60', steel_col='#4d545a')
    keel, mdeck, fdeck, fbreak = -1.85, 1.28, 1.85, 5.0
    hb = 3.0 if nuernberg_style else 2.9
    widths = [(-half_len, .75), (-half_len + 2.0, 1.65), (-half_len + 5.5, 2.42), (-12.0, hb - .08), (-5.0, hb),
              (fbreak, hb), (12.5, hb - .25), (17.5, 2.05), (21.5, 1.12), (half_len - 1.2, .35), (half_len, .05)]
    build_lofted_hull(L, widths, keel, mdeck, fdeck=fdeck, fbreak=fbreak,
                      stern_cut=4.2, bow_cut=4.6, flare_from=10.0, flare=1.12,
                      atlantic_sheer=0.30, deck_mat='wooddeck', fdeck_mat='wooddeck',
                      boarding_z=(-15.5, -13.0))

    L.box('super', 'shelter_deck', 'super', -2.05, mdeck, -11.5, 2.05, fdeck + .02, 5.1, solid=True)
    add_ladder(L, 'super', -1.52, mdeck, fdeck, -11.54, face='aft')
    h1 = _cruiser_citadel_interiors(L, fdeck, 4.8, 10.8, -11.2, -5.0, 1.88)

    by0, by1 = h1, h1 + 2.14
    bw = 1.75 if nuernberg_style else 1.48
    add_walkable_room(L, 'bridge', 'nav_bridge', -bw, by0, 5.8, bw, by1, 10.2,
                      door_aft=True, windows_front=True)
    add_helm_console(L, 'bridge', 0, by0, 9.4)
    add_ladder(L, 'bridge', -1.35, fdeck, by0, 4.76, face='aft')

    if nuernberg_style:
        # Nürnberg: broad boxy bridge block + lateral cantilevered searchlight wings flanking the funnel!
        for side in (-1, 1):
            L.box('bridge', 'nbg_wing', 'super', side * bw, by0, 6.8, side * (bw + 1.05), by0 + 1.1, 9.4, solid=True)
        L.cyl('bridge', 'nbg_tower', 'super', 0, by1 + 1.6, 7.8, .78, 3.2, axis='y', sides=12)
        L.cyl('bridge', 'nbg_director', 'turret', 0, by1 + 3.5, 7.8, .72, .75, axis='y', sides=12)
        L.cyl('masts', 'foremast', 'super_dark', 0, by1 + 5.4, 7.0, .12, 4.2, axis='y', sides=8, r2=.05)
    else:
        # Leipzig: compact stepped bridge + tall prominent tripod foremast rising from fdeck behind bridge
        L.cyl('bridge', 'lpz_director', 'turret', 0, by1 + .85, 8.2, .68, 1.7, axis='y', sides=12)
        L.cyl('masts', 'lpz_tripod', 'super_dark', 0, by1 + 3.4, 5.4, .15, 6.8, axis='y', sides=10, r2=.06)
        for side in (-1, 1):
            L.cyl('masts', 'lpz_leg', 'super_dark', side * .62, by1 + 1.6, 4.9, .09, 4.2, axis='y', sides=8, rot=(8, 0, side * 11))
    L.box('masts', 'fore_yard', 'metal', -2.1, by1 + 5.1, 6.95 if nuernberg_style else 5.35, 2.1, by1 + 5.18, 7.03 if nuernberg_style else 5.43)

    # Single large upright funnel (+ lateral cantilevered platforms on Nürnberg only!) + catapult & crane
    L.cyl('amid', 'cruiser_funnel', 'funnel', 0, fdeck + 3.4, 1.0, .96, 4.2, axis='y', sides=14, r2=.88, rot=(-5, 0, 0))
    L.cyl('amid', 'funnel_cap', 'rubber', 0, fdeck + 5.48, .82, .90, .24, axis='y', sides=14, rot=(-5, 0, 0))
    L.solid(-1.0, fdeck, -.1, 1.0, fdeck + 5.6, 2.1)
    if nuernberg_style:
        for side in (-1, 1):
            L.box('amid', 'funnel_wing', 'grating', side * .92, fdeck + 2.85, .1, side * 2.25, fdeck + 3.05, 1.9, solid=True)
            L.cyl('amid','lamp_stand','metal',side*1.85,fdeck+3.11,1,.09,.18)
            L.cyl('amid', 'wing_searchlight', 'metal', side * 1.85, fdeck + 3.35, 1.0, .22, .42, axis='z', sides=10, cap='white')

    add_floatplane_catapult(L, 'amid', fdeck + .02, -2.55, span=5.0, with_plane=True)
    add_boat_crane(L, 'amid', 1.75, fdeck, -1.1, boom_len=3.8, yaw_deg=-155)
    for side in (-1, 1):
        add_lifeboat(L, 'amid', side * 2.38, fdeck + .16, 2.4, length=3.1, half_w=.40, deck_y=fdeck)

    # Superfiring Caesar pedestal aft (-15.0 .. -11.5)
    L.box('aft', 'caesar_pedestal', 'super', -1.55, mdeck, -15.4, 1.55, 2.68, -11.45, solid=True)
    L.cyl('masts', 'mainmast', 'super_dark', 0, h1 + 2.7, -5.6, .12, 5.4, axis='y', sides=8, r2=.05)

    add_bow_anchor_gear(L, fdeck + .22, half_len - 3.6, half_len - 1.8, x_anchor=-.72)
    add_screws_and_rudders(L, -1.25, -half_len + 2.4, -.90, -half_len + 1.0, prop_spread=1.08, triple=True, prop_r=.56)

    # Signature German Light Cruiser battery: 1x3 15 cm forward + 2x3 15 cm aft (slightly offset on Leipzig/Nürnberg!) + 2x2 8.8 cm AA
    build_naval_turret(L, 'SECONDARY', (0, fdeck + .08, 15.6), barrels=3, spacing=.46, length=2.95, axis=.56,
                       arc=(-145, 145), elev=(-6, 36), style='turret')
    off_x = 0.24  # Characteristic German K/Leipzig/Nürnberg slight port/starboard echelon offset of aft triple turrets!
    build_naval_turret(L, 'SECONDARY', (off_x, 2.68, -13.5), barrels=3, spacing=.46, length=2.95, axis=.56,
                       arc=(36, 324), elev=(-6, 36), style='turret')
    build_naval_turret(L, 'SECONDARY', (-off_x, mdeck, -18.4), barrels=3, spacing=.46, length=2.95, axis=.56,
                       arc=(32, 328), elev=(-6, 36), style='turret')
    for side, arc in ((1, (15, 165)), (-1, (-165, -15))):
        build_naval_turret(L, 'LIGHT', (side * 1.95, fdeck, -7.8), barrels=2, spacing=.22, length=1.65, axis=.50,
                           arc=arc, elev=(-5, 78), style='aa', seat_back=.60)

    for side in (-1, 1):
        L.station('ladder', (side * (hb + .04), .70, -14.0), (side * (hb - .55), mdeck + .03, -14.0))
    L.station('ladder', (-1.62, mdeck + .9, -15.45), (-1.20, 2.70, -14.9))
    L.station('info', (0, fdeck + 1.2, 4.75))

    physics = dict(id=L.id, category='military', year=year, length=half_len * 2.0, beam=hb * 2.0, draft=1.85, height=14.6,
                   mass=1150, maxSpeed=.37, reverseSpeed=.15, accel=.0022, turnRate=.42, fuel=105000, burn=3.1,
                   fuelKind='oil', health=980, cargoRows=3, wake=1.55)
    return L, physics


def nuernberg():
    return _light_cruiser('de_nuernberg', 1935, 25.0, nuernberg_style=True)


def leipzig():
    return _light_cruiser('de_leipzig', 1936, 24.0, nuernberg_style=False)


CRUISERS = {
    'de_admiral_hipper': admiral_hipper,
    'de_prinz_eugen': prinz_eugen,
    'de_admiral_graf_spee': admiral_graf_spee,
    'de_deutschland': deutschland,
    'de_nuernberg': nuernberg,
    'de_leipzig': leipzig,
}
