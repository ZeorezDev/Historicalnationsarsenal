"""Shared precision naval architecture helpers (hulls, walkable rooms, fittings, boats, catapults, stern gear).
Every helper obeys anti-z-fighting and zero-gap rules: walls stop 0.10 inside roof slabs, ladder rungs embed into
rails and bulkheads, wheel spokes start outside hubs, and left/right groups match Blockbench's -X/+X convention.
"""
import math
from naval_build import Layout, ring, build_naval_turret, tbox, tcyl


def standard_naval_palette(L, hull_col='#8c949c', boot_col='#782a22', stripe_col='#23272b',
                           super_col='#9aa2aa', deck_col='#a2865a', steel_col='#4b5157',
                           funnel_col='#949ca4', funnel_band=None, camo=None):
    """Installs a complete 24-material naval texture atlas on Layout L."""
    if camo:
        L.mat('hull', camo[0], 'camo', c2=camo[1], c3=camo[2])
        L.mat('super_camo', camo[0], 'camo', c2=camo[1], c3=camo[2])
    else:
        L.mat('hull', hull_col, 'plate')
        L.mat('super_camo', super_col, 'paint')
    L.mat('hull_plain', hull_col, 'plate')
    L.mat('boot', boot_col, 'boot')
    L.mat('stripe', stripe_col, 'waterline', c2=stripe_col)
    L.mat('wooddeck', deck_col, 'deck')
    L.mat('steeldeck', steel_col, 'steeldeck')
    L.mat('grating', '#596066', 'grating')
    L.mat('super', super_col, 'paint')
    L.mat('super_dark', '#6c747c', 'paint')
    L.mat('turret', '#808991', 'turret')
    L.mat('turret_top', '#454b50', 'turret')
    L.mat('bulkhead', '#cbc7bb', 'bulkhead', c2='#687076')
    if funnel_band:
        L.mat('funnel', funnel_col, 'funnel', band=funnel_band)
    else:
        L.mat('funnel', funnel_col, 'funnel')
    L.mat('window', super_col, 'window')
    L.mat('glass', '#b8dcee', 'glass')
    L.mat('porthole', super_col, 'porthole')
    L.mat('door', '#737b83', 'door')
    L.mat('wood_door', '#846342', 'door')
    L.mat('metal', '#3b4045', 'metal')
    L.mat('brass', '#b39040', 'metal')
    L.mat('bronze', '#a57c34', 'metal')
    L.mat('wood', '#775738', 'wood')
    L.mat('white', '#f0ede4', 'paint')
    L.mat('red', '#b2362a', 'paint')
    L.mat('green', '#2d8842', 'paint')
    L.mat('rubber', '#1b1d1f', 'rubber')
    L.mat('canvas', '#807d70', 'steeldeck')
    L.mat('engine', '#3a4c45', 'metal')
    L.mat('rope', '#b39968', 'rope')


def interp_profile(pts, z):
    for (z0, v0), (z1, v1) in zip(pts, pts[1:]):
        if z0 <= z <= z1:
            t = 0.0 if abs(z1 - z0) < 1e-6 else (z - z0) / (z1 - z0)
            return v0 + (v1 - v0) * t
    return pts[0][1] if z < pts[0][0] else pts[-1][1]


def build_lofted_hull(L, widths, keel, mdeck, fdeck=None, fbreak=None, stern_cut=3.5, bow_cut=3.8,
                      flare_from=None, flare=1.08, bilge_factor=0.38, deck_mat='steeldeck', fdeck_mat=None,
                      hull_mat='hull', rail_h=0.80, rail_mat='metal', bulwark=False, boarding_z=None,
                      atlantic_sheer=0.0):
    """Lofts a seamless watertight hull with optional forecastle break, Atlantic bow sheer, deck collision solids,
    and continuous aligned guardrails or solid bulwarks."""
    z_min, z_max = widths[0][0], widths[-1][0]

    def w_at(z): return interp_profile(widths, z)

    def k_at(z):
        if z < z_min + stern_cut:
            return keel + (z_min + stern_cut - z) / max(.1, stern_cut) * abs(keel) * .68
        if z > z_max - bow_cut:
            return keel + (z - (z_max - bow_cut)) / max(.1, bow_cut) * abs(keel) * .62
        return keel

    def d_at(z, base_d):
        if atlantic_sheer > 0 and fbreak is not None and z > fbreak:
            u = (z - fbreak) / max(1.0, z_max - fbreak)
            return base_d + atlantic_sheer * (u * u)
        return base_d

    def sec(z, base_d):
        w, k = w_at(z), k_at(z)
        d = d_at(z, base_d)
        fl = flare if (flare_from is not None and z > flare_from) else 1.0
        wl = w / fl
        bilge = min(abs(keel) * .58, (d - k) * bilge_factor)
        return [z, [[0, k], [wl * .46, k + .03], [wl * .86, k + bilge * .45],
                    [wl * .98, k + bilge], [wl, min(d - .05, 0.08)], [w, d]]]

    points = {p[0] for p in widths}
    if fbreak is not None: points.add(fbreak)
    if boarding_z: points.update(boarding_z)
    all_zs = sorted(points)
    if fdeck is not None and fbreak is not None:
        aft_zs = [z for z in all_zs if z <= fbreak]
        if aft_zs[-1] != fbreak: aft_zs.append(fbreak)
        fwd_zs = [z for z in all_zs if z >= fbreak]
        if fwd_zs[0] != fbreak: fwd_zs.insert(0, fbreak)
        if fdeck_mat and fdeck_mat != deck_mat:
            L.lofts.append(dict(g='hull', n='hull_aft', m=hull_mat, mb='boot', ms='stripe', boot=-.12, stripe=.18,
                                deck=deck_mat, sections=[sec(z, mdeck) for z in aft_zs], cap=hull_mat))
            L.lofts.append(dict(g='hull', n='hull_fwd', m=hull_mat, mb='boot', ms='stripe', boot=-.12, stripe=.18,
                                deck=fdeck_mat, sections=[sec(z, fdeck) for z in fwd_zs], cap=hull_mat))
        else:
            secs = [sec(z, mdeck) for z in aft_zs] + [sec(z, fdeck) for z in fwd_zs]
            L.lofts.append(dict(g='hull', n='hull_shell', m=hull_mat, mb='boot', ms='stripe', boot=-.12, stripe=.18,
                                deck=deck_mat, sections=secs, cap=hull_mat))
        fw = w_at(fbreak) - .04
        L.box('hull', 'fcle_break', hull_mat, -fw, mdeck, fbreak - .14, fw, fdeck, fbreak + .04, solid=True)
        for side in (1, -1):
            sx1 = fw - .06
            sx0 = max(.4, sx1 - .55)
            a, b = (sx0, sx1) if side > 0 else (-sx1, -sx0)
            steps = max(2, int(round((fdeck - mdeck) / .32)))
            for s_i in range(steps):
                y_hi = mdeck + (fdeck - mdeck) * (s_i + 1) / steps
                y_lo = mdeck + (fdeck - mdeck) * s_i / steps
                sz1 = fbreak - (steps - 1 - s_i) * .36
                L.box('hull', 'fcle_step', 'grating', a, y_lo, sz1 - .36, b, y_hi, sz1 + .02, solid=True)
    else:
        secs = [sec(z, mdeck) for z in all_zs]
        L.lofts.append(dict(g='hull', n='hull_shell', m=hull_mat, mb='boot', ms='stripe', boot=-.12, stripe=.18,
                            deck=deck_mat, sections=secs, cap=hull_mat))

    # Collision segments & perimeter rails / bulwarks
    czs = [z for z in all_zs if z_min + .15 <= z <= z_max - .25]
    if czs[0] > z_min + .4: czs.insert(0, z_min + .2)
    if czs[-1] < z_max - .5: czs.append(z_max - .4)
    for z0, z1 in zip(czs, czs[1:]):
        is_f = (fdeck is not None and fbreak is not None and z0 >= fbreak - .01)
        d0 = d_at(z0, fdeck if is_f else mdeck)
        d1 = d_at(z1, fdeck if is_f else mdeck)
        dm = (d0 + d1) * .5
        wa, wb = w_at(z0), w_at(z1)
        w_sol = min(wa, wb) if z1 > z_max * .5 else max(wa, wb)
        L.solid(-w_sol, keel, z0, w_sol, dm, z1)
        if rail_h <= 0:
            continue
        ra, rb = wa - .07, wb - .07
        if min(ra, rb) < .14:
            continue
        ang = math.degrees(math.atan2(rb - ra, z1 - z0))
        zc, wc, ln = (z0 + z1) * .5, (ra + rb) * .5, math.hypot(z1 - z0, rb - ra)
        for side in (1, -1):
            if boarding_z and boarding_z[0] <= zc <= boarding_z[1]:
                continue
            if bulwark:
                L.box('hull', 'bulwark', hull_mat, side * wc - .07, min(d0, d1) - .04, zc - ln / 2,
                      side * wc + .07, dm + rail_h, zc + ln / 2, rot=(0, side * ang, 0), origin=(side * wc, dm, zc))
                L.box('hull', 'bulwark_cap', 'wood', side * wc - .10, dm + rail_h, zc - ln / 2,
                      side * wc + .10, dm + rail_h + .08, zc + ln / 2, rot=(0, side * ang, 0), origin=(side * wc, dm, zc))
            else:
                for yf in (.42, rail_h):
                    L.box('hull', 'guardrail', rail_mat, side * wc - .025, dm + yf - .025, zc - ln / 2,
                          side * wc + .025, dm + yf + .025, zc + ln / 2, rot=(0, side * ang, 0), origin=(side * wc, dm, zc))
                L.box('hull', 'stanchion', rail_mat, side * ra - .03, d0 - .02, z0 - .03,
                      side * ra + .03, d0 + rail_h + .04, z0 + .03)
            is_gap = boarding_z is not None and (boarding_z[0] <= zc <= boarding_z[1])
            if not is_gap:
                lo, hi = min(ra, rb), max(ra, rb)
                L.solid(side * (lo - .06), dm, z0, side * (hi + .05), dm + rail_h, z1)

    return w_at


def add_walkable_room(L, grp, name, x0, y0, z0, x1, y1, z1, wall_mat='super', roof_mat='steeldeck',
                      floor_mat='wooddeck', wt=0.18, roof_t=0.15, door_aft=False, door_fwd=False,
                      door_port=None, door_stbd=None, portholes_z=(), windows_front=False, register_room=True):
    """Builds a watertight, player-scaled walkable room with zero wall/roof coplanar z-fighting and exact solids."""
    wtop = y1 - roof_t + .02
    door_h = min(2.02, y1 - roof_t - y0 - .06)
    L.box(grp, f'{name}_floor', floor_mat, x0 + wt, y0 - .01, z0 + wt, x1 - wt, y0 + .02, z1 - wt)
    L.box(grp, f'{name}_roof', roof_mat, x0 - .06, y1 - roof_t, z0 - .06, x1 + .06, y1, z1 + .06, solid=True)

    # Aft wall (z0)
    if door_aft:
        dw = .50
        L.box(grp, f'{name}_aft_p', wall_mat, dw, y0, z0, x1, wtop, z0 + wt, solid=True)
        L.box(grp, f'{name}_aft_s', wall_mat, x0, y0, z0, -dw, wtop, z0 + wt, solid=True)
        L.box(grp, f'{name}_aft_top', wall_mat, -dw, y0 + door_h, z0, dw, wtop, z0 + wt, solid=True)
        L.box(grp, f'{name}_door_a', 'door', dw, y0 + .02, z0 - .76, dw + .06, y0 + door_h - .02, z0 + .02,
              rot=(0, -12, 0), origin=(dw + .03, y0, z0))
    else:
        L.box(grp, f'{name}_aft', wall_mat, x0, y0, z0, x1, wtop, z0 + wt, solid=True)

    # Forward wall (z1)
    if windows_front:
        L.box(grp, f'{name}_fwd_lo', wall_mat, x0, y0, z1 - wt, x1, y0 + 1.02, z1, solid=True)
        L.box(grp, f'{name}_fwd_hi', wall_mat, x0, y0 + 1.72, z1 - wt, x1, wtop, z1, solid=True)
        L.solid(x0, y0 + 1.02, z1 - wt, x1, y0 + 1.72, z1)
        span = x1 - x0
        n_m = max(3, int(round(span / .85)) + 1)
        for i in range(n_m):
            mx = x0 + (span - .08) * i / max(1, n_m - 1)
            L.box(grp, f'{name}_mullion', 'super_dark', mx, y0 + 1.02, z1 - wt, mx + .08, y0 + 1.72, z1)
        L.box('glass', f'{name}_glass_f', 'glass', x0 + .06, y0 + 1.02, z1 - wt * .6, x1 - .06, y0 + 1.72, z1 - wt * .3)
    elif door_fwd:
        dw = .50
        L.box(grp, f'{name}_fwd_p', wall_mat, dw, y0, z1 - wt, x1, wtop, z1, solid=True)
        L.box(grp, f'{name}_fwd_s', wall_mat, x0, y0, z1 - wt, -dw, wtop, z1, solid=True)
        L.box(grp, f'{name}_fwd_top', wall_mat, -dw, y0 + door_h, z1 - wt, dw, wtop, z1, solid=True)
        L.box(grp, f'{name}_door_f', 'door', dw, y0 + .02, z1 - .02, dw + .06, y0 + door_h - .02, z1 + .76,
              rot=(0, 12, 0), origin=(dw + .03, y0, z1))
    else:
        L.box(grp, f'{name}_fwd', wall_mat, x0, y0, z1 - wt, x1, wtop, z1, solid=True)

    # Port (+X) wall
    if door_port is not None:
        dz = door_port
        L.box(grp, f'{name}_port_a', wall_mat, x1 - wt, y0, z0 + wt, x1, wtop, dz - .48, solid=True)
        L.box(grp, f'{name}_port_b', wall_mat, x1 - wt, y0, dz + .48, x1, wtop, z1 - wt, solid=True)
        L.box(grp, f'{name}_port_top', wall_mat, x1 - wt, y0 + door_h, dz - .48, x1, wtop, dz + .48, solid=True)
    else:
        L.box(grp, f'{name}_port', wall_mat, x1 - wt, y0, z0 + wt, x1, wtop, z1 - wt, solid=True)

    # Starboard (-X) wall
    if door_stbd is not None:
        dz = door_stbd
        L.box(grp, f'{name}_stbd_a', wall_mat, x0, y0, z0 + wt, x0 + wt, wtop, dz - .48, solid=True)
        L.box(grp, f'{name}_stbd_b', wall_mat, x0, y0, dz + .48, x0 + wt, wtop, z1 - wt, solid=True)
        L.box(grp, f'{name}_stbd_top', wall_mat, x0, y0 + door_h, dz - .48, x0 + wt, wtop, dz + .48, solid=True)
    else:
        L.box(grp, f'{name}_stbd', wall_mat, x0, y0, z0 + wt, x0 + wt, wtop, z1 - wt, solid=True)

    for pz in portholes_z:
        if door_port is None or abs(pz - door_port) > .75:
            L.box(grp, f'{name}_ph_p', 'porthole', x1, y0 + 1.12, pz - .20, x1 + .03, y0 + 1.52, pz + .20)
        if door_stbd is None or abs(pz - door_stbd) > .75:
            L.box(grp, f'{name}_ph_s', 'porthole', x0 - .03, y0 + 1.12, pz - .20, x0, y0 + 1.52, pz + .20)

    if register_room:
        L.rooms.append([round(x0, 3), round(y0, 3), round(z0, 3), round(x1, 3), round(y1, 3), round(z1, 3)])


def add_helm_console(L, grp, x, y, z, helm_station=True):
    """Adds wooden helm pedestal, brass hub, non-overlapping spokes, rim, binnacle and engine telegraph."""
    L.box(grp, 'wheel_stand', 'wood', x - .14, y, z - .04, x + .14, y + 1.06, z + .22, solid=True)
    L.cyl(grp, 'wheel_hub', 'brass', x, y + 1.02, z - .04, .07, .12, axis='z', sides=8)
    for k in range(8):
        L.box(grp, 'wheel_spoke', 'wood', x - .02, y + 1.02 + .075, z - .06, x + .02, y + 1.02 + .32, z - .01,
              rot=(0, 0, k * 45), origin=(x, y + 1.02, z - .035))
    ring(L, grp, 'wheel_rim', 'wood', x, y + 1.02, z - .035, .30, .045, axis='z', n=12)
    L.cyl(grp, 'telegraph', 'brass', x + .58, y + .54, z + .05, .09, 1.08, axis='y', sides=8)
    L.cyl(grp, 'telegraph_dial', 'white', x + .58, y + 1.12, z + .05, .17, .10, axis='z', sides=10)
    L.cyl(grp, 'binnacle', 'brass', x - .58, y + .50, z + .05, .12, 1.00, axis='y', sides=10)
    if helm_station:
        L.station('helm', (x, y + 1.05, z - .04), (x, y + .02, z - .58))


def add_ladder(L, grp, x, y0, y1, z, width=.44, face='aft', add_stations=True):
    """Vertical steel rung ladder anchored solidly into a bulkhead face ('aft'=-Z, 'fwd'=+Z, 'port'=+X, 'stbd'=-X)."""
    n_rungs = max(3, int(round((y1 - y0) / .29)))
    if face in ('aft', 'fwd'):
        s = -1 if face == 'aft' else 1
        z_a, z_b = (z - .08, z + .02) if s < 0 else (z - .02, z + .08)
        for k in range(n_rungs):
            ry = y0 + .24 + k * ((y1 - y0 - .28) / max(1, n_rungs - 1))
            L.box(grp, 'ladder_rung', 'metal', x - width / 2, ry, z_a, x + width / 2, ry + .05, z_b)
        for rx in (x - width / 2, x + width / 2):
            L.box(grp, 'ladder_rail', 'metal', rx - .03, y0, z_a, rx + .03, y1 + .55, z_b)
        if add_stations:
            L.station('ladder', (x, y0 + 1.15, z + s * .10), (x, y1 + .03, z - s * .48))
            L.station('ladder', (x, y1 + .50, z + s * .05), (x, y0 + .03, z + s * .60))
    else:
        s = 1 if face == 'port' else -1
        x_a, x_b = (x - .02, x + .08) if s > 0 else (x - .08, x + .02)
        for k in range(n_rungs):
            ry = y0 + .24 + k * ((y1 - y0 - .28) / max(1, n_rungs - 1))
            L.box(grp, 'ladder_rung', 'metal', x_a, ry, z - width / 2, x_b, ry + .05, z + width / 2)
        for rz in (z - width / 2, z + width / 2):
            L.box(grp, 'ladder_rail', 'metal', x_a, y0, rz - .03, x_b, y1 + .55, rz + .03)
        if add_stations:
            L.station('ladder', (x + s * .10, y0 + 1.15, z), (x - s * .48, y1 + .03, z))
            L.station('ladder', (x + s * .05, y1 + .50, z), (x + s * .60, y0 + .03, z))


def add_lifeboat(L, grp, x, y, z, length=3.0, half_w=0.42, hull_mat='white', deck_top='wood', davits=True, deck_y=None):
    """Lofted ship's boat / cutter / lifeboat with optional gravity davits anchored to deck_y."""
    hl = length * .5
    pts = [(-hl, .05), (-hl * .72, half_w * .72), (0, half_w), (hl * .72, half_w * .76), (hl, .05)]
    bsec = [[z + dz, [[0, y], [w * .72, y + .03], [w, y + .24], [w, y + .48]]] for dz, w in pts]
    L.lofts.append(dict(g=grp, n=f'boat_{L.n}', m=hull_mat, mb=hull_mat, ms=hull_mat,
                        boot=-99, stripe=-99, deck=deck_top, sections=bsec, cap=hull_mat, ox=x))
    L.n += 1
    if davits and deck_y is not None:
        inw = x - math.copysign(.38, x)
        for dz in (-hl * .62, hl * .62):
            L.box(grp, 'davit_post', 'metal', inw - .05, deck_y, z + dz - .05, inw + .05, y + .72, z + dz + .05)
            L.box(grp, 'davit_arm', 'metal', min(inw, x), y + .64, z + dz - .05, max(inw, x), y + .72, z + dz + .05)


def add_floatplane_catapult(L, grp, y, z, span=5.2, with_plane=True):
    """Athwartships / angled Kriegsmarine compressed-air catapult track + Arado Ar 196 floatplane."""
    hs = span * .5
    L.cyl(grp, 'catapult_pedestal', 'super_dark', 0, y + .22, z, .52, .44, axis='y', sides=12)
    L.box(grp, 'catapult_girder', 'metal', -hs, y + .42, z - .26, hs, y + .64, z + .26, rot=(0, 18, 0), origin=(0, y + .5, z))
    if with_plane:
        # Compact Arado Ar 196 reconnaissance floatplane on the cradle
        L.cyl(grp, 'ar196_fuselage', 'super', 0, y + 1.05, z, .24, 2.7, axis='x', sides=10, r2=.14, rot=(0, 18, 0))
        L.box(grp, 'ar196_wing', 'super_dark', -.45, y + 1.12, z - 1.55, .35, y + 1.20, z + 1.55,
              rot=(0, 18, 0), origin=(0, y + 1.15, z))
        L.box(grp, 'ar196_fin', 'super_dark', -1.35, y + 1.12, z - .04, -.95, y + 1.58, z + .04,
              rot=(0, 18, 0), origin=(0, y + 1.15, z))
        for side in (-1, 1):
            L.cyl(grp, 'ar196_float', 'super_dark', .15, y + .72, z + side * .45, .11, 1.75, axis='x', sides=8, rot=(0, 18, 0))
            L.box(grp, 'ar196_strut', 'metal', .05, y + .75, z + side * .43, .13, y + 1.06, z + side * .49,
                  rot=(0, 18, 0), origin=(0, y + .9, z))


def add_boat_crane(L, grp, x, y, z, boom_len=3.8, yaw_deg=15):
    """Heavy Kriegsmarine lattice boat & aircraft handling crane."""
    L.cyl(grp, 'crane_kingpost', 'super_dark', x, y + 1.5, z, .20, 3.0, axis='y', sides=10, r2=.15)
    rad_y = math.radians(yaw_deg)
    bx = x + math.sin(rad_y) * boom_len * .45
    bz = z + math.cos(rad_y) * boom_len * .45
    L.cyl(grp, 'crane_boom', 'metal', bx, y + 2.85, bz, .10, boom_len, axis='z', sides=8, r2=.07, rot=(-26, yaw_deg, 0))
    L.cyl(grp, 'crane_stay', 'metal', bx * .8 + x * .2, y + 3.25, bz * .8 + z * .2, .035, boom_len * .85,
          axis='z', sides=6, rot=(-12, yaw_deg, 0))


def add_screws_and_rudders(L, y_prop, z_prop, y_rud, z_rud, prop_spread=0.95, triple=False, twin_rudder=False, prop_r=0.58):
    """Configures animated propellers (prop / propL / propR) and rudder(s) with shafts and struts."""
    if triple or prop_spread > 0:
        for side, grp in ((-1, 'propL'), (1, 'propR')):
            px = side * prop_spread
            L.pivots[grp] = [round(px, 3), round(y_prop, 3), round(z_prop, 3)]
            L.cyl(grp, 'prop_hub', 'bronze', px, y_prop, z_prop, .15, .38, axis='z', sides=10)
            for k in range(3):
                a = k * 120 + (20 if side > 0 else -20)
                L.box(grp, 'prop_blade', 'bronze', px - .07, y_prop, z_prop - .05, px + .07, y_prop + prop_r, z_prop + .05,
                      rot=(0, side * 24, a), origin=(px, y_prop, z_prop))
            L.cyl('hull', 'prop_shaft', 'metal', px - side * .13, y_prop + .13, z_prop + 1.5, .07, 3.0, axis='z', sides=8,
                  rot=(-5, -side * 5, 0))
            L.box('hull', 'shaft_strut', 'metal', px - .04, y_prop, z_prop + .20, px + .04, y_prop + .75, z_prop + .34)
    if triple or prop_spread == 0:
        L.pivots['prop'] = [0.0, round(y_prop - (.08 if triple else 0), 3), round(z_prop - (.25 if triple else 0), 3)]
        py, pz = L.pivots['prop'][1], L.pivots['prop'][2]
        L.cyl('prop', 'prop_hub', 'bronze', 0, py, pz, .15, .38, axis='z', sides=10)
        for k in range(3):
            L.box('prop', 'prop_blade', 'bronze', -.07, py, pz - .05, .07, py + prop_r, pz + .05,
                  rot=(0, 24, k * 120), origin=(0, py, pz))
        L.cyl('hull', 'center_shaft', 'metal', 0, py + .08, pz + 1.1, .07, 2.2, axis='z', sides=8)

    L.pivots['rudder'] = [0.0, round(y_rud, 3), round(z_rud, 3)]
    if twin_rudder:
        for side in (-1, 1):
            rx = side * (prop_spread * .62)
            L.box('rudder', 'rudder_blade', 'hull_plain', rx - .08, y_rud - .78, z_rud - .82, rx + .08, y_rud + .62, z_rud + .08)
            L.box('rudder', 'rudder_stock', 'metal', rx - .06, y_rud + .62, z_rud - .10, rx + .06, y_rud + 1.05, z_rud + .04)
    else:
        L.box('rudder', 'rudder_blade', 'hull_plain', -.08, y_rud - .78, z_rud - .82, .08, y_rud + .62, z_rud + .08)
        L.box('rudder', 'rudder_stock', 'metal', -.06, y_rud + .62, z_rud - .10, .06, y_rud + 1.05, z_rud + .04)


def add_bow_anchor_gear(L, fdeck, z_windlass, z_anchor, x_anchor=-0.62):
    """Adds forecastle windlass/capstan, chain runs, hawse pipes, anchor station and animated anchor group."""
    L.cyl('deckgear', 'capstan', 'metal', 0, fdeck + .28, z_windlass, .28, .56, axis='y', sides=12)
    L.solid(-.32, fdeck, z_windlass - .32, .32, fdeck + .58, z_windlass + .32)
    for side in (-1, 1):
        L.box('deckgear', 'chain_run', 'metal', side * abs(x_anchor) * .55 - .06, fdeck, z_windlass,
              side * abs(x_anchor) * .55 + .06, fdeck + .05, z_anchor - .1)
    L.pivots['anchor'] = [round(x_anchor, 3), round(fdeck - .45, 3), round(z_anchor, 3)]
    ay = fdeck - .45
    L.box('anchor', 'anchor_shank', 'metal', x_anchor - .07, ay - .82, z_anchor - .07, x_anchor + .07, ay + .08, z_anchor + .07)
    L.box('anchor', 'anchor_flukes', 'metal', x_anchor - .32, ay - .90, z_anchor - .09, x_anchor + .32, ay - .70, z_anchor + .09)
    L.station('anchor', (0, fdeck + .45, z_windlass))
