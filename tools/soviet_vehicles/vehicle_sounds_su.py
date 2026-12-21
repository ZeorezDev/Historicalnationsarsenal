"""Original synthesized engine, horn and siren sounds for the hna_su MTS pack (no samples, fixed seeds).

Writes vehicles/hna_su/assets/hna_su/sounds/<name>.ogg, the names vehicles/defs_su/common_su.vehicle_sounds uses:
  engine_gas_start / engine_gas_run / engine_gas_stop        - side-valve petrol engines of cars, trucks, tractors
  engine_diesel_start / engine_diesel_run / engine_diesel_stop - YaAZ, M-17 and D-54 diesels (harder knock)
  engine_moto_*                                              - air-cooled motorcycle twins (written, used by bikes)
  horn_car, horn_truck, horn_moto, siren
The run loops are exact whole numbers of firing cycles so MTS can loop them without a click; MTS raises the pitch
with engine rpm. Usage: python -I tools/soviet_vehicles/vehicle_sounds_su.py
"""
import pathlib
import numpy as np
import soundfile as sf

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "vehicles/hna_su/assets/hna_su/sounds"
RATE = 44100


def lowpass(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def pulses(t, freq, sharp, rng, jitter=0.02):
    """Train of combustion pulses at `freq` Hz with a little cycle-to-cycle variation."""
    phase = np.cumsum(np.full(len(t), freq / RATE) * (1 + jitter * lowpass(rng.normal(size=len(t)), 2000)))
    frac = phase % 1.0
    return np.exp(-sharp * frac) * (1 + 0.25 * np.sin(2 * np.pi * np.floor(phase) * 0.37))


def engine_tone(t, f, rng, diesel=False, moto=False):
    fire = pulses(t, f, 26 if diesel else 14 if not moto else 20, rng)
    body = lowpass(fire - fire.mean(), 18 if diesel else 26 if not moto else 12)
    rumble = lowpass(rng.normal(size=len(t)), 90) * (0.9 if diesel else 0.5)
    harm = 0.35 * np.sin(2 * np.pi * f * 0.5 * t) + 0.18 * np.sin(2 * np.pi * f * 2 * t)
    knock = (lowpass(rng.normal(size=len(t)), 3) * fire * (0.55 if diesel else 0.08))
    y = 1.4 * body + rumble + harm + knock
    if moto:
        y += 0.25 * lowpass(rng.normal(size=len(t)), 6) * fire
    return y


def norm(y, peak=0.9):
    y = y - np.mean(y)
    return np.tanh(1.6 * y / (np.max(np.abs(y)) + 1e-9)) * peak / np.tanh(1.6)


def fade(y, a=0.01, b=0.05):
    n = len(y)
    env = np.ones(n)
    na, nb = int(a * RATE), int(b * RATE)
    if na:
        env[:na] = np.linspace(0, 1, na)
    if nb:
        env[-nb:] = np.linspace(1, 0, nb)
    return y * env


def write(name, y):
    OUT.mkdir(parents=True, exist_ok=True)
    sf.write(OUT / f"{name}.ogg", y.astype(np.float32), RATE, format="OGG", subtype="VORBIS")
    print(f"{name}.ogg  {len(y) / RATE:.2f} s")


def family(name, idle, diesel=False, moto=False, seed=0):
    rng = np.random.default_rng(seed)
    # run loop: whole number of firing cycles so the loop point is seamless
    cycles = int(round(idle * 1.6))
    dur = cycles / idle
    t = np.arange(int(round(dur * RATE))) / RATE
    run = engine_tone(t, idle, rng, diesel, moto)
    n = len(run)
    xf = int(0.08 * RATE)                       # crossfade the tail into the head
    w = np.linspace(0, 1, xf)
    run[:xf] = run[:xf] * w + run[n - xf:] * (1 - w)
    run = norm(run[: n - xf] if n > 2 * xf else run, 0.8)
    write(f"engine_{name}_run", run)

    # start: starter motor whine and cranking, catches, revs up, settles to idle
    T = 2.4
    t = np.arange(int(T * RATE)) / RATE
    crank_f = 4.5 if diesel else 6.0
    crank = pulses(t, crank_f, 4, rng, 0.05) * (t < 1.0)
    whine = np.sin(2 * np.pi * (180 + 40 * t) * t) * 0.18 * (t < 1.05)
    rev = idle * (1 + 1.4 * np.exp(-((t - 1.35) / 0.28) ** 2))
    f = np.where(t < 1.0, crank_f, rev)
    phase_f = np.cumsum(f) / RATE
    fire = np.exp(-(14 if not diesel else 24) * (phase_f % 1.0))
    caught = lowpass(fire - fire.mean(), 22) * 1.4 * (t >= 0.95)
    y = lowpass(crank - crank.mean(), 40) * 1.2 + whine + caught
    y += lowpass(rng.normal(size=len(t)), 60) * np.where(t >= 0.95, 0.6 if diesel else 0.35, 0.15)
    write(f"engine_{name}_start", fade(norm(y, 0.85), 0.01, 0.15))

    # stop: rpm falls away, last few strokes, a shudder
    T = 1.6
    t = np.arange(int(T * RATE)) / RATE
    f = idle * np.exp(-2.2 * t) + 2.0
    phase_f = np.cumsum(f) / RATE
    fire = np.exp(-16 * (phase_f % 1.0)) * np.exp(-1.6 * t)
    y = lowpass(fire - fire.mean(), 24) * 1.5 + lowpass(rng.normal(size=len(t)), 80) * 0.4 * np.exp(-3 * t)
    y += (0.6 if diesel else 0.3) * np.exp(-((t - 0.9) / 0.05) ** 2) * lowpass(rng.normal(size=len(t)), 8)
    write(f"engine_{name}_stop", fade(norm(y, 0.8), 0.005, 0.2))


def horn(name, freqs, dur, buzz, seed):
    rng = np.random.default_rng(seed)
    t = np.arange(int(dur * RATE)) / RATE
    y = np.zeros_like(t)
    for k, f in enumerate(freqs):
        # electromagnetic horn: a buzzing diaphragm, rich odd harmonics, slight warble
        ph = 2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * 5.2 * t + k)
        sq = np.sign(np.sin(ph)) * 0.6 + np.sin(ph) * 0.4
        y += sq + buzz * np.sin(3 * ph) + 0.5 * buzz * np.sin(5 * ph)
    y = lowpass(y, 5) + 0.03 * rng.normal(size=len(t))
    y = norm(y, 0.75)
    # loopable: cut at an exact period of the lowest tone and crossfade
    per = int(RATE / freqs[0])
    n = (len(y) // per) * per
    y = y[:n]
    xf = per * 6
    w = np.linspace(0, 1, xf)
    y[:xf] = y[:xf] * w + y[n - xf:] * (1 - w)
    write(name, y[: n - xf])


def siren(seed):
    t = np.arange(int(4.0 * RATE)) / RATE
    # hand-cranked mechanical siren: rises and falls over the 4 s loop
    f = 520 + 380 * (0.5 - 0.5 * np.cos(2 * np.pi * t / 4.0))
    ph = np.cumsum(2 * np.pi * f / RATE)
    y = np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)
    y += 0.05 * lowpass(np.random.default_rng(seed).normal(size=len(t)), 4)
    write("siren", norm(y, 0.7))


if __name__ == "__main__":
    family("gas", idle=11.0, seed=11)
    family("diesel", idle=8.5, diesel=True, seed=12)
    family("moto", idle=15.0, moto=True, seed=13)
    horn("horn_car", [392.0, 494.0], 1.2, 0.25, 21)
    horn("horn_truck", [233.0, 294.0], 1.2, 0.35, 22)
    horn("horn_moto", [415.0], 1.0, 0.30, 23)
    siren(31)
