"""Original procedural assets for the HNA naval engine: foam textures, gun-effect atlas and naval sounds.

python -I tools/naval_assets.py
Every sound is synthesised here (numpy), so the mod ships no third-party audio. Loops are built from periodic
signals and circularly filtered noise, so they repeat without a click.
"""
import json
from pathlib import Path
import numpy as np
import soundfile as sf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / 'src/main/resources/assets/historical_nations_arsenal'
RATE = 44100
rng = np.random.default_rng(1936)


# ------------------------------------------------------------------ textures
def tile_noise(n, scales, seed):
    r = np.random.default_rng(seed)
    out = np.zeros((n, n))
    for s, w in scales:
        f = np.fft.fft2(r.standard_normal((n, n)))
        ky, kx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing='ij')
        k = np.hypot(kx, ky)
        out += w * np.real(np.fft.ifft2(f * np.exp(-(k * n / s) ** 2)))
    out -= out.min(); out /= out.max()
    return out


def textures():
    d = A / 'textures/naval'
    d.mkdir(parents=True, exist_ok=True)
    n = 128
    base = tile_noise(n, [(6, 1.0), (16, .6), (40, .35)], 7)
    cells = tile_noise(n, [(10, 1)], 11)
    veins = 1 - np.abs(cells - .5) * 2
    foam = np.clip((base * .55 + veins ** 2.2 * .75 - .30) * 2.2, 0, 1)
    rgba = np.zeros((n, n, 4), np.uint8)
    shade = (226 + base * 26).clip(0, 255)
    rgba[..., 0] = shade * .97; rgba[..., 1] = shade; rgba[..., 2] = shade
    rgba[..., 3] = (np.clip(foam * 1.05 + .10, 0, 1) ** 1.15 * 245).astype(np.uint8)
    Image.fromarray(rgba).save(d / 'foam.png')
    boil = tile_noise(n, [(5, 1.0), (14, .8), (34, .5)], 17)
    pockets = tile_noise(n, [(18, 1)], 19)
    churn = np.clip(boil * 1.25 + .25 - (pockets > .72) * (pockets - .72) * 4, 0, 1)
    rgba = np.zeros((n, n, 4), np.uint8)
    shade = (218 + boil * 37).clip(0, 255)
    rgba[..., 0] = shade * .96; rgba[..., 1] = shade * .99; rgba[..., 2] = shade
    rgba[..., 3] = (churn ** .8 * 250).astype(np.uint8)
    Image.fromarray(rgba).save(d / 'foam_churn.png')
    streak = tile_noise(n, [(3, .5), (30, 1)], 13)
    u = np.linspace(0, 1, n)[None, :]
    profile = np.exp(-((u - .45) / .28) ** 2)
    crest = np.clip((np.roll(streak, 0, 1) * 1.4 - .35) * profile * 1.6, 0, 1)
    rgba = np.zeros((n, n, 4), np.uint8)
    rgba[..., 0] = 240; rgba[..., 1] = 247; rgba[..., 2] = 250
    rgba[..., 3] = (crest * 240).astype(np.uint8)
    Image.fromarray(rgba).save(d / 'foam_crest.png')
    yy, xx = np.mgrid[-1:1:64j, -1:1:64j]
    r = np.hypot(xx, yy)
    for i in range(4):
        puff = tile_noise(64, [(4, 1), (12, .5)], 20 + i)
        a = np.clip((1 - r) * 1.6 * (.55 + puff * .7) - .15, 0, 1)
        img = np.zeros((64, 64, 4), np.uint8)
        g = (150 + puff * 70).astype(np.uint8)
        img[..., 0] = g; img[..., 1] = g; img[..., 2] = (g * .97).astype(np.uint8); img[..., 3] = (a * 255).astype(np.uint8)
        pd = A / 'textures/particle'
        pd.mkdir(parents=True, exist_ok=True)
        Image.fromarray(img).save(pd / f'naval_smoke_{i}.png')
    flash = np.clip(1 - r, 0, 1) ** 1.8
    rays = (np.cos(np.arctan2(yy, xx) * 7) * .5 + .5) * np.clip(1 - r, 0, 1)
    a = np.clip(flash + rays * .5, 0, 1)
    img = np.zeros((64, 64, 4), np.uint8)
    img[..., 0] = 255; img[..., 1] = (200 + flash * 55).astype(np.uint8); img[..., 2] = (90 + flash * 140).astype(np.uint8)
    img[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(img).save(A / 'textures/particle/naval_flash.png')
    for i in range(3):
        sp = tile_noise(32, [(3, 1)], 40 + i)
        yy2, xx2 = np.mgrid[-1:1:32j, -1:1:32j]
        a = np.clip((1 - np.hypot(xx2, yy2)) * (sp * 1.5) - .1, 0, 1)
        img = np.zeros((32, 32, 4), np.uint8); img[..., :3] = 245; img[..., 3] = (a * 255).astype(np.uint8)
        Image.fromarray(img).save(A / f'textures/particle/naval_spray_{i}.png')


# ------------------------------------------------------------------ gun-effect atlas (phase 7)
def fx_textures():
    """fx_atlas.png: 4x4 cells of 64 px. Row 0 billowy smoke (lit from above, so puffs read as volumes),
    row 1 wispy dissipating smoke, row 2 fireballs (drawn additive), row 3 spray, droplets, flash star, foam ring.
    fx_column.png: a tall water column with a dense foot and a breaking spray crown."""
    C = 64
    atlas = np.zeros((C * 4, C * 4, 4), np.float64)
    yy, xx = np.mgrid[-1:1:complex(C), -1:1:complex(C)]
    r = np.hypot(xx, yy)

    def put(row, col, rgb, a):
        atlas[row * C:(row + 1) * C, col * C:(col + 1) * C, :3] = np.clip(rgb, 0, 1)
        atlas[row * C:(row + 1) * C, col * C:(col + 1) * C, 3] = np.clip(a, 0, 1)

    for i in range(4):
        rr = np.random.default_rng(300 + i)
        h = np.zeros((C, C))
        for _ in range(7):
            cx, cy, s = rr.uniform(-.45, .45), rr.uniform(-.4, .45), rr.uniform(.3, .55)
            h = np.maximum(h, np.sqrt(np.clip(1 - ((xx - cx) ** 2 + (yy - cy) ** 2) / s ** 2, 0, 1)) * s)
        h += tile_noise(C, [(5, 1), (14, .4)], 310 + i) * .12
        gy, gx = np.gradient(h)
        nz = 1 / np.sqrt(1 + (gx * 9) ** 2 + (gy * 9) ** 2)
        light = np.clip(.55 + (-gx * 9 * .5 - gy * 9 * .7) * nz * .6 + nz * .25, .25, 1.15)
        edge = np.clip(h * 5.5, 0, 1)
        put(0, i, np.repeat(light[..., None], 3, 2) * .92, edge ** 1.3 * (1 - np.clip(r - .92, 0, 1) * 12))
        w = tile_noise(C, [(3, 1), (9, .6), (22, .3)], 320 + i)
        a = np.clip((1 - r) * 1.5, 0, 1) * np.clip(w * 1.6 - .35, 0, 1)
        put(1, i, np.repeat((.75 + w[..., None] * .3), 3, 2), a * .85)
        f = tile_noise(C, [(4, 1), (11, .5)], 330 + i)
        heat = np.clip((1 - r * (1.05 + (f - .5) * .8)) * 1.4, 0, 1)
        rgb = np.stack([np.ones_like(heat), np.clip(heat * 1.15 - .05, 0, 1) * .85 + .1, np.clip(heat * 1.6 - .9, 0, 1) * .9], -1)
        put(2, i, rgb, heat ** .9)
    for i in range(2):
        sp = tile_noise(C, [(3, 1), (8, .5)], 340 + i)
        drops = (tile_noise(C, [(20, 1)], 350 + i) > .78).astype(float)
        a = np.clip((1 - r) * (sp * 1.6) - .15, 0, 1) * .85 + drops * np.clip(1 - r, 0, 1) * .9
        put(3, i, np.ones((C, C, 3)) * .97, a)
    star = np.clip(1 - r, 0, 1) ** 2.2 + (np.cos(np.arctan2(yy, xx) * 6) * .5 + .5) ** 6 * np.clip(1 - r, 0, 1) * .8
    put(3, 2, np.stack([np.ones((C, C)), np.ones((C, C)) * .92, np.clip(.55 + star * .5, 0, 1)], -1), star)
    ring = np.exp(-((r - .78) / .09) ** 2) * (.6 + tile_noise(C, [(6, 1)], 360) * .6)
    put(3, 3, np.ones((C, C, 3)) * .96, ring)
    img = (atlas * 255).astype(np.uint8)
    Image.fromarray(img).save(A / 'textures/naval/fx_atlas.png')

    W, H = 64, 256
    y = np.linspace(1, 0, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    n1 = tile_noise(256, [(6, 1), (20, .5)], 370)[:H, :W]
    width = .35 + .45 * y ** 1.4 + (n1 - .5) * .25
    body = np.clip(1 - np.abs(x) / width, 0, 1)
    density = np.clip(1.25 - y * .9, 0, 1)
    breakup = np.clip(n1 * 1.6 - .25 - y * .55, 0, 1)
    a = np.clip(body * 2.2, 0, 1) * np.clip(density * .55 + breakup * .8, 0, 1)
    drops = (tile_noise(256, [(30, 1)], 371)[:H, :W] > .8) * (y > .55) * np.clip(1 - np.abs(x), 0, 1)
    a = np.clip(a + drops * .8, 0, 1)
    shade = .82 + n1 * .18
    col = np.zeros((H, W, 4), np.uint8)
    col[..., 0] = (shade * 240).clip(0, 255); col[..., 1] = (shade * 248).clip(0, 255); col[..., 2] = (shade * 252).clip(0, 255)
    col[..., 3] = (a * 255).astype(np.uint8)
    Image.fromarray(col).save(A / 'textures/naval/fx_column.png')


# ------------------------------------------------------------------ sound helpers
def t_axis(sec): return np.arange(int(RATE * sec)) / RATE


def loop_noise(n, lo, hi, seed):
    r = np.random.default_rng(seed)
    f = np.fft.rfft(r.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    f *= ((freqs > lo) & (freqs < hi)) * (1 / np.sqrt(np.maximum(freqs, 20)))
    y = np.fft.irfft(f, n)
    return y / (np.abs(y).max() + 1e-9)


def lowpass(y, cutoff):
    f = np.fft.rfft(y)
    freqs = np.fft.rfftfreq(len(y), 1 / RATE)
    f *= 1 / (1 + (freqs / cutoff) ** 4)
    return np.fft.irfft(f, len(y))


def env(n, attack, release):
    e = np.ones(n)
    a, r = int(attack * RATE), int(release * RATE)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.exp(-np.linspace(0, 6, r))
    return e


def reverb(y, size=.8, mix=.35, seed=3):
    r = np.random.default_rng(seed)
    n = int(RATE * size * 2.5)
    ir = r.standard_normal(n) * np.exp(-np.linspace(0, 7 / size, n))
    ir = lowpass(ir, 2500)
    m = len(y) + n - 1
    size2 = 1 << (m - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(y, size2) * np.fft.rfft(ir, size2), size2)[:len(y) + n // 2]
    dry = np.concatenate([y, np.zeros(len(wet) - len(y))])
    return dry * (1 - mix) + wet / (np.abs(wet).max() + 1e-9) * np.abs(y).max() * mix


def save(name, y, peak=.89):
    y = np.asarray(y, float)
    y = y / (np.abs(y).max() + 1e-9) * peak
    d = A / 'sounds/naval'
    d.mkdir(parents=True, exist_ok=True)
    sf.write(d / f'{name}.ogg', y.astype(np.float32), RATE, format='OGG', subtype='VORBIS')


def sounds():
    n = RATE * 4
    t = np.arange(n) / RATE
    beat = 5.5
    pulse = np.maximum(0, np.sin(2 * np.pi * beat * t)) ** 6
    body = np.sin(2 * np.pi * 44 * t) * .6 + np.sin(2 * np.pi * 88 * t) * .3 + np.sin(2 * np.pi * 132.25 * t) * .1
    rumble = loop_noise(n, 30, 400, 1)
    hiss = loop_noise(n, 1500, 6000, 2) * .08
    save('engine_small', (body * .5 + rumble * .6) * (.45 + .55 * pulse) + hiss)
    n = RATE * 8
    t = np.arange(n) / RATE
    hum = sum(np.sin(2 * np.pi * f * t) * w for f, w in [(31.0, 1), (62.0, .5), (93.0, .25), (217.0, .08), (434.0, .04)])
    draught = loop_noise(n, 20, 260, 3)
    whine = np.sin(2 * np.pi * 1240.125 * t) * .03
    swell = 1 + .15 * np.sin(2 * np.pi * t / 8)
    save('engine_large', (hum * .4 + draught * .9 + whine) * swell)
    t = t_axis(3.0)
    rate = np.cumsum(1.5 + 5 * (t / 3)) / RATE
    puff = np.maximum(0, np.sin(2 * np.pi * rate)) ** 5
    noise = lowpass(rng.standard_normal(len(t)), 900)
    save('engine_start', noise * puff * env(len(t), .05, .6) + np.sin(2 * np.pi * 46 * t) * .3 * (t / 3))
    n = RATE * 6
    t = np.arange(n) / RATE
    wash = loop_noise(n, 80, 3000, 4)
    slap = np.maximum(0, np.sin(2 * np.pi * t / 1.5)) ** 3
    gurgle = loop_noise(n, 300, 900, 5) * (np.sin(2 * np.pi * 7 * t) * .5 + .5)
    save('hull_water', wash * (.6 + .4 * slap) + gurgle * .3)
    for name, f0, dur in [('horn_small', 196.0, 1.6), ('horn_large', 98.0, 3.2)]:
        t = t_axis(dur)
        vib = 1 + .002 * np.sin(2 * np.pi * 5 * t)
        tone = sum(np.sin(2 * np.pi * f0 * k * vib * t) / k ** .9 for k in range(1, 9))
        tone += sum(np.sin(2 * np.pi * f0 * 1.26 * k * t) / k ** 1.1 for k in range(1, 6)) * .5
        save(name, reverb(np.tanh(tone * .7) * env(len(t), .12, .5), 1.6, .4))
    t = t_axis(2.6)
    y = np.zeros(len(t))
    for k in range(70):
        at = int((k * .034 + rng.random() * .01) * RATE)
        if at >= len(y) - 3000: break
        ln = 2200
        tt = np.arange(ln) / RATE
        clank = sum(np.sin(2 * np.pi * f * tt) for f in (820 + rng.random() * 200, 1900 + rng.random() * 400, 3100))
        y[at:at + ln] += clank * np.exp(-tt * 60) * (.6 + rng.random() * .4)
    y += lowpass(rng.standard_normal(len(t)), 600) * .2 * env(len(t), .01, .8)
    save('anchor', reverb(y * env(len(t), .01, .4), .5, .25))
    t = t_axis(1.0)
    bell = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * w for f, d, w in [(1320, 4, 1), (2710, 6, .5), (4100, 9, .25), (660, 3, .3)])
    save('telegraph', bell, .7)
    for name, size in [('cannon_large', 1.0), ('cannon_medium', .55)]:
        dur = 4.5 if size > .8 else 3.0
        t = t_axis(dur)
        crack = rng.standard_normal(len(t)) * np.exp(-t * 90)
        boom_f = 38 / size ** .3
        boom = np.sin(2 * np.pi * boom_f * t * (1 - .25 * t / dur)) * np.exp(-t * (2.2 / size))
        thump = lowpass(rng.standard_normal(len(t)), 180) * np.exp(-t * 4 / size)
        rumble = lowpass(rng.standard_normal(len(t)), 120) * np.exp(-t * 1.0 / size) * .6
        mech = np.zeros(len(t))
        at = int(.35 * RATE)
        tt = t[:len(t) - at]
        mech[at:] = sum(np.sin(2 * np.pi * f * tt) for f in (410, 980)) * np.exp(-tt * 25) * .08
        y = np.tanh((crack * .9 + boom * 1.6 + thump * 1.2 + rumble + mech) * 1.4)
        save(name, reverb(y, 2.4 * size + .6, .45, 7))
    t = t_axis(5.0)
    y = lowpass(rng.standard_normal(len(t)), 90) * np.exp(-t * .9) + np.sin(2 * np.pi * 30 * t) * np.exp(-t * 1.5) * .8
    save('cannon_distant', reverb(y * env(len(t), .08, 1.5), 3, .5, 9))
    t = t_axis(2.8)
    rise = lowpass(rng.standard_normal(len(t)), 3500) * np.exp(-((t - .25) / .25) ** 2)
    fall = lowpass(rng.standard_normal(len(t)), 1800) * np.clip(t - .4, 0, None) * np.exp(-t * 1.8) * 2.4
    thud = np.sin(2 * np.pi * 55 * t) * np.exp(-t * 9)
    save('shell_splash', rise + fall + thud)
    t = t_axis(3.2)
    y = np.tanh(rng.standard_normal(len(t)) * np.exp(-t * 30) * 2 + lowpass(rng.standard_normal(len(t)), 200) * np.exp(-t * 2.5) * 1.5
                + np.sin(2 * np.pi * 44 * t) * np.exp(-t * 4))
    debris = np.zeros(len(t))
    for k in range(40):
        at = int((.2 + rng.random() * 1.6) * RATE); ln = 1500
        if at + ln < len(t): debris[at:at + ln] += rng.standard_normal(ln) * np.exp(-np.arange(ln) / 200) * .25
    save('shell_impact', reverb(y + debris, 1.8, .4, 11))
    n = RATE * 3
    t = np.arange(n) / RATE
    save('turret_traverse', np.sin(2 * np.pi * 120 * t) * .4 + np.sin(2 * np.pi * 360 * t) * .15 + loop_noise(n, 200, 1200, 12) * .4, .6)
    n = RATE * 8
    t = np.arange(n) / RATE
    y = loop_noise(n, 20, 300, 13) + np.sin(2 * np.pi * 50 * t) * .2
    for k in range(30):
        at = rng.integers(0, n - 4000); ln = 3000
        tt = np.arange(ln) / RATE
        f = 600 + rng.random() * 900
        y[at:at + ln] += np.sin(2 * np.pi * f * tt * (1 + tt * 3)) * np.exp(-tt * 30) * .15
    save('underwater', y, .7)
    t = t_axis(1.8)
    f = 160 + 60 * np.sin(2 * np.pi * .7 * t)
    creak = np.sin(2 * np.pi * np.cumsum(f) / RATE) * (np.maximum(0, np.sin(2 * np.pi * 23 * t)) ** 4)
    save('creak', reverb(creak * env(len(t), .2, .6), .8, .3), .5)


def fleet_sounds():
    """0.12.0: steam, diesel, screw, interior, winch, ice, wave and capital-gun voices. Loops are 12 s with whole-cycle modulation, so they close seamlessly."""
    n = RATE * 12; t = np.arange(n) / RATE; tau = 2 * np.pi
    def beat(f, sharp, ph=0): return np.maximum(0, np.sin(tau * f * t + ph)) ** sharp
    vary = 1 + .10 * np.sin(tau * t / 12) + .06 * np.sin(tau * 3 * t / 12 + 1)
    # triple-expansion engine: three unequal crank thumps, valve hiss, a soft bearing knock
    f = 1.25
    thump = beat(f, 9) + .7 * beat(f, 9, 2.2) + .85 * beat(f, 9, 4.1)
    low = np.sin(tau * 41 * t) * .8 + np.sin(tau * 82 * t) * .3 + loop_noise(n, 25, 180, 21) * .9
    hiss = loop_noise(n, 1800, 7000, 22) * (beat(f * 2, 5, .8) * .8 + .12)
    knock = np.sin(tau * 311 * t) * beat(f, 60, 1.1) * .22
    save('engine_steam', (low * (.28 + .72 * thump) + hiss * .16 + knock) * vary, .8)
    # slow marine diesel: firing pulses of six slightly uneven cylinders
    fire = sum(w * beat(1.5, 26, k * tau / 6) for k, w in enumerate((1, .82, .95, .88, 1.05, .8)))
    clat = loop_noise(n, 700, 3200, 23) * fire * .22
    save('engine_diesel', ((np.sin(tau * 54 * t) * .7 + np.sin(tau * 108 * t) * .35 + loop_noise(n, 35, 330, 24)) * (.25 + .75 * fire) + clat) * vary, .8)
    screw = beat(2.0, 4) + .5 * beat(4.0, 3, .7)
    save('propeller', loop_noise(n, 40, 520, 25) * (.35 + .65 * screw) * vary + loop_noise(n, 900, 2600, 26) * .10 * screw, .72)
    vent = loop_noise(n, 120, 900, 27) * .35 + loop_noise(n, 18, 90, 28)
    hum = np.sin(tau * 50 * t) * .10 + np.sin(tau * 100 * t) * .05
    room = vent * vary + hum
    for k in range(9):                                       # distant plating ticks
        at = int((k + .5 * rng.random()) * n / 9); tt = np.arange(min(5000, n - at)) / RATE
        room[at:at + len(tt)] += np.sin(tau * (240 + 260 * rng.random()) * tt) * np.exp(-tt * 34) * .30
    save('interior', room, .6)
    t = t_axis(3.4); ph = np.cumsum(9 * (1 - t / 3.4) ** 1.4 + .3) / RATE
    save('engine_stop', (lowpass(rng.standard_normal(len(t)), 700) * np.maximum(0, np.sin(tau * ph)) ** 4 + np.sin(tau * np.cumsum(52 * (1 - .6 * t / 3.4)) / RATE) * .35) * env(len(t), .03, 1.6)
         + rng.standard_normal(len(t)) * .06 * np.exp(-((t - 2.1) / .5) ** 2), .75)
    t = t_axis(2.4); pawl = np.zeros(len(t))
    for k in range(26):
        at = int((.05 + k * .086) * RATE); tt = np.arange(min(2600, len(t) - at)) / RATE
        pawl[at:at + len(tt)] += sum(np.sin(tau * q * tt) for q in (640 + 40 * rng.random(), 1490, 2370)) * np.exp(-tt * 85) * (.7 + .3 * rng.random())
    drum = (np.sin(tau * 92 * t) + .5 * np.sin(tau * 187 * t) + lowpass(rng.standard_normal(len(t)), 420) * .8) * .55
    save('winch', reverb((pawl * .5 + drum) * env(len(t), .06, .35), .5, .2), .8)
    t = t_axis(2.6); y = rng.standard_normal(len(t)) * np.exp(-t * 70) + lowpass(rng.standard_normal(len(t)), 260) * np.exp(-t * 5) * 1.2
    for k in range(34):                                      # splintering, then floes grinding on the plates
        at = int(rng.random() ** 1.7 * 1.7 * RATE); tt = np.arange(min(1500, len(t) - at)) / RATE
        y[at:at + len(tt)] += np.sin(tau * (900 + 2600 * rng.random()) * tt * (1 - tt * 4)) * np.exp(-tt * 120) * .55 * rng.random()
    y += lowpass(rng.standard_normal(len(t)), 1500) * .16 * np.exp(-((t - 1.0) / .6) ** 2)
    save('ice_crack', reverb(y, 1.1, .3, 31), .85)
    t = t_axis(2.2)
    save('wave_slap', lowpass(rng.standard_normal(len(t)), 420) * np.exp(-((t - .12) / .09) ** 2) * 1.5 + lowpass(rng.standard_normal(len(t)), 2600) * np.clip(t - .1, 0, None) * np.exp(-t * 3.4) * 2.2, .7)
    t = t_axis(7.0)                                          # capital ship salvo: crack, two pressure waves, rolling echo off the sea
    crack = rng.standard_normal(len(t)) * np.exp(-t * 60)
    boom = np.sin(tau * np.cumsum(31 - 9 * np.minimum(1, t / 2)) / RATE) * np.exp(-t * 1.15)
    second = np.where(t > .11, np.sin(tau * 46 * (t - .11)) * np.exp(-(t - .11) * 3.2), 0)
    roll = lowpass(rng.standard_normal(len(t)), 110) * np.exp(-t * .55) * (1 + .5 * np.sin(tau * .8 * t))
    save('cannon_battleship', reverb(np.tanh((crack * .8 + boom * 1.9 + second * .9 + roll * .85 + lowpass(rng.standard_normal(len(t)), 220) * np.exp(-t * 3) * 1.1) * 1.5) * env(len(t), .001, 1.2), 3.6, .45, 33))


def sounds_json():
    p = A / 'sounds.json'
    data = json.loads(p.read_text(encoding='utf8'))
    entries = {
        'naval.engine_small': ('engine_small', 'engine', True), 'naval.engine_large': ('engine_large', 'engine', True),
        'naval.engine_start': ('engine_start', 'engine_start', False), 'naval.hull_water': ('hull_water', 'water', True),
        'naval.horn_small': ('horn_small', 'horn', False), 'naval.horn_large': ('horn_large', 'horn', False),
        'naval.anchor': ('anchor', 'anchor', False), 'naval.telegraph': ('telegraph', 'telegraph', False),
        'naval.cannon_large': ('cannon_large', 'cannon', False), 'naval.cannon_medium': ('cannon_medium', 'cannon', False),
        'naval.cannon_distant': ('cannon_distant', 'cannon_distant', False), 'naval.shell_splash': ('shell_splash', 'splash', False),
        'naval.shell_impact': ('shell_impact', 'impact', False), 'naval.turret_traverse': ('turret_traverse', 'turret', True),
        'naval.underwater': ('underwater', 'underwater', True), 'naval.creak': ('creak', 'creak', False),
        'naval.engine_steam': ('engine_steam', 'engine', True), 'naval.engine_diesel': ('engine_diesel', 'engine', True), 'naval.engine_stop': ('engine_stop', 'engine_stop', False),
        'naval.propeller': ('propeller', 'propeller', True), 'naval.interior': ('interior', 'interior', True), 'naval.winch': ('winch', 'winch', False),
        'naval.ice_crack': ('ice_crack', 'ice', False), 'naval.wave_slap': ('wave_slap', 'wave', False), 'naval.cannon_battleship': ('cannon_battleship', 'cannon', False)}
    for key, (file, sub, stream) in entries.items():
        data[key] = {'sounds': [{'name': f'historical_nations_arsenal:naval/{file}', 'stream': stream}],
                     'subtitle': f'subtitles.historical_nations_arsenal.naval.{sub}'}
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf8')


if __name__ == '__main__':
    textures()
    fx_textures()
    sounds()
    sounds_json()
    print('naval textures, fx atlas, 16 sounds and sounds.json written')
