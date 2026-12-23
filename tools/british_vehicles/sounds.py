"""Original synthesised sounds for the hna_gb vehicle pack (numpy only, fixed seeds, no samples).

Every engine family is built from its own cylinder count, firing order, stroke and exhaust, so no two families share
a waveform. Each has a start and stop plus two seamless loops: <family>_idle and <family>_rev. The pack cross-fades
the loops by engine speed. All loops are made of periodic components, so their ends always meet.
Usage: python -I tools/british_vehicles/sounds.py
"""
import pathlib
import numpy as np
import soundfile as sf

OUT = pathlib.Path(__file__).resolve().parents[2] / "vehicles/hna_gb/assets/hna_gb/sounds"
RATE = 44100

# cylinders' relative loudness and crank position of each firing within one engine cycle, idle firing rate (Hz),
# rev firing rate, attack sharpness, exhaust resonances (Hz), knock, breath (induction noise), whine (gear/blower Hz)
FAMILY = {
    "small4":  dict(amp=[1, .86, .95, .9], at=[0, .25, .5, .75], idle=23, rev=74, sharp=15, pipe=[128, 310], knock=.05, breath=.35, whine=0),
    "mid4":    dict(amp=[1, .92, .88, .96], at=[0, .25, .5, .75], idle=20, rev=60, sharp=12, pipe=[92, 214], knock=.06, breath=.42, whine=0),
    "ohv4":    dict(amp=[1, .97, .93, .99], at=[0, .25, .5, .75], idle=24, rev=84, sharp=19, pipe=[142, 388], knock=.10, breath=.30, whine=0),
    "six":     dict(amp=[1, .9, .97, .88, .95, .92], at=[i / 6 for i in range(6)], idle=28, rev=90, sharp=10, pipe=[84, 190], knock=.04, breath=.40, whine=0),
    "v8":      dict(amp=[1, .72, .95, .8, .7, 1, .82, .74], at=[0, .118, .25, .382, .5, .618, .75, .868], idle=32, rev=98, sharp=9, pipe=[70, 165], knock=.03, breath=.38, whine=0),
    "v12":     dict(amp=[1, .97, .99, .96, .98, .95, 1, .97, .96, .99, .95, .98], at=[i / 12 for i in range(12)], idle=42, rev=120, sharp=5, pipe=[96, 240], knock=.01, breath=.22, whine=0),
    "gardner": dict(amp=[1, .95, .98, .93, .97, .94], at=[i / 6 for i in range(6)], idle=20, rev=78, sharp=30, pipe=[62, 148], knock=.62, breath=.45, whine=0),
    "aec":     dict(amp=[1, .92, .96, .9, .98, .93], at=[i / 6 for i in range(6)], idle=22, rev=84, sharp=22, pipe=[74, 178], knock=.42, breath=.38, whine=420),
    "tvo":     dict(amp=[1, .8, .93, .84], at=[0, .25, .5, .75], idle=15, rev=37, sharp=17, pipe=[88, 176], knock=.12, breath=.30, whine=260),
    "marshall": dict(amp=[1], at=[0], idle=5.6, rev=12.5, sharp=9, pipe=[46, 104], knock=.55, breath=.55, whine=0),
    "crawler": dict(amp=[1, .97], at=[0, .5], idle=9.5, rev=22, sharp=15, pipe=[54, 120], knock=.58, breath=.48, whine=310),
    "roller":  dict(amp=[1, .85, .92, .8], at=[0, .25, .5, .75], idle=13, rev=31, sharp=25, pipe=[70, 150], knock=.50, breath=.36, whine=180),
    "single":  dict(amp=[1], at=[0], idle=6.4, rev=26, sharp=8, pipe=[98, 260], knock=.10, breath=.28, whine=0),
    "single_ohv": dict(amp=[1], at=[0], idle=7.2, rev=31, sharp=11, pipe=[122, 330], knock=.15, breath=.24, whine=0),
    "twin":    dict(amp=[1, .94], at=[0, .5], idle=13, rev=56, sharp=11, pipe=[112, 292], knock=.10, breath=.25, whine=0),
    "stroke2": dict(amp=[1], at=[0], idle=19, rev=88, sharp=6, pipe=[230, 610], knock=.02, breath=.20, whine=0),
}


def pnoise(n, rng, lo, hi):
    """Band-limited noise that repeats exactly after n samples."""
    f = np.fft.rfftfreq(n, 1 / RATE)
    spec = rng.normal(size=len(f)) + 1j * rng.normal(size=len(f))
    spec *= np.exp(-((np.log2(np.maximum(f, 1)) - np.log2((lo * hi) ** .5)) / (.5 * np.log2(hi / lo))) ** 2)
    y = np.fft.irfft(spec, n)
    return y / np.abs(y).max()


def ring(y, freqs, q=5.0, periodic=True):
    """Exhaust resonances as a filter; circular for loops."""
    n = len(y)
    f = np.fft.rfftfreq(n, 1 / RATE)
    h = 0.35 / (1 + (f / 260) ** 2)
    for k, c in enumerate(freqs):
        h = h + (0.9 if k == 0 else .5) / np.sqrt((1 - (f / c) ** 2) ** 2 + (f / (c * q)) ** 2 + 1e-3) / q * 1.6
    h[0] = 0
    return np.fft.irfft(np.fft.rfft(y) * h, n)


def norm(y, peak=.85, drive=1.5):
    y = y - y.mean()
    return np.tanh(drive * y / (np.percentile(np.abs(y), 99.7) + 1e-9)) * peak / np.tanh(drive)


def fade(y, a=.01, b=.08):
    e = np.ones(len(y))
    na, nb = int(a * RATE), int(b * RATE)
    e[:na] = np.linspace(0, 1, na)
    e[-nb:] *= np.linspace(1, 0, nb)
    return y * e


def write(name, y):
    OUT.mkdir(parents=True, exist_ok=True)
    sf.write(OUT / f"{name}.ogg", y.astype(np.float32), RATE, format="OGG", subtype="VORBIS")
    return len(y) / RATE


def fire(phase, spec, wob=None):
    """Combustion pulses. `phase` counts engine cycles (all cylinders once)."""
    y = np.zeros(len(phase))
    n = len(spec["at"])
    for a, at in zip(spec["amp"], spec["at"]):
        fr = (phase - at) % 1.0 * n
        g = a * (1 if wob is None else 1 + .16 * wob[(np.floor(phase - at).astype(int)) % len(wob)])
        y += g * np.exp(-spec["sharp"] * fr / 3) * np.minimum(1, fr * 60)
    return y


def loop(spec, rate, rng, load):
    n_cyl = len(spec["at"])
    cycles = max(6, int(round(1.9 * rate / n_cyl)))
    n = int(round(cycles * n_cyl / rate * RATE))
    phase = np.arange(n) / n * cycles
    f = fire(phase, spec, rng.normal(size=cycles))
    y = ring(f, spec["pipe"])
    y /= np.abs(y).max()
    y += spec["breath"] * (.35 + .5 * load) * pnoise(n, rng, 120, 900) * (.35 + f / f.max())
    y += spec["knock"] * (.8 + .5 * load) * pnoise(n, rng, 900, 4200) * (f / f.max()) ** 1.5
    if spec["whine"]:
        k = round(spec["whine"] * (1 + 1.2 * load) * n / RATE)
        y += .055 * np.sin(2 * np.pi * k * np.arange(n) / n) * (1 + .3 * np.sin(2 * np.pi * phase))
    return norm(y, .8, 1.3 + .5 * load)


def engine(name, spec, seed):
    rng = np.random.default_rng(seed)
    n_cyl = len(spec["at"])
    write(f"{name}_idle", loop(spec, spec["idle"], rng, 0))
    write(f"{name}_rev", loop(spec, spec["rev"], rng, 1))
    slow = spec["idle"] < 10
    hand = name in ("single", "single_ohv", "twin", "stroke2")      # kick starter instead of a starter motor
    t = np.arange(int((2.8 if slow else 2.3) * RATE)) / RATE
    catch = 1.25 if slow else .62 if hand else .95
    rate = np.where(t < catch, 0, spec["idle"] * (1 + 1.1 * np.exp(-((t - catch - .32) / .24) ** 2)))
    f = fire(np.cumsum(rate) / RATE / n_cyl, spec) * (t >= catch)
    y = ring(np.pad(f, (0, RATE)), spec["pipe"])[:len(t)]
    y = y / (np.abs(y).max() + 1e-9)
    noise = rng.normal(size=len(t))
    soft = np.convolve(noise, np.ones(24) / 24, "same")
    y += spec["knock"] * .5 * np.convolve(noise, np.ones(5) / 5, "same") * f / (f.max() + 1e-9)
    if hand:
        for at in (.05, .36):                                       # two prods of the kick starter
            y += .9 * soft * np.exp(-((t - at - .07) / .06) ** 2) + .3 * np.sin(2 * np.pi * 74 * t) * np.exp(-((t - at - .1) / .05) ** 2)
    elif name == "marshall":                                        # cartridge start
        y += 2.2 * soft * np.exp(-np.maximum(t - .5, 0) / .12) * (t >= .5) + .12 * soft
    else:
        turn = 3.2 if spec["knock"] > .3 else 5.2
        crank = np.exp(-3.2 * ((turn * t) % 1.0))
        motor = np.sin(2 * np.pi * (96 * t + 7 * np.cos(2 * np.pi * turn * t) / turn)) * .22 + .12 * np.sin(2 * np.pi * 288 * t)
        y += (soft * 1.6 * crank + motor * (.5 + .5 * crank)) * (t < catch + .1)
    write(f"{name}_start", fade(norm(y, .85), .01, .2))
    t = np.arange(int(1.5 * RATE)) / RATE
    rate = spec["idle"] * np.exp(-2.0 * t)
    f = fire(np.cumsum(rate) / RATE / n_cyl, spec, rng.normal(size=16)) * np.exp(-1.9 * t)
    y = ring(np.pad(f, (0, RATE)), spec["pipe"])[:len(t)]
    y = y / np.abs(y).max() + .5 * np.sin(2 * np.pi * 31 * t) * np.exp(-((t - .95) / .06) ** 2)
    write(f"{name}_stop", fade(norm(y, .75), .005, .3))


def tone_loop(name, freqs, secs, buzz, seed, peak=.72):
    rng = np.random.default_rng(seed)
    n = int(secs * RATE)
    i = np.arange(n) / n
    y = np.zeros(n)
    for f in freqs:
        k = round(f * secs)
        ph = 2 * np.pi * k * i
        for h, a in ((1, 1), (2, .5), (3, buzz), (4, buzz * .6), (5, buzz * .8), (7, buzz * .5), (9, buzz * .3)):
            y += a * np.sin(h * ph + h * .7)
    y += .05 * len(freqs) * pnoise(n, rng, 600, 3000)
    write(name, norm(y, peak, 1.2))


def bell(name, rate, f0, secs=2.0):
    """Winkworth-style electric bell or hand bell: struck partials wrapped round the loop."""
    n = int(secs * RATE)
    y = np.zeros(n)
    strokes = int(round(rate * secs))
    long = np.arange(n * 2) / RATE
    for s in range(strokes):
        hit = np.zeros(n * 2)
        for r, a, d in ((1, 1, 1.6), (2.0, .7, 2.6), (2.76, .8, 3.4), (4.1, .5, 5.5), (5.4, .45, 7), (8.9, .22, 14)):
            hit += a * np.sin(2 * np.pi * f0 * r * long) * np.exp(-d * 1.4 * long)
        hit *= .82 + .18 * (s % 2)
        y += np.roll(hit[:n] + hit[n:], int(s * n / strokes))
    write(name, norm(y, .7, 1.1))


def one_shot(name, secs, fn, seed, peak=.7):
    rng = np.random.default_rng(seed)
    t = np.arange(int(secs * RATE)) / RATE
    write(name, fade(norm(fn(t, rng), peak, 1.2), .002, .04))


def bp(rng, n, lo, hi):
    return pnoise(n, rng, lo, hi)


def noise_loop(name, secs, seed, bands, throb=0.0, grains=0, peak=.6):
    rng = np.random.default_rng(seed)
    n = int(secs * RATE)
    y = sum(a * pnoise(n, rng, lo, hi) for lo, hi, a in bands)
    i = np.arange(n) / n
    y *= 1 + throb * np.sin(2 * np.pi * round(6 * secs) * i)
    for _ in range(grains):                              # flying grit or churned mud, wrapped round the loop
        w = int(rng.uniform(.004, .016) * RATE)
        g = rng.normal(size=w) * np.exp(-np.arange(w) / w * 6) * rng.uniform(.3, 1.2)
        k = (rng.integers(n) + np.arange(w)) % n
        y[k] += g
    write(name, norm(y, peak, 1.1))


def main():
    for i, (name, spec) in enumerate(FAMILY.items()):
        engine(name, spec, 400 + i)
    tone_loop("horn_car", (415, 523), .5, .28, 1)
    tone_loop("horn_small", (466,), .5, .42, 2)
    tone_loop("horn_grand", (330, 392, 494), .5, .16, 3)
    tone_loop("horn_truck", (262, 330), .5, .38, 4)
    tone_loop("horn_bus", (233, 277), .5, .30, 5)
    tone_loop("horn_moto", (440,), .4, .55, 6)
    tone_loop("horn_tractor", (311,), .5, .60, 7)
    bell("bell_fire", 5.0, 940)
    bell("bell_police", 9.0, 1310)
    bell("bell_ambulance", 7.0, 1120)
    noise_loop("tyre_road", 2.0, 20, ((60, 240, .8), (300, 1200, .35)), .10)
    noise_loop("tyre_rough", 2.0, 21, ((50, 260, .9), (500, 2600, .25)), .22, 110)
    noise_loop("skid", 1.2, 22, ((700, 1500, .8), (1700, 3400, .3)), .15, 20)
    noise_loop("wet", 2.0, 23, ((400, 2400, .5), (1500, 6000, .45)), .08, 40)
    noise_loop("implement", 2.0, 24, ((60, 300, .8), (250, 1500, .4)), .30, 220)
    noise_loop("tracks", 1.6, 25, ((90, 500, .5), (900, 2600, .2)), .0, 60)
    noise_loop("pump", 1.6, 26, ((120, 700, .5),), .35)
    one_shot("gear", .34, lambda t, r: bp(r, len(t), 300, 2200) * (np.exp(-((t - .03) / .012) ** 2) + .8 * np.exp(-((t - .17) / .018) ** 2))
             + .4 * np.sin(2 * np.pi * 150 * t) * np.exp(-22 * t), 30)
    one_shot("gear_heavy", .5, lambda t, r: bp(r, len(t), 180, 1400) * (np.exp(-((t - .04) / .02) ** 2) + np.exp(-((t - .27) / .03) ** 2))
             + .6 * np.sin(2 * np.pi * 88 * t) * np.exp(-14 * t) + .15 * np.sin(2 * np.pi * (380 - 260 * t) * t) * (t > .05) * (t < .25), 31)
    one_shot("spring", .5, lambda t, r: .8 * np.sin(2 * np.pi * 62 * t) * np.exp(-13 * t) + .5 * bp(r, len(t), 250, 1100) * np.exp(-20 * t)
             + .16 * np.sin(2 * np.pi * (520 + 60 * np.sin(38 * t)) * t) * np.exp(-((t - .18) / .07) ** 2), 32)
    one_shot("door_open", .32, lambda t, r: bp(r, len(t), 500, 2600) * np.exp(-((t - .03) / .014) ** 2) + .3 * bp(r, len(t), 200, 800) * np.exp(-9 * t), 33)
    one_shot("door_close", .36, lambda t, r: 1.1 * np.sin(2 * np.pi * 96 * t) * np.exp(-19 * t) + .8 * bp(r, len(t), 260, 1800) * np.exp(-30 * t), 34)
    one_shot("tailboard", .7, lambda t, r: .9 * np.sin(2 * np.pi * 74 * t) * np.exp(-9 * t) + bp(r, len(t), 400, 3000) * (np.exp(-24 * t) + .5 * np.exp(-((t - .22) / .05) ** 2)), 35)
    n = int(1.6 * RATE)
    i = np.arange(n) / n
    y = .5 * np.sin(2 * np.pi * 152 * i * 1.0) + .25 * np.sin(2 * np.pi * 912 * i) + .3 * pnoise(n, np.random.default_rng(36), 200, 1500)
    write("hydraulic", norm(y, .5))
    files = sorted(OUT.glob("*.ogg"))
    print(f"{len(files)} sounds, {sum(f.stat().st_size for f in files) // 1024} KiB")


if __name__ == "__main__":
    main()
