"""Synthesize original, distinctive Soviet aircraft engine & auxiliary aviation audio assets (OGG Vorbis)."""
from __future__ import annotations
from pathlib import Path
import json
import numpy as np
import soundfile as sf
from roster import roster

ROOT = Path(__file__).resolve().parents[2]
SOUNDS_DIR = ROOT / "src/aviation/resources/assets/hna_aviation/sounds"
SOUNDS_JSON = ROOT / "src/aviation/resources/assets/hna_aviation/sounds.json"


def _fade_loop(y: np.ndarray, rate: int, edge_ms: float = 18.0) -> np.ndarray:
    n = int(rate * edge_ms / 1000.0)
    ramp = np.linspace(0.0, 1.0, n)
    y[:n] *= ramp
    y[-n:] *= ramp[::-1]
    peak = float(np.max(np.abs(y))) or 1.0
    return np.clip(y / peak * 0.84, -0.98, 0.98).astype(np.float32)


def _lowpass(noise: np.ndarray, tap: int) -> np.ndarray:
    k = np.hanning(max(3, tap))
    k /= np.sum(k)
    return np.convolve(noise, k, mode="same")


def synth_engine(spec: dict, idx: int) -> np.ndarray:
    rate = 22050
    dur = 2.0
    t = np.arange(int(rate * dur), dtype=np.float64) / rate
    rng = np.random.default_rng(9100 + idx * 137)
    kind = spec["audio_kind"]
    noise = rng.standard_normal(len(t))
    # Ensure exact 0.5 Hz integer-multiple frequencies so 2.0s loops smoothly
    detune = 0.5 * (idx % 7)

    if kind.startswith("jet_"):
        twin = "twin" in kind
        centrifugal = any(k in kind for k in ("rd45", "rd500", "vk1"))
        comp_f = (1180.0 if centrifugal else 860.0) + idx * 11.5
        comp2_f = comp_f * (1.498 if centrifugal else 1.335)
        roar = _lowpass(noise, 29 if "vk1" in kind else 21) * 0.52
        rush = _lowpass(noise, 7) * 0.22
        whine = 0.16 * np.sin(2 * np.pi * comp_f * t + 0.25 * np.sin(2 * np.pi * 3.0 * t))
        whine += 0.08 * np.sin(2 * np.pi * comp2_f * t)
        rumble_f = 58.0 + detune
        rumble = 0.19 * np.sin(2 * np.pi * rumble_f * t) + 0.09 * np.sin(2 * np.pi * (rumble_f * 2) * t)
        if twin:
            whine += 0.12 * np.sin(2 * np.pi * (comp_f + 6.5) * t)
            rumble *= 0.85 + 0.15 * np.sin(2 * np.pi * 1.5 * t)
        y = roar + rush + whine + rumble
        return _fade_loop(y, rate)

    # Piston propeller aircraft
    engines = spec["engines"]
    blades = max(2, spec["blades"])
    if "radial5" in kind:
        base_f = 24.5 + detune * 0.5
        harmonics = [(1, 0.36), (2.5, 0.28), (5, 0.22), (7.5, 0.10)]
        wash_tap = 15
    elif "radial7" in kind:
        base_f = 29.0 + detune * 0.5
        harmonics = [(1, 0.30), (3.5, 0.32), (7, 0.20), (10.5, 0.09)]
        wash_tap = 17
    elif "radial9" in kind:
        base_f = (31.0 if "early" in kind else 34.5) + detune * 0.5
        harmonics = [(1, 0.28), (2, 0.16), (4.5, 0.34), (9, 0.18)]
        wash_tap = 19
    elif "radial14" in kind or "twin_radial" in kind or "quad_radial" in kind:
        base_f = (38.0 if "hi" in kind else 35.5) + detune * 0.5
        harmonics = [(1, 0.26), (2, 0.22), (3.5, 0.28), (7, 0.24), (14, 0.08)]
        wash_tap = 23
    else:
        # Inline V12
        base_f = (43.0 if "hi" in kind else 39.5 if "klimov" in kind else 37.0) + detune * 0.5
        harmonics = [(1, 0.22), (2, 0.26), (3, 0.32), (6, 0.24), (12, 0.10)]
        wash_tap = 17

    def one_motor(f0: float, seed_off: int) -> np.ndarray:
        ph = 2 * np.pi * (f0 * t + 0.018 * np.sin(2 * np.pi * 2.0 * t + seed_off))
        sig = np.zeros_like(t)
        for mult, amp in harmonics:
            sig += amp * np.sin(ph * mult + 0.2 * mult)
        # Propeller blade-pass slap
        blade_f = f0 * blades * 0.52
        sig += 0.18 * np.sin(2 * np.pi * blade_f * t) + 0.07 * np.sin(4 * np.pi * blade_f * t)
        # Supercharger whistle on high-output fighters
        if any(k in kind for k in ("hi", "klimov", "am38", "am42", "ash82")):
            sig += 0.045 * np.sin(2 * np.pi * (f0 * 19.0) * t)
        # Exhaust pulse envelope
        sig *= 0.78 + 0.22 * np.sin(ph * 0.5)
        return sig

    if engines == 1:
        core = one_motor(base_f, 0)
    elif engines == 2:
        core = 0.56 * one_motor(base_f, 0) + 0.54 * one_motor(base_f + 1.0, 2)
    else:
        core = (
            0.31 * one_motor(base_f - 0.5, 0)
            + 0.31 * one_motor(base_f + 0.5, 1)
            + 0.29 * one_motor(base_f + 1.0, 2)
            + 0.28 * one_motor(base_f - 1.0, 3)
        )

    wash = _lowpass(noise, wash_tap) * (0.22 + 0.03 * engines)
    return _fade_loop(core + wash, rate)


def synth_aux(rate: int = 22050) -> dict[str, tuple[np.ndarray, str]]:
    rng = np.random.default_rng(19450509)
    out = {}

    # 1. Piston engine starter inertia whine + cylinder catch
    t = np.arange(int(rate * 1.15)) / rate
    crank_f = np.where(t < 0.55, 180 + 210 * (t / 0.55), 35 + 18 * (t - 0.55))
    ph = 2 * np.pi * np.cumsum(crank_f) / rate
    cough = np.exp(-((t - 0.56) ** 2) / 0.004) * 0.75 + np.exp(-((t - 0.72) ** 2) / 0.006) * 0.55
    piston_start = (0.26 * np.sin(ph) + 0.18 * np.sin(ph * 2.5) + cough * _lowpass(rng.standard_normal(len(t)), 15))
    piston_start *= np.minimum(1.0, t * 25) * np.minimum(1.0, (1.15 - t) * 8)
    out["engine_start_piston"] = (piston_start, "hna.flight.sub.start")

    # 2. Piston engine shutdown clatter & compression stop
    t = np.arange(int(rate * 0.85)) / rate
    f_down = 34 * np.exp(-2.6 * t) + 4
    ph = 2 * np.pi * np.cumsum(f_down) / rate
    piston_stop = (0.38 * np.sin(ph) + 0.24 * np.sin(ph * 3) + 0.14 * _lowpass(rng.standard_normal(len(t)), 19)) * np.exp(-2.4 * t)
    out["engine_stop_piston"] = (piston_stop, "hna.flight.sub.stop")

    # 3. Early turbojet starter spool + combustion light-off
    t = np.arange(int(rate * 1.45)) / rate
    jf = 260 + 820 * (t / 1.45) ** 1.35
    jph = 2 * np.pi * np.cumsum(jf) / rate
    ignite = 1.0 / (1.0 + np.exp(-(t - 0.48) * 16))
    jet_start = (0.22 * np.sin(jph) + 0.38 * ignite * _lowpass(rng.standard_normal(len(t)), 21))
    jet_start *= np.minimum(1.0, t * 18) * np.minimum(1.0, (1.45 - t) * 6)
    out["engine_start_jet"] = (jet_start, "hna.flight.sub.start")

    # 4. Early turbojet turbine spool-down whine
    t = np.arange(int(rate * 1.15)) / rate
    jf = 980 * np.exp(-1.7 * t) + 120
    jph = 2 * np.pi * np.cumsum(jf) / rate
    jet_stop = (0.25 * np.sin(jph) + 0.22 * _lowpass(rng.standard_normal(len(t)), 23)) * np.exp(-2.1 * t)
    out["engine_stop_jet"] = (jet_stop, "hna.flight.sub.stop")

    # 5. Hydraulic / mechanical landing gear actuator + lock clunk
    t = np.arange(int(rate * 0.90)) / rate
    whir = 0.22 * np.sin(2 * np.pi * (215 + 25 * np.sin(2 * np.pi * 2.2 * t)) * t) + 0.11 * np.sin(2 * np.pi * 430 * t)
    clunk = np.exp(-((t - 0.80) ** 2) / 0.0008) * 0.65 * np.sin(2 * np.pi * 135 * t)
    gear = (whir * (t < 0.81) + clunk) * np.minimum(1.0, t * 30) * np.minimum(1.0, (0.90 - t) * 18)
    out["gear_move"] = (gear, "hna.flight.sub.gear")

    # 6. Cockpit throttle / mechanical lever detent click
    t = np.arange(int(rate * 0.12)) / rate
    click = (0.55 * np.sin(2 * np.pi * 620 * t) + 0.35 * rng.standard_normal(len(t))) * np.exp(-42 * t)
    out["cockpit_control"] = (click, "hna.flight.sub.cockpit")

    # 7. High-speed slipstream airflow wind rush
    t = np.arange(int(rate * 1.25)) / rate
    wind = _lowpass(rng.standard_normal(len(t)), 31) * np.sin(np.pi * t / 1.25)
    out["flight_wind"] = (wind, "hna.flight.sub.wind")

    # 8. Runway tire chirp & oleo thump on touchdown
    t = np.arange(int(rate * 0.38)) / rate
    chirp_f = 520 + 260 * np.exp(-18 * t)
    chirp = 0.34 * np.sin(2 * np.pi * np.cumsum(chirp_f) / rate) * np.exp(-14 * t)
    thump = 0.52 * np.sin(2 * np.pi * 72 * t) * np.exp(-11 * t)
    out["touchdown"] = (chirp + thump, "hna.flight.sub.touchdown")

    # 9. Seaplane hull water splash & spray
    t = np.arange(int(rate * 0.65)) / rate
    splash = (_lowpass(rng.standard_normal(len(t)), 11) * 0.55 + _lowpass(rng.standard_normal(len(t)), 35) * 0.45) * np.exp(-4.2 * t)
    splash *= np.minimum(1.0, t * 40)
    out["water_splash"] = (splash, "hna.flight.sub.splash")

    # 10. Soviet ShKAS / UBS rapid aircraft machine-gun burst crack
    t = np.arange(int(rate * 0.18)) / rate
    mg = (0.65 * _lowpass(rng.standard_normal(len(t)), 5) + 0.42 * np.sin(2 * np.pi * 195 * t)) * np.exp(-24 * t)
    mg += 0.38 * np.roll(mg, int(rate * 0.048)) * (t > 0.048)
    out["air_mg_su"] = (mg, "hna.flight.sub.fire")

    # 11. Soviet ShVAK / Berezin B-20 20 mm aircraft autocannon bark
    t = np.arange(int(rate * 0.24)) / rate
    can = (0.72 * _lowpass(rng.standard_normal(len(t)), 7) + 0.55 * np.sin(2 * np.pi * 128 * np.exp(-6 * t) * t)) * np.exp(-17 * t)
    out["air_cannon_su"] = (can, "hna.flight.sub.fire")

    # 12. Soviet VYa-23 / NS-23 / N-37 heavy attack & jet cannon thump
    t = np.arange(int(rate * 0.30)) / rate
    hvy = (0.75 * _lowpass(rng.standard_normal(len(t)), 11) + 0.68 * np.sin(2 * np.pi * 86 * np.exp(-5 * t) * t)) * np.exp(-13 * t)
    out["air_heavy_su"] = (hvy, "hna.flight.sub.fire")

    return out


def main():
    SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
    events = json.loads(SOUNDS_JSON.read_text(encoding="utf-8"))
    # Keep all existing de_* entries intact
    events = {k: v for k, v in events.items() if k.startswith("de_")}

    for name, (wave, sub) in synth_aux().items():
        peak = float(np.max(np.abs(wave))) or 1.0
        norm = np.clip(wave / peak * 0.86, -0.98, 0.98).astype(np.float32)
        sf.write(SOUNDS_DIR / f"{name}.ogg", norm, 22050, format="OGG", subtype="VORBIS")
        events[name] = {"sounds": [f"hna_aviation:{name}"], "subtitle": sub}

    for idx, spec in enumerate(roster()):
        aid = spec["id"]
        wave = synth_engine(spec, idx)
        sf.write(SOUNDS_DIR / f"{aid}.ogg", wave, 22050, format="OGG", subtype="VORBIS")
        events[aid] = {"sounds": [f"hna_aviation:{aid}"], "subtitle": f"entity.hna_aviation.{aid}"}

    SOUNDS_JSON.write_text(json.dumps(events, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Synthesized {len(roster())} Soviet aircraft engine OGGs + 12 auxiliary aviation sounds ({len(events)} total sound events).")


if __name__ == "__main__":
    main()
