"""Soviet destroyers and destroyer leaders. Gameplay dimensions in blocks."""
from functools import partial
from fleet.soviet_kit import *

NAVY = dict(hull_col='#8a9394', super_col='#a4abab', deck_col='#8d7550', steel_col='#6a4b3d', funnel_col='#989f9f', boot_col='#7d2d25')


def destroyer(id, text, year, half, hw, guns, funnels, tubes, bridge=(0, 0), aa=(), style='shield', length=2.2, flush=False, tall_mast=6.6, mast_kind='pole',
              mass=560, speed=.37, hp=470, aft_house=None, pal=None, late=False, tashkent=False, prow=0., rad=False):
    """guns: (z, level) with level 0 = deck, 1 = on a deckhouse / barbette; funnels: (z, r, rake, height); tubes: (z, count)."""
    h = half
    S = Ship('su_' + id, h, hw, -1.72, 1.35, 'destroyer', dict(NAVY, **(pal or {})), fd=2.5, fb=h * .26, stern_cut=h * .19, bow_cut=h * .2, flare_from=h * .42, flare=1.14,
             sheer=prow, boarding=(-h * .40, -h * .40 + 1.9))
    L, d, f, fb = S.L, 1.35, 2.5, h * .26
    zf = [z for z, *_ in funnels]
    ez1 = min(zf) - 1.4 if len(zf) > 1 else min(zf) - 1.6
    ez0 = ez1 - 4.0
    below(S, 'engine', 1.6, ez0, ez1, 'engine', hatch_x=.72, hatch_z=ez0 + .5, stations=[('repair', .8, ez0 + 1.5)])
    br0 = fb + .7
    x = min(1.45, S.w(br0 + 3.4) - .55)
    r = cabin(S, 'super', 'fore_house', x, f, br0, br0 + 3.7, 'quarters', door_aft=True, seats=2, ports=1.2)
    L.station('info', (0, f + 1.2, br0 - .2)); add_ladder(L, 'super', x - .32, f, r, br0, width=.38)
    b = bridge_room(S, 'wheelhouse', x - .12, r, br0 + 1.25, br0 + 3.6, wings=hw + .05)
    add_ladder(L, 'bridge', x - .45, r, b, br0 + 1.25, width=.36); rails(L, b, -x + .12, x - .12, br0 + 1.25, br0 + 3.6, gaps=('aft',))
    rangefinder(L, 0, b + (.5 if late else 0), br0 + 2.8, 2.5 if late else 2.1, .46)
    if late: L.cyl('super', 'director_ring', 'super', 0, b + .25, br0 + 2.8, .62, .52, axis='y', sides=14)
    mast(L, br0 + 1.55, b if mast_kind == 'tripod' else r + 2.0, tall_mast, .13, mast_kind, yards=((.6, 1.7), (.8, 1.1)), rake=5, spread=.55, wires=((-h * .52, 7.4),))
    if rad: L.box('masts', 'radar_frame', 'grating', -.62, b + tall_mast * .72, br0 + 1.0, .62, b + tall_mast * .72 + .62, br0 + 1.1)
    for z, rr, rake, ht in funnels: funnel(L, z, d, ht, rr, rake, rr * .93, cap='hood' if late or rake > 8 else 'flat', pipes=2 if rr < .8 else 4)
    for z, n in tubes: torpedo_tubes(L, d, z, n, 2.75)
    # after deckhouse carries the after control and its gun
    az0, az1 = aft_house or (-h * .60, -h * .60 + 3.6)
    ax = min(1.25, S.w(az0) - .5)
    a = cabin(S, 'aft', 'aft_house', ax, d, az0, az1, 'cargo', door_fwd=True, door_aft=True)
    L.station('cargo', (ax - .55, d + .9, az1 - .9)); L.station('fuel', (-ax + .55, d + .9, az1 - .9))
    add_ladder(L, 'aft', ax - .3, d, a, az1, face='fwd', width=.36)
    mz = az1 - 1.05
    mast(L, mz, a, 5.4, .10, yards=((.7, 1.2),), rake=4, wires=((-h + .4, d + 2),)) if any(l == 1 and z < 0 for z, l in guns) is False or az1 - az0 > 3 else None
    two = 'b2' if style == 'b2' else 'shield'
    for z, lvl in guns:
        y, arc = S.dk(z), BOW if z > 0 else STERN
        if lvl and z > 0:
            barbette(L, z, y - .04, y + 1.25, .80); y += 1.25
        elif lvl: y = a
        elif abs(z) < h * .2: arc = (40, 320)
        mount(L, two, (0, y, z), arc, 2 if style == 'b2' or tashkent else 1, length, .44, kind='SECONDARY')
    for xx, z, lvl, st, n in aa:
        y = {0: S.dk(z), 1: a, 2: r}[lvl]
        for s in ((1, -1) if xx else (1,)):
            arc = ((10, 170) if s > 0 else (-170, -10)) if xx else (BOW if z > 0 else STERN)
            mount(L, st, (s * xx, y, z), arc, n, 1.0 if st == 'aa' else 1.5, .15 if st == 'aa' else .38, elev=(-5, 80))
    for s in (-1, 1):
        zb = zf[0] - .1 if len(zf) == 1 else zf[0]
        boat(S, s * (hw - .42), d + .55, zb, 2.2, .30, deck=d)
        z = fb + .35 if False else ez1 + .15
        lifebuoy(L, s * x, f + 1.2, br0 + 2.6, s); raft(L, s * (hw - .42), d, ez0 + 1.2 if tubes[0][0] > ez0 else ez0 + 1.4, .42, 1.1)
        cowl(L, s * 1.05, d, ez1 - .1, .8, .12)
        searchlight(L, s * .62, a, az0 + .55, .17, g='aft') if not any(l == 1 and z < 0 for z, l in guns) else None
    scuttles(S, -h * .84, fb - .5, 1.15, .72, .08, skip=[(-h * .40 - .3, -h * .40 + 2.2)]); scuttles(S, fb + .5, h * .82, 1.15, 1.75, .08); scuttles(S, fb + .5, h * .7, 1.15, .85, .08)
    charges(S, -h + .75, .62); mines(S, -h * .90, -h * .90 + 1.0, hw * .62 if False else 1.12)
    anchors(S, h * .82, h * .90, .8); dress(S, (-h * .84, h * .75), vents=((.75, h * .735), (-.75, h * .735)), hatches=(), mushrooms=((.95, fb - 1.3), (-.95, fb - 1.3)))
    reel(L, 0, S.dk(h * .76), h * .765, .5, .18)
    lettering(S, text, -h * .80, .28, y=.55); ensign(S, staff=1.9); running_gear(S, 2, .44, .50)
    return finish(S, 'military', year, mass, speed, hp, 3, 10.5, 64000, 2.4)


def novik():
    """Novik type as serving after 1936: turtle-free low hull, four thin funnels in the original layout, short forecastle."""
    h = 16.5
    S = Ship('su_novik', h, 1.85, -1.6, 1.25, 'novik', dict(NAVY, hull_col='#747e82', super_col='#8f989a'), fd=2.3, fb=h * .42, stern_cut=3.2, bow_cut=2.6, boarding=(-7.4, -5.7))
    L, d, f, fb = S.L, 1.25, 2.3, h * .42
    below(S, 'engine', 1.45, -5.3, -1.5, 'engine', depth=2.1, hatch_x=.68, hatch_z=-4.8, stations=[('repair', .7, -3.9)])
    r = cabin(S, 'super', 'fore_house', 1.12, f, fb + .3, fb + 3.2, 'quarters', door_aft=True, ports=1.1)
    L.station('info', (0, f + 1.2, fb + .1)); add_ladder(L, 'super', .82, f, r, fb + .3, width=.34)
    b = bridge_room(S, 'wheelhouse', 1.05, r, fb + 1.2, fb + 3.1, wings=1.8)
    L.box('bridge', 'canvas_dodger', 'canvas', -1.05, b, fb + 3.0, 1.05, b + .62, fb + 3.08); add_ladder(L, 'bridge', .72, r, b, fb + 1.2, width=.32)
    rangefinder(L, 0, b, fb + 2.4, 1.6, .32)
    mast(L, fb + .75, r, 8.6, .12, yards=((.62, 1.6), (.84, .9)), rake=6, wires=((-9.0, 7.2),)); mast(L, -8.4, d, 7.2, .10, yards=((.75, 1.1),), rake=6, wires=((-h + .3, d + 1.8),))
    for z in (5.6, 3.7, 1.8, -.1): funnel(L, z, d, 3.9, .44, 4, .42, cap='flat', pipes=1)
    for z, n in ((-2.6 - 1.1, 3), (-7.0 - .1, 3)): pass
    torpedo_tubes(L, d, -7.1, 3, 2.4)
    mount(L, 'shield', (0, f, h * .72), BOW, 1, 1.9); mount(L, 'open', (0, d, -9.6), (45, 315), 1, 1.8); mount(L, 'open', (0, d, -12.2), STERN, 1, 1.8)
    a = cabin(S, 'aft', 'store_house', .95, d, -5.0 + .9, -1.6, 'cargo', h=2.2, door_aft=True) if False else None
    locker(L, 1.0, d, -10.8, .5, .7, .9); locker(L, -1.0, d, -10.8, .5, .7, .9)
    L.station('cargo', (1.0, d + .8, -10.8)); L.station('fuel', (-1.0, d + .8, -10.8))
    mount(L, 'aa', (0, d, -1.55), (30, 330), 1, 1.0)
    for s in (-1, 1): boat(S, s * 1.42, d + .5, 2.6, 2.0, .28, deck=d); cowl(L, s * .9, d, .85, .9, .12); cowl(L, s * .9, d, 4.65, .9, .12); raft(L, s * 1.3, d, -2.9, .4, 1.0)
    scuttles(S, -13.6, 5.8, 1.1, .66, .075, skip=[(-7.7, -5.4)]); scuttles(S, 7.4, 13.8, 1.1, 1.6, .075)
    charges(S, -15.4, .42, 2); mines(S, -14.6, -13.6, .85)
    anchors(S, 13.6, 14.9, .75); dress(S, (-13.2, 12.3)); lettering(S, 'НЕЗАМОЖНИК', -12.6, .24, y=.48); ensign(S, staff=1.8); running_gear(S, 2, .46, .46)
    return finish(S, 'military', 1936, 420, .33, 330, 2, 11, 50000, 2.1)


D = partial(destroyer)
SOVIET_DESTROYERS = {
    'su_novik': novik,
    'su_leningrad': partial(D, 'leningrad', 'ЛЕНИНГРАД', 1936, 20.25, 2.25, [(15.2, 0), (12.0, 1), (-1.6, 0), (-12.2, 1), (-16.0, 0)], [(3.4, .82, 3, 4.6), (-4.6, .82, 3, 4.6)],
                            [(1.0, 4), (-7.4 + .3, 4)], aa=((1.55, -9.3, 0, 'aa', 1),), aft_house=(-13.6, -10.0), mass=660, speed=.40, hp=520, tall_mast=7.0),
    'su_minsk': partial(D, 'minsk', 'МИНСК', 1938, 20.25, 2.25, [(15.2, 0), (12.0, 1), (-1.6, 0), (-12.2, 1), (-16.0, 0)], [(3.4, .82, 9, 4.8), (-4.6, .82, 9, 4.8)],
                        [(1.0, 4), (-7.1, 4)], aa=((1.55, -9.3, 0, 'open', 1), (1.6, 4.1, 0, 'aa', 1)), aft_house=(-13.6, -10.0), mass=670, speed=.40, hp=530, tall_mast=6.4,
                        mast_kind='tripod', pal=dict(camo=('#8b9698', '#55646a', '#b7bfbc'))),
    'su_tashkent': partial(D, 'tashkent', 'ТАШКЕНТ', 1939, 22, 2.55, [(16.8, 0), (13.0, 1), (-15.8, 0)], [(4.0, 1.0, 12, 5.0), (-5.0, 1.0, 12, 4.8)], [(1.0, 3), (-1.9, 3), (-8.6 + .2, 3)],
                           aa=((1.6, -10.2, 0, 'aa', 1), (0, -12.7, 1, 'shield', 2)), style='b2', length=2.7, aft_house=(-13.9, -11.0), mass=820, speed=.43, hp=600,
                           pal=dict(hull_col='#6d8da0', super_col='#86a3b2', funnel_col='#7c9aaa'), prow=.35, tall_mast=6.0),
    'su_gnevny': partial(D, 'gnevny', 'ГНЕВНЫЙ', 1938, 18, 1.98, [(13.4, 0), (10.6, 1), (-8.9, 1), (-12.6, 0)], [(3.2, .95, 7, 4.5)], [(-.2, 3), (-5.9 + .1, 3)],
                         aa=((1.35, -7.55 + .1, 0, 'open', 1), (1.35, 3.0 + 1.5, 0, 'aa', 1)), aft_house=(-10.6, -7.6), mass=540, speed=.39, hp=440),
    'su_storozhevoy': partial(D, 'storozhevoy', 'СТОРОЖЕВОЙ', 1940, 18, 2.02, [(13.4, 0), (10.6, 1), (-9.3, 1), (-13.0, 0)], [(3.2, .74, 8, 4.4), (-2.6, .74, 8, 4.4)], [(1.0, 3), (-6.3, 3)],
                              aa=((1.4, -.9, 0, 'aa', 1), (1.35, -8.0 + .2, 0, 'open', 1)), aft_house=(-11.0, -8.0), mass=570, speed=.385, hp=470),
    'su_ognevoy': partial(D, 'ognevoy', 'ОГНЕВОЙ', 1945, 18.7, 2.18, [(13.2, 0), (-13.0, 0)], [(3.8, .78, 10, 4.5), (-2.8, .78, 10, 4.4)], [(1.0, 3), (-6.1, 3)],
                          aa=((0, -10.2, 1, 'open', 2), (1.4, -.9, 0, 'aa', 1)), style='b2', length=2.5, aft_house=(-11.4, -8.7), mass=620, speed=.385, hp=510, late=True, mast_kind='tripod', tall_mast=5.8),
    'su_skoryy': partial(D, 'skoryy', 'СКОРЫЙ', 1949, 19.3, 2.32, [(13.9, 0), (-13.8, 0)], [(4.0, .84, 12, 4.7), (-3.0, .84, 12, 4.6)], [(1.0, 5), (-6.1, 5)],
                         aa=((0, -10.8, 1, 'open', 2), (1.55, -1.0, 0, 'aa', 2), (1.5, 11.0, 0, 'aa', 2)), style='b2', length=2.6, aft_house=(-12.2, -9.1), mass=680, speed=.39, hp=560, late=True,
                         mast_kind='tripod', tall_mast=6.6, rad=True, pal=dict(hull_col='#96a0a3', super_col='#b0b7b8', funnel_col='#a4acad')),
}
