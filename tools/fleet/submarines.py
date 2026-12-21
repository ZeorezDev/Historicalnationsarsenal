"""German U-boat collection (Phase 10): Type IIB, Type VIIC, Type IXC, Type XXI Elektroboot, Type XXIII Elektroboot.
Each submarine is individually sculpted with its historical hull form (single-hull, saddle-tank, flush double-hull,
or figure-8 streamlined Elektroboot), conning tower / fairwater, hydroplanes, periscopes and dry pressurized walkable
control compartments registered in L.rooms.
"""
import math
from naval_build import Layout, build_naval_turret, ring
from fleet.common import standard_naval_palette, interp_profile, add_screws_and_rudders


def _build_uboot_hull(L, widths, keel, casing_y, saddle_z=None, saddle_w=0.44, hull_mat='hull', deck_mat='grating'):
    """Lofts a rounded submarine pressure/outer hull with optional external Type VII saddle tanks and bow/stern hydroplanes."""
    z_min, z_max = widths[0][0], widths[-1][0]

    def w_at(z): return interp_profile(widths, z)

    secs = []
    for z, w in widths:
        k = keel
        if z < z_min + 3.2:
            k = keel + (z_min + 3.2 - z) / 3.2 * abs(keel) * .62
        elif z > z_max - 3.0:
            k = keel + (z - (z_max - 3.0)) / 3.0 * abs(keel) * .48
        mid_y = (k + casing_y) * .48
        deck_w = max(.05, w * .58)
        secs.append([z, [[0, k], [w * .55, k + .06], [w * .94, mid_y - .25], [w, mid_y + .15],
                         [w * .84, casing_y - .16], [deck_w, casing_y]]])
    L.lofts.append(dict(g='hull', n='pressure_hull', m=hull_mat, mb='boot', ms='stripe',
                        boot=-.18, stripe=.12, deck=deck_mat, sections=secs, cap=hull_mat))

    # Optional external saddle ballast tanks (characteristic of Type VII)
    if saddle_z is not None:
        sz0, sz1 = saddle_z
        s_pts = [(sz0, .02), (sz0 + 1.8, saddle_w * .75), ((sz0 + sz1) * .5, saddle_w),
                 (sz1 - 1.8, saddle_w * .75), (sz1, .02)]
        for side in (-1, 1):
            bsec = []
            for z, sw in s_pts:
                base_w = w_at(z) * .88
                bsec.append([z, [[0, -.55], [sw * .6, -.52], [sw, -.10], [sw * .85, .36], [0, .54]]])
            L.lofts.append(dict(g='hull', n=f'saddle_{"p" if side > 0 else "s"}', m=hull_mat, mb='boot', ms='stripe',
                                boot=-.18, stripe=.12, deck=None, sections=bsec, cap=hull_mat, ox=side * (w_at(0) * .74)))

    # Bow & stern diving hydroplanes + torpedo shutter recesses
    bw = w_at(z_max - 2.4)
    sw = w_at(z_min + 2.2)
    for side in (-1, 1):
        L.box('hull', 'bow_plane', 'super_dark', side * (bw * .65), -.42, z_max - 3.1,
              side * (bw + .58), -.32, z_max - 1.9)
        L.box('hull', 'stern_plane', 'super_dark', side * (sw * .55), -.55, z_min + 1.4,
              side * (sw + .62), -.45, z_min + 2.6)
        L.box('hull', 'torp_shutter', 'rubber', side * .28 - .10, -.55, z_max - 2.2,
              side * .28 + .10, -.15, z_max - .9)

    # Walkable casing deck collision solids (outside the central pressure-room trunk)
    czs = [p[0] for p in widths]
    for z0, z1 in zip(czs, czs[1:]):
        wm = max(.35, min(w_at(z0), w_at(z1)) * .85)
        L.solid(-wm, keel, z0, wm, casing_y, z1)
    return w_at


def _build_pressurized_control_room(L, rx0, rx1, rz0, rz1, casing_y, tower_z0, tower_z1, tower_top):
    """Builds an enclosed watertight submarine control compartment (floor below the waterline, ceiling inside the casing) with periscope, depth handwheels, bunks,
    gauges and conning-tower hatch ladder."""
    # Sink the compartment into the pressure hull. The casing is the roof.
    # Trim the original collision columns at both bulkheads, retaining the
    # walking surfaces outside. A continuous keel remains under the floor.
    cy = casing_y
    fy = cy - 2.07
    original, L.solids = L.solids, []
    for a,b,c,d,e,f in original:
        if b >= cy-.01 or f <= rz0 or c >= rz1:
            L.solid(a,b,c,d,e,f)
            continue
        if c < rz0: L.solid(a,b,c,d,e,rz0)
        if f > rz1: L.solid(a,b,rz1,d,e,f)
        if b<fy: L.solid(a,b,max(c,rz0),d,fy,min(f,rz1))
    # Vertical shoulders keep the curved casing clear of the inner walkway.
    shell = L.lofts[0]
    for z,section in shell['sections']:
        if rz0 - 2.6 <= z <= rz1 + 2.6:
            edge = max(section[3][0], rx1+.03)
            section[1] = [rx1*.85, min(section[1][1],fy-.08)]
            section[2] = [edge*.985, fy-.04]
            section[3] = [edge, cy*.18]
            section[4] = [edge*.97, cy-.13]
            section[5] = [max(rx1+.02, edge*.85), cy]
    for mesh in L.lofts:
        if mesh['n']=='fairwater_skirt':
            for _,sec in mesh['sections']:
                sec[0][1] = cy-.05
        if mesh['n'].startswith('saddle_'):
            mesh['ox'] = math.copysign(rx1+.28, mesh['ox'])
        if mesh['n']=='conning_shell':
            for _,sec in mesh['sections']:
                for pt in sec: pt[1] = max(cy-.065,pt[1])
    L.station('ladder',(0,cy+.42,rz0-.22),(0,tower_top+.04,tower_z0+.95))
    L.station('ladder',(0,tower_top+.22,tower_z0+.05),(0,cy+.04,rz0-.72))
    for idx,station in enumerate(L.stations):
        if station['kind']=='ladder' and station['to'][1] < cy+.1:
            station['to'][2] = rz0-.8
    L.station('seat_watch',(0,fy+1.05,rz0+1.07),(0,fy+.03,rz0+1.07))
    for x in (-.38,.38):
        L.box('hull','overhead_light','white',x-.06,cy-.15,rz0+.5,x+.06,cy-.115,rz1-.5)
    wt = 0.16
    # Outer pressure trunk blending smoothly with hull casing & conning tower
    L.box('hull', 'ctrl_floor', 'grating', rx0 + wt, fy - .04, rz0 + wt, rx1 - wt, fy, rz1 - wt, solid=True)
    L.box('hull', 'ctrl_wall_p', 'bulkhead', rx1 - wt, fy, rz0, rx1, cy - .10, rz1, solid=True)
    L.box('hull', 'ctrl_wall_s', 'bulkhead', rx0, fy, rz0, rx0 + wt, cy - .10, rz1, solid=True)
    L.box('hull', 'ctrl_wall_a', 'bulkhead', rx0, fy, rz0, rx1, cy - .10, rz0 + wt, solid=True)
    L.box('hull', 'ctrl_wall_f', 'bulkhead', rx0, fy, rz1 - wt, rx1, cy - .10, rz1, solid=True)
    # Ceiling over ends outside the conning-tower base; conning-tower deck seals the center
    if rz0 < tower_z0:
        L.box('hull', 'ctrl_ceil_a', 'hull', rx0 - .02, cy - .12, rz0 - .02, rx1 + .02, cy-.018, tower_z0 + .12, solid=True)
    if tower_z1 < rz1:
        L.box('hull', 'ctrl_ceil_f', 'hull', rx0 - .02, cy - .12, tower_z1 - .12, rx1 + .02, cy-.018, rz1 + .02, solid=True)
    L.box('tower', 'ctrl_ceil_mid', 'hull', rx0 - .02, cy - .12, tower_z0, rx1 + .02, cy-.017, tower_z1, solid=True)

    # Central attack periscope column, hydroplane dive wheels, depth gauge, bunks and torpedo inner doors
    pz = (tower_z0 + tower_z1) * .5 + .35
    L.cyl('tower', 'periscope_tube', 'metal', 0, (fy + tower_top + 1.55) * .5, pz, .08,
          (tower_top + 1.55 - fy), axis='y', sides=10, cap='brass')
    L.box('tower', 'periscope_handles', 'brass', -.32, fy + 1.36, pz - .22, .32, fy + 1.42, pz - .14)
    L.box('tower', 'periscope_eyepiece', 'rubber', -.10, fy + 1.34, pz - .26, .10, fy + 1.48, pz - .08)
    # Hydroplane wheels on port bulkhead
    for wz in (pz - .65, pz + .15):
        L.cyl('hull','valve_axis','brass',rx1-wt-.02,fy+1.15,wz,.046,.12,axis='x',sides=8)
        for ang in (0,60,120):
            L.box('hull','wheel_spoke','red',rx1-wt-.065,fy+1.13,wz-.22,rx1-wt-.035,fy+1.17,wz+.22,rot=(ang,0,0))
        ring(L, 'hull', 'dive_wheel', 'red', rx1 - wt - .05, fy + 1.15, wz, .22, .035, axis='x', n=10)
    # Depth & oxygen gauges on starboard bulkhead
    L.box('hull', 'depth_board', 'wood', rx0 + wt, fy + 1.05, pz - .65, rx0 + wt + .04, fy + 1.68, pz + .35)
    for gz in (pz - .40, pz + .10):
        L.cyl('hull', 'depth_dial', 'white', rx0 + wt + .05, fy + 1.38, gz, .13, .04, axis='x', sides=10)
    # Crew bunks forward & diesel/electric switchboard aft
    if rz1 - (pz + .7) > 1.2:
        L.box('hull', 'sub_bunk_lo', 'canvas', rx0 + wt - .01, fy + .36, pz + .75, rx0 + wt + .64, fy + .46, rz1 - wt - .15, solid=True)
        L.box('hull', 'sub_bunk_hi', 'canvas', rx0 + wt - .01, fy + 1.14, pz + .75, rx0 + wt + .64, fy + 1.24, rz1 - wt - .15)
        L.box('hull', 'sub_locker', 'metal', rx1 - wt - .58, fy, pz + .85, rx1 - wt - .02, fy + 1.05, rz1 - wt - .2, solid=True)
        L.station('cargo', (rx1 - wt - .35, fy + .85, (pz + .85 + rz1 - wt) * .5))
    else:
        L.box('hull', 'sub_locker', 'metal', rx1 - wt - .52, fy, rz0 + wt + .15, rx1 - wt - .02, fy + .95, rz0 + wt + .75, solid=True)
        L.station('cargo', (rx1 - wt - .30, fy + .80, rz0 + wt + .45))

    # Forward inner torpedo breech caps on forward bulkhead
    for side in (-1, 1):
        L.cyl('hull', 'torp_breech', 'brass', side * .38, fy + .82, rz1 - wt - .02, .18, .08, axis='z', sides=10)

    # Aft electric motor / diesel control panel
    L.box('hull', 'motor_switchboard', 'engine', -.45, fy, rz0 + wt, .45, fy + 1.35, rz0 + wt + .28, solid=True)
    L.station('fuel', (.35, fy + 1.0, rz0 + wt + .32))
    L.station('repair', (-.35, fy + 1.0, rz0 + wt + .32))
    L.station('helm', (0, fy + 1.38, pz - .15), (0, fy + .02, pz - .58))

    # Conning-tower hatch ladder (down from open bridge into dry control room, and up from control room to bridge)
    hz = tower_z0 + .48
    L.cyl('tower', 'hatch_coaming', 'metal', 0, tower_top + .06, hz, .36, .16, axis='y', sides=12, cap='rubber')
    L.cyl('tower', 'hatch_lid_open', 'super_dark', 0, tower_top + .38, hz - .32, .34, .08, axis='x', sides=12, rot=(78, 0, 0))
    for k in range(8):
        ry = fy + .24 + k * ((tower_top - fy - .3) / 7)
        L.box('tower', 'hatch_rung', 'metal', -.20, ry, hz - .32, .20, ry + .05, hz - .24)
    for lx in (-.20, .20):
        L.box('tower', 'hatch_rail', 'metal', lx - .03, fy, hz - .33, lx + .03, tower_top + .02, hz - .25)
    L.station('ladder', (0, tower_top + .25, hz), (0, fy + .03, hz + .35))
    L.station('ladder', (0, fy + 1.25, hz - .22), (0, tower_top + .04, hz + .42))

    # Register dry room box (includes a generous vertical margin up to conning tower floor)
    L.rooms.append([round(rx0, 3), round(fy - .15, 3), round(rz0, 3), round(rx1, 3), round(cy + .1, 3), round(rz1, 3)])


def _build_conning_tower(L, z0, z1, base_y, top_y, half_w, wintergarten_z0=None, wg_y=None, snorkel=False):
    """Builds a sculpted German U-boat conning tower (Turm) with rounded leading edge, bridge coaming, wind deflector & Wintergarten."""
    # Lofted streamlined conning tower shell
    mid_z = (z0 + z1) * .5
    t_pts = [(z0, .06), (z0 + .45, half_w * .78), (mid_z, half_w), (z1 - .65, half_w * .90),
             (z1 - .22, half_w * .52), (z1, .08)]
    tsec = [[z, [[0, base_y - .15], [w, base_y - .10], [w * .94, top_y]]] for z, w in t_pts]
    L.lofts.append(dict(g='tower', n='conning_shell', m='super', mb='super', ms='super',
                        boot=-99, stripe=-99, deck='grating', sections=tsec, cap='super'))
    L.solid(-half_w * .9, base_y, z0, half_w * .9, top_y, z1)

    # Bridge bulwark coaming & spray deflector around top of conning tower
    bw = half_w * .88
    L.box('tower', 'bridge_windscreen', 'super', -bw, top_y, z1 - .75, bw, top_y + .68, z1 - .58, solid=True)
    for side in (-1, 1):
        L.box('tower', 'bridge_side', 'super', side * (bw - .14), top_y, z0 + .35, side * bw, top_y + .64, z1 - .60, solid=True)
        L.box('tower', 'nav_light', 'red' if side > 0 else 'green', side * bw, top_y + .30, z1 - .95,
              side * (bw + .08), top_y + .50, z1 - .72)
    # Sky periscope & UZO torpedo sight pedestal on bridge
    L.cyl('tower', 'sky_periscope', 'metal', -.22, top_y + .95, z1 - 1.05, .06, 1.9, axis='y', sides=8, cap='brass')
    L.cyl('tower', 'uzo_column', 'brass', 0, top_y + .42, z1 - .82, .09, .84, axis='y', sides=8)
    if snorkel:
        L.cyl('tower', 'snorkel_mast', 'super_dark', .32, top_y + .85, z0 + .85, .11, 1.7, axis='y', sides=10, cap='rubber')

    # Optional stepped Wintergarten AA platform aft of the conning tower
    if wintergarten_z0 is not None and wg_y is not None:
        ww = half_w * 1.12
        L.box('tower', 'wg_support', 'super', -ww * .75, base_y - .1, wintergarten_z0 + .15, ww * .75, wg_y - .10, z0 + .35, solid=True)
        L.box('tower', 'wg_deck', 'grating', -ww, wg_y - .12, wintergarten_z0, ww, wg_y, z0 + .40, solid=True)
        for side in (-1, 1):
            L.box('tower', 'wg_rail_s', 'metal', side * (ww - .05), wg_y, wintergarten_z0, side * ww, wg_y + .65, z0 + .30, solid=True)
        L.box('tower', 'wg_rail_a', 'metal', -ww, wg_y, wintergarten_z0, ww, wg_y + .65, wintergarten_z0 + .06, solid=True)


# ---------------------------------------------------------------------------------------------- 1. Type IIB (1936)
def uboot_iib():
    L = Layout('de_uboot_iib')
    standard_naval_palette(L, hull_col='#7e878f', boot_col='#2c3136', stripe_col='#1e2226',
                           super_col='#8b949c', steel_col='#42484e')
    keel, casing = -1.45, 0.92
    widths = [(-9.5, .08), (-8.4, .52), (-6.4, .98), (-3.5, 1.32), (0.0, 1.40),
              (3.8, 1.30), (6.6, .92), (8.4, .44), (9.5, .06)]
    _build_uboot_hull(L, widths, keel, casing, saddle_z=None)
    _build_conning_tower(L, -1.35, 1.95, casing, 2.85, 0.76, wintergarten_z0=-2.85, wg_y=2.18)
    _build_pressurized_control_room(L, -1.06, 1.06, -2.6, 2.6, casing, -1.35, 1.95, 2.85)
    # Bow net-cutter teeth
    for k in range(4):
        z = 7.8 + k * .36
        L.box('deckgear', 'net_cutter', 'metal', -.04, casing, z, .04, casing + .32, z + .18, rot=(-25, 0, 0), origin=(0, casing, z))
    # Single 2 cm AA mount on Wintergarten
    build_naval_turret(L, 'LIGHT', (0, 2.18, -2.15), barrels=1, length=1.25, axis=.48, arc=(25, 335), elev=(-5, 78),
                       style='aa', seat_back=.55)
    add_screws_and_rudders(L, -.82, -8.75, -.72, -9.15, prop_spread=.42, prop_r=.42)
    L.station('ladder', (1.42, .45, -3.4), (.82, casing + .03, -3.4))
    L.station('ladder', (-1.42, .45, -3.4), (-.82, casing + .03, -3.4))
    L.station('info', (0, casing + 1.1, 2.02))
    L.station('anchor', (0, casing + .2, 7.0))
    L.pivots['anchor'] = [-.42, .45, 7.6]
    L.box('anchor', 'sub_anchor', 'metal', -.46, .05, 7.52, -.38, .50, 7.68)
    physics = dict(id=L.id, category='submarine', year=1936, length=19.0, beam=2.8, draft=1.45, height=4.9,
                   mass=260, maxSpeed=.24, reverseSpeed=.10, accel=.0022, turnRate=.68, fuel=28000, burn=.9,
                   fuelKind='oil', health=260, cargoRows=1, wake=.85, submarine=True, maxDepth=22.0, oxygen=3600)
    return L, physics


# ---------------------------------------------------------------------------------------------- 2. Type VIIC (1940)
def uboot_viic():
    L = Layout('de_uboot_viic')
    standard_naval_palette(L, hull_col='#7c858e', boot_col='#272c31', stripe_col='#1b1f23',
                           super_col='#8b949d', steel_col='#3f454b')
    keel, casing = -1.65, 1.02
    widths = [(-14.0, .08), (-12.4, .58), (-9.6, 1.15), (-5.8, 1.52), (0.0, 1.62),
              (5.8, 1.50), (9.8, 1.06), (12.4, .48), (14.0, .06)]
    _build_uboot_hull(L, widths, keel, casing, saddle_z=(-6.4, 5.6), saddle_w=0.42)
    _build_conning_tower(L, -1.65, 2.55, casing, 3.18, 0.88, wintergarten_z0=-3.65, wg_y=2.36)
    _build_pressurized_control_room(L, -1.24, 1.24, -4.4, 3.8, casing, -1.65, 2.55, 3.18)
    # Jumping wire / antenna cable from bow over conning tower to stern
    L.cyl('deckgear', 'jump_wire_f', 'metal', 0, 2.25, 7.6, .025, 10.6, axis='z', sides=6, rot=(12, 0, 0))
    L.cyl('deckgear', 'jump_wire_a', 'metal', 0, 2.10, -7.4, .025, 8.2, axis='z', sides=6, rot=(-13, 0, 0))
    # 8.8 cm SK C/35 deck gun forward of conning tower + 2 cm twin Flak on Wintergarten
    build_naval_turret(L, 'SECONDARY', (0, casing, 5.45), barrels=1, length=2.05, axis=.46, arc=(-142, 142), elev=(-6, 30),
                       style='aa', seat_back=.85)
    build_naval_turret(L, 'LIGHT', (0, 2.36, -2.75), barrels=2, spacing=.16, length=1.30, axis=.50, arc=(25, 335), elev=(-5, 80),
                       style='aa', seat_back=.58)
    add_screws_and_rudders(L, -.95, -12.9, -.82, -13.45, prop_spread=.52, twin_rudder=True, prop_r=.48)
    for side in (-1, 1):
        L.station('ladder', (side * 1.92, .50, -5.2), (side * 1.05, casing + .03, -5.2))
    L.station('info', (0, casing + 1.15, 2.62))
    L.station('anchor', (0, casing + .2, 10.4))
    L.pivots['anchor'] = [-.52, .48, 11.4]
    L.box('anchor', 'sub_anchor', 'metal', -.58, .05, 11.32, -.46, .55, 11.48)
    physics = dict(id=L.id, category='submarine', year=1940, length=28.0, beam=3.8, draft=1.65, height=5.3,
                   mass=460, maxSpeed=.28, reverseSpeed=.12, accel=.0023, turnRate=.56, fuel=48000, burn=1.3,
                   fuelKind='oil', health=400, cargoRows=2, wake=1.0, submarine=True, maxDepth=32.0, oxygen=6000)
    return L, physics


# ---------------------------------------------------------------------------------------------- 3. Type IXC (1940)
def uboot_ixc():
    L = Layout('de_uboot_ixc')
    standard_naval_palette(L, hull_col='#747e87', boot_col='#24292e', stripe_col='#191d21',
                           super_col='#869099', steel_col='#3c4248')
    keel, casing = -1.78, 1.10
    # Wide flat ocean-going double-hull without external saddle blisters
    widths = [(-16.25, .08), (-14.4, .68), (-11.2, 1.38), (-6.8, 1.88), (0.0, 2.04),
              (6.8, 1.88), (11.4, 1.32), (14.5, .58), (16.25, .06)]
    _build_uboot_hull(L, widths, keel, casing, saddle_z=None, deck_mat='steeldeck')
    # Wide flush slatted teak/steel casing top
    L.box('hull', 'ix_casing_slats', 'grating', -.92, casing - .02, -8.0, .92, casing + .03, 8.5)
    _build_conning_tower(L, -1.95, 2.85, casing, 3.35, 0.96, wintergarten_z0=-4.55, wg_y=2.45)
    # Lower extended bandstand behind Wintergarten (characteristic two-step Type IXC/40 AA arrangement)
    L.box('tower', 'wg_low_deck', 'grating', -1.12, 1.72, -6.10, 1.12, 1.86, -4.50, solid=True)
    L.box('tower', 'wg_low_base', 'super', -.85, casing, -5.95, .85, 1.74, -4.50, solid=True)
    _build_pressurized_control_room(L, -1.38, 1.38, -5.6, 4.6, casing, -1.95, 2.85, 3.35)
    # Heavy 10.5 cm SK C/32 forward deck gun + 3.7 cm lower bandstand + twin 2 cm upper Wintergarten
    build_naval_turret(L, 'SECONDARY', (0, casing, 6.85), barrels=1, length=2.35, axis=.48, arc=(-145, 145), elev=(-6, 32),
                       style='aa', seat_back=.92)
    build_naval_turret(L, 'LIGHT', (0, 2.45, -3.45), barrels=2, spacing=.16, length=1.30, axis=.50, arc=(30, 330), elev=(-5, 80),
                       style='aa', seat_back=.58)
    build_naval_turret(L, 'LIGHT', (0, 1.86, -5.35), barrels=1, length=1.55, axis=.52, arc=(28, 332), elev=(-5, 78),
                       style='aa', seat_back=.60)
    add_screws_and_rudders(L, -1.05, -15.0, -.92, -15.6, prop_spread=.62, twin_rudder=True, prop_r=.52)
    for side in (-1, 1):
        L.station('ladder', (side * 2.06, .55, -6.8), (side * 1.25, casing + .03, -6.8))
    L.station('info', (0, casing + 1.2, 2.92))
    L.station('anchor', (0, casing + .25, 12.6))
    L.pivots['anchor'] = [-.62, .52, 13.6]
    L.box('anchor', 'sub_anchor', 'metal', -.68, .05, 13.52, -.56, .58, 13.68)
    physics = dict(id=L.id, category='submarine', year=1940, length=32.5, beam=4.1, draft=1.78, height=5.5,
                   mass=620, maxSpeed=.30, reverseSpeed=.13, accel=.0021, turnRate=.48, fuel=76000, burn=1.5,
                   fuelKind='oil', health=520, cargoRows=3, wake=1.1, submarine=True, maxDepth=34.0, oxygen=7200)
    return L, physics


# ---------------------------------------------------------------------------------------------- 4. Type XXI Elektroboot (1944)
def uboot_xxi():
    L = Layout('de_uboot_xxi')
    standard_naval_palette(L, hull_col='#6a737b', boot_col='#22262a', stripe_col='#181b1e',
                           super_col='#757f88', steel_col='#393f44')
    keel, casing = -2.25, 1.24
    # Deep streamlined figure-8 Elektroboot hull: tall slab-sided lower hull, clean hydrodynamic upper casing
    widths = [(-17.0, .06), (-15.0, .58), (-11.8, 1.28), (-7.2, 1.86), (0.0, 2.08),
              (7.5, 1.92), (12.2, 1.34), (15.2, .62), (17.0, .06)]
    _build_uboot_hull(L, widths, keel, casing, saddle_z=None, deck_mat='steeldeck')
    # Long enclosed streamlined fairwater sail with stepped front & aft twin-2cm Flak turret wells (no deck gun!)
    _build_conning_tower(L, -3.05, 3.85, casing + .55, 3.68, 0.94, snorkel=True)
    # Fairwater skirt wrapping forward and aft AA turret steps seamlessly into the hull
    f_pts = [(-4.85, .08), (-4.1, .76), (-3.0, .96), (0.4, 1.00), (3.8, .96), (5.0, .74), (5.75, .08)]
    fsec = [[z, [[0, casing - .1], [w, casing], [w * .94, casing + .72]]] for z, w in f_pts]
    L.lofts.append(dict(g='tower', n='fairwater_skirt', m='super', mb='super', ms='super',
                        boot=-99, stripe=-99, deck='steeldeck', sections=fsec, cap='super'))
    L.solid(-.92, casing, -4.6, .92, casing + .72, 5.5)
    _build_pressurized_control_room(L, -1.42, 1.42, -6.6, 5.6, casing, -3.05, 3.85, 3.68)
    # Enclosed streamlined twin 2 cm Flak turrets forward and aft on the fairwater steps
    build_naval_turret(L, 'LIGHT', (0, casing + .72, 4.55), barrels=2, spacing=.18, length=1.20, axis=.38,
                       arc=(-140, 140), elev=(-5, 82), style='turret', mat='super', seat_back=.65)
    build_naval_turret(L, 'LIGHT', (0, casing + .72, -3.85), barrels=2, spacing=.18, length=1.20, axis=.38,
                       arc=(40, 320), elev=(-5, 82), style='turret', mat='super', seat_back=.65)
    add_screws_and_rudders(L, -1.25, -15.8, -1.10, -16.45, prop_spread=.62, prop_r=.54)
    for side in (-1, 1):
        L.station('ladder', (side * 2.10, .60, -7.4), (side * 1.25, casing + .03, -7.4))
    L.station('info', (0, casing + 1.25, 5.8))
    L.station('anchor', (0, casing + .25, 13.4))
    L.pivots['anchor'] = [-.58, .55, 14.5]
    L.box('anchor', 'sub_anchor', 'metal', -.64, .05, 14.42, -.52, .60, 14.58)
    physics = dict(id=L.id, category='submarine', year=1944, length=34.0, beam=4.2, draft=2.25, height=5.8,
                   mass=740, maxSpeed=.34, reverseSpeed=.15, accel=.0028, turnRate=.54, fuel=82000, burn=1.2,
                   fuelKind='oil', health=600, cargoRows=2, wake=.95, submarine=True, maxDepth=40.0, oxygen=12000)
    return L, physics


# ---------------------------------------------------------------------------------------------- 5. Type XXIII Elektroboot (1944)
def uboot_xxiii():
    L = Layout('de_uboot_xxiii')
    standard_naval_palette(L, hull_col='#6d767e', boot_col='#23282c', stripe_col='#181c1f',
                           super_col='#7a848d', steel_col='#3b4147')
    keel, casing = -1.55, 0.96
    widths = [(-9.0, .06), (-7.8, .46), (-5.6, .96), (-2.6, 1.28), (0.5, 1.34),
              (3.8, 1.24), (6.5, .86), (8.1, .38), (9.0, .05)]
    _build_uboot_hull(L, widths, keel, casing, saddle_z=None, deck_mat='steeldeck')
    _build_conning_tower(L, -1.30, 2.05, casing, 2.92, 0.72, snorkel=True)
    _build_pressurized_control_room(L, -1.02, 1.02, -2.5, 2.4, casing, -1.30, 2.05, 2.92)
    # Single large centerline screw (prop_spread=0) + cruciform tail
    add_screws_and_rudders(L, -.86, -8.25, -.78, -8.68, prop_spread=0.0, prop_r=.48)
    for side in (-1, 1):
        L.station('ladder', (side * 1.38, .45, -3.2), (side * .78, casing + .03, -3.2))
    L.station('info', (0, casing + 1.1, 2.12))
    L.station('anchor', (0, casing + .2, 6.6))
    L.pivots['anchor'] = [-.38, .45, 7.3]
    L.box('anchor', 'sub_anchor', 'metal', -.44, .05, 7.22, -.32, .50, 7.38)
    physics = dict(id=L.id, category='submarine', year=1944, length=18.0, beam=2.7, draft=1.55, height=4.9,
                   mass=250, maxSpeed=.29, reverseSpeed=.12, accel=.0027, turnRate=.72, fuel=26000, burn=.8,
                   fuelKind='oil', health=260, cargoRows=1, wake=.75, submarine=True, maxDepth=28.0, oxygen=5400)
    return L, physics


SUBMARINES = {
    'de_uboot_iib': uboot_iib,
    'de_uboot_viic': uboot_viic,
    'de_uboot_ixc': uboot_ixc,
    'de_uboot_xxi': uboot_xxi,
    'de_uboot_xxiii': uboot_xxiii,
}
