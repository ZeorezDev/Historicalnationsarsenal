"""Soviet submarine classes with their own fairwaters, gun wells and hull sections."""
from functools import partial
from fleet.soviet_kit import *
from fleet.submarines import _build_uboot_hull, _build_pressurized_control_room

SUB = dict(hull_col='#6d7a7c', boot_col='#2d3133', stripe_col='#1f2426', super_col='#7d8a8b', steel_col='#454c4d')
CURVE = [(-1, .05), (-.89, .36), (-.70, .70), (-.42, .94), (0, 1), (.40, .93), (.68, .68), (.88, .32), (1, .04)]


def fairwater(L, base, lo, tower, hw):
    """lo = (z0, z1, top) low gun-platform fairing; tower = (z0, z1, top) conning tower."""
    if lo:
        z0, z1, y = lo
        pts = [(z0, .10), (z0 + .5, hw * .74), (z0 + 1.6, hw * 1.04), (z1 - 1.6, hw * 1.04), (z1 - .5, hw * .74), (z1, .10)]
        L.lofts.append(dict(g='tower', n='fairwater_skirt', m='super', mb='super', ms='super', boot=-99, stripe=-99, deck='grating', cap='super',
                            sections=[[z, [[0, base - .1], [w, base], [w * .97, y]]] for z, w in pts]))
        L.solid(-hw * .92, base, z0 + .5, hw * .92, y, z1 - .5)
    z0, z1, y = tower
    pts = [(z0, .10), (z0 + .35, hw * .70), (z0 + 1.0, hw * .97), ((z0 + z1) / 2, hw), (z1 - .8, hw * .95), (z1 - .28, hw * .62), (z1, .10)]
    L.lofts.append(dict(g='tower', n='conning_shell', m='super', mb='super', ms='super', boot=-99, stripe=-99, deck='grating', cap='super',
                        sections=[[z, [[0, base - .15], [w, base - .10], [w * .95, y]]] for z, w in pts]))
    L.solid(-hw * .9, base, z0, hw * .9, y, z1)
    for (za, wa), (zb, wb) in zip(pts[1:], pts[2:]):         # bulwark follows the plan of the tower
        ang = math.degrees(math.atan2(wb - wa, zb - za)); ln = math.hypot(zb - za, wb - wa)
        for s in (-1, 1):
            L.box('tower', 'bridge_bulwark', 'super', s * (wa + wb) * .47 - .04, y - .04, (za + zb) / 2 - ln / 2, s * (wa + wb) * .47 + .04, y + .92, (za + zb) / 2 + ln / 2, rot=(0, s * ang, 0), origin=(s * (wa + wb) * .47, y, (za + zb) / 2))
            if za > z0 + .3: L.solid(s * max(wa, wb) * .90, y, za, s * max(wa, wb) * .98, y + .92, zb)
    L.box('tower', 'spray_lip', 'super_dark', -hw * .62, y + .86, z1 - .34, hw * .62, y + .93, z1 - .08); L.solid(-hw * .7, y, z1 - .34, hw * .7, y + .92, z1 - .2)
    zp = (z0 + z1) / 2
    L.cyl('tower', 'commander_periscope', 'metal', .20, y + 1.05, zp + .10, .055, 2.2, axis='y', sides=8, cap='brass'); L.cyl('tower', 'df_post', 'metal', -.26, y + .8, zp - .35, .035, 1.7, axis='y', sides=8); ring(L, 'tower', 'df_loop', 'brass', -.26, y + 1.72, zp - .35, .20, .035, axis='x', n=10)
    L.cyl('tower', 'binnacle', 'brass', -.18, y + .36, z1 - .72, .08, .74, axis='y', sides=8)
    for s in (-1, 1): L.box('tower', 'side_lamp', 'red' if s > 0 else 'green', s * hw * .93, y + .32, z1 - 1.25, s * (hw * .95 + .09), y + .54, z1 - .98)
    return y


def sub(id, text, year, half, hw, keel, casing, tower, low, guns, speed, mass, hp, depth, oxygen, rows, fuel, saddle=None, screws=2, twist=0, mines_aft=False, saw=True, star=True, tower_w=None, room=None, pal=None):
    L = Layout('su_' + id); standard_naval_palette(L, **dict(SUB, **(pal or {}))); L.mat('ensign', '#f2f0ea', 'flag', f='navy'); L.mat('lamp', '#fff2c0', 'paint')
    widths = [(round(t * half, 3), max(.05, f * hw)) for t, f in CURVE]
    w = _build_uboot_hull(L, widths, keel, casing, saddle_z=saddle, saddle_w=.46)
    tw = tower_w or hw * .52
    top = fairwater(L, casing, low, tower, tw)
    rx = min(hw - .36, 1.42); r0, r1 = room or (tower[0] - 2.4, tower[1] + 1.4)
    _build_pressurized_control_room(L, -rx, rx, r0, r1, casing, tower[0], tower[1], top)
    for z, lvl, kind, n, ln in guns:
        y = casing if lvl == 0 else low[2]
        mount(L, 'open' if kind == 'SECONDARY' else 'aa', (0, y, z), BOW if z > 0 else STERN, n, ln, kind=kind, axis=.58, elev=(-5, 60 if kind == 'SECONDARY' else 78))
        if lvl:                                              # splinter screen round the platform gun
            for s in (-1, 1): L.box('tower', 'gun_screen', 'super', s * (tw * 1.0) - .03, y - .03, z - .75, s * (tw * 1.0) + .03, y + .52, z + .75)
    S = type('Hull', (), dict(L=L, h=half, hw=hw, keel=keel, stern_cut=3.2, dk=lambda self, z: casing, side=lambda self, z, y: w(z), w=lambda self, z: w(z)))()
    if saw:
        for k in range(5): z = half - 1.9 + k * .30; L.box('deckgear', 'net_saw', 'metal', -.035, casing - .03, z, .035, casing + .30 + k * .06, z + .16, rot=(-22, 0, 0), origin=(0, casing, z))
    strut(L, 'deckgear', 'jump_wire', 'metal', (0, casing + .30, half - 1.0), (0, top + 1.5, tower[1] - .6), .022, sides=5); strut(L, 'deckgear', 'jump_wire', 'metal', (0, top + 1.5, tower[0] + .6), (0, casing + .1, -half + 1.0), .022, sides=5)
    for z in (tower[1] - .6, tower[0] + .6): L.cyl('tower', 'wire_post', 'metal', 0, top + .74, z, .04, 1.55, axis='y', sides=8)
    z = -half * .80
    while z < half * .80:                                    # free-flood slots and casing hatches
        x = w(z) * .84
        if abs(z - (tower[0] + tower[1]) / 2) > .1:
            for s in (-1, 1): L.box('hull', 'flood_slot', 'rubber', s * (x - .06), casing - .34, z - .22, s * (x + .035 + w(z) * .06), casing - .24, z + .22)
        z += .86
    zs = [q for q in (half * .56, half * .30, -half * .40, -half * .62) if not (r0 - 1.2 < q < r1 + .4) and all(abs(q - g[0]) > 1.4 for g in guns)]
    for q in zs: L.cyl('deckgear', 'casing_hatch', 'super_dark', 0, casing + .035, q, .30, .10, axis='y', sides=14, cap='steeldeck'); L.box('deckgear', 'hatch_handle', 'metal', -.12, casing + .08, q - .02, .12, casing + .12, q + .02)
    for q in (half * .74, -half * .74):
        for s in (-1, 1): L.cyl('deckgear', 'cleat', 'metal', s * w(q) * .4, casing + .08, q, .06, .22, axis='y', sides=8)
    for z0, z1 in ((tower[1] + .2 if not low else low[1], half * .80), (-half * .78, (low or tower)[0])):    # lifelines
        z = z0 + .2
        while z < z1:
            for s in (-1, 1): L.cyl('deckgear', 'lifeline_post', 'metal', s * max(.12, w(z) * .52), casing + .32, z, .022, .68, axis='y', sides=6)
            zz = min(z + 1.6, z1)
            for s in (-1, 1): strut(L, 'deckgear', 'lifeline', 'metal', (s * max(.12, w(z) * .52), casing + .64, z), (s * max(.12, w(zz) * .52), casing + .64, zz), .014, sides=5)
            z += 1.6
    if mines_aft:
        for s in (-1, 1): L.cyl('hull', 'mine_tube', 'rubber', s * .34, .30, -half + 1.15, .22, .5, axis='z', sides=12, cap='metal')
    zt = (tower[0] + tower[1]) / 2
    L.mat('hullname', L.mats['super']['c'], 'name', t=text, a=round(max(1.7, len(text) * .74), 3), k='#f2efe4')
    ty = casing + (top - casing) * .56 if not low else (low[2] + top) / 2
    ln = min((tower[1] - tower[0]) * .46, max(1.7, len(text) * .74) * .42)
    for s in (-1, 1):
        L.box('tower', 'tower_number', 'hullname', s * tw * .965, ty - .19, zt - ln / 2, s * (tw + .035), ty + .19, zt + ln / 2)
        if star: L.box('tower', 'tower_star', 'red', s * tw * .95, ty - .12, zt + ln / 2 + .12, s * (tw + .03), ty + .12, zt + ln / 2 + .36)
    L.cyl('tower', 'ensign_staff', 'wood', 0, top + .95, tower[0] + .25, .03, 1.9, axis='y', sides=8); L.box('tower', 'ensign', 'ensign', -.015, top + 1.15, tower[0] - .65, .015, top + 1.72, tower[0] + .24)
    running_gear(S, screws, .32, .34 + hw * .08, y=keel * .52, z_prop=-half + 1.6, z_rud=-half + .85, keels=False)
    if saddle is None:
        for s in (-1, 1): L.box('hull', 'bilge_keel', 'boot', s * hw * .72 - .05, keel * .92, -half * .34, s * hw * .72 + .05, keel * .72, half * .30)
    zl = (low or tower)[0] - 1.2
    if zl > r0 - .6: zl = r0 - 1.0
    for s in (-1, 1): L.station('ladder', (s * (w(zl) + (.46 if saddle else .04)), .5, zl), (s * w(zl) * .5, casing + .03, zl)); [L.box('hull', 'climb_rung', 'metal', s * w(zl) * .90, y, zl - .2, s * (w(zl) + .05), y + .05, zl + .2) for y in (.05, .35, .62)]
    L.station('info', (0, casing + 1.1, (low or tower)[1] + .1)); za = half * .76
    L.station('anchor', (0, casing + .25, za)); L.pivots['anchor'] = [round(-w(za + 1) - .02, 3), .42, round(za + 1, 3)]; ax = -w(za + 1) - .02
    L.box('anchor', 'sub_anchor', 'metal', ax - .05, -.05, za + .93, ax + .05, .46, za + 1.07); L.box('anchor', 'sub_fluke', 'metal', ax - .07, -.12, za + .74, ax + .07, .06, za + 1.26)
    return L, dict(id=L.id, category='submarine', year=max(1936, year), length=half * 2, beam=round(hw * 2 + (.4 if saddle else 0), 2), draft=-keel, height=round(top + 2.3, 2), mass=mass, maxSpeed=speed, reverseSpeed=round(speed * .42, 3),
                   accel=.0022, turnRate=round(16 / (half * 2), 3), fuel=fuel, burn=round(.5 + half * .055, 2), fuelKind='oil', health=hp, cargoRows=rows, wake=round(.45 + half * .038, 2), submarine=True, maxDepth=depth, oxygen=oxygen)


SOVIET_SUBMARINES = {
    'su_dekabrist': partial(sub, 'dekabrist', 'Д-3', 1936, 14.0, 1.72, -1.80, 1.06, (-1.7, 2.3, 3.2), (-3.9, 5.0, 1.95), [(3.6, 1, 'SECONDARY', 1, 1.75), (-2.9, 1, 'LIGHT', 1, 1.1)], .27, 480, 400, 30, 6000, 2, 48000, room=(-4.4, 3.8)),
    'su_leninets': partial(sub, 'leninets', 'Л-3', 1936, 14.75, 1.76, -1.82, 1.08, (-1.6, 2.6, 3.25), (-3.8, 5.3, 2.0), [(3.9, 1, 'SECONDARY', 1, 1.75), (-2.8, 1, 'LIGHT', 1, 1.1)], .265, 520, 420, 30, 6000, 3, 52000, saddle=(-7.0, 6.4), mines_aft=True, room=(-4.4, 4.0)),
    'su_shchuka': partial(sub, 'shchuka', 'Щ-311', 1936, 10.8, 1.60, -1.60, .98, (-1.4, 1.8, 2.95), None, [(3.6, 0, 'SECONDARY', 1, 1.35), (-3.5, 0, 'LIGHT', 1, 1.2)], .25, 320, 310, 26, 4600, 2, 34000, saddle=(-5.0, 4.6), room=(-2.6, 2.8), tower_w=.84),
    'su_srednyaya': partial(sub, 'srednyaya', 'С-13', 1937, 14.2, 1.68, -1.70, 1.04, (-1.5, 2.1, 3.10), (-3.4, 2.7, 1.75), [(4.6, 0, 'SECONDARY', 1, 1.8), (-2.55, 1, 'LIGHT', 1, 1.2)], .30, 480, 410, 34, 6200, 2, 52000, saddle=(-6.4, 5.8), saw=False, room=(-4.2, 3.4)),
    'su_malyutka': partial(sub, 'malyutka', 'М-172', 1936, 9.6, 1.40, -1.45, .92, (-1.1, 1.7, 2.75), None, [(3.3, 0, 'LIGHT', 1, 1.2)], .225, 220, 230, 22, 3600, 1, 24000, screws=1, saw=False, room=(-2.5, 2.7), tower_w=.74),
    'su_kreyser': partial(sub, 'kreyser', 'К-21', 1940, 17.4, 2.08, -2.05, 1.22, (-2.2, 2.8, 3.65), (-6.0, 6.6, 2.10), [(5.0, 1, 'SECONDARY', 1, 1.9), (-4.5, 1, 'SECONDARY', 1, 1.9)], .33, 760, 580, 36, 7600, 3, 88000, saddle=(-8.6, 8.0), mines_aft=True, room=(-5.6, 5.2), tower_w=1.02),
    'su_pravda': partial(sub, 'pravda', 'П-1', 1936, 15.8, 1.98, -1.85, 1.34, (-2.0, 2.4, 3.55), (-5.6, 6.0, 2.25), [(4.6, 1, 'SECONDARY', 1, 1.85), (-4.2, 1, 'SECONDARY', 1, 1.85)], .31, 600, 450, 26, 5600, 3, 60000, room=(-5.2, 4.6), tower_w=.98, pal=dict(hull_col='#7c888a', super_col='#8b9798')),
}
