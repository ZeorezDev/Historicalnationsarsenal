"""Procedurally synthesises the mod's original sound effects (no recordings, no third-party samples).
Writes mono 44.1 kHz Ogg Vorbis files to assets/historical_nations_arsenal/sounds/ and sounds.json.
Usage: python tools/make_sounds.py"""
import json, os
import numpy as np
import soundfile as sf

SR = 44100
OUT = "src/main/resources/assets/historical_nations_arsenal/sounds"
rng = np.random.default_rng(1936)

def t(sec): return np.arange(int(SR * sec)) / SR
def env(x, attack, decay):
    n = len(x); tt = np.arange(n) / SR
    return x * np.minimum(1, tt / max(attack, 1e-4)) * np.exp(-tt / decay)
def lowpass(x, a):  # one-pole low-pass, a in (0,1): smaller = darker
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x): acc += a * (v - acc); y[i] = acc
    return y
def noise(sec): return rng.uniform(-1, 1, int(SR * sec))
def norm(x, peak=0.9): return x / (np.max(np.abs(x)) + 1e-9) * peak
def pad(x, sec): return np.concatenate([x, np.zeros(int(SR * sec))])

def shot(body_decay, crack_decay, tone, tail, dark):
    n = noise(tail)
    crack = env(n.copy(), 0.0005, crack_decay)
    body = env(lowpass(n, dark), 0.001, body_decay)
    thump = env(np.sin(2 * np.pi * tone * t(tail)) * np.exp(-t(tail) * 30), 0.001, body_decay)
    echo = np.roll(body, int(SR * 0.09)) * 0.25 + np.roll(body, int(SR * 0.21)) * 0.12
    return norm(0.55 * crack + 1.0 * body + 0.6 * thump + echo)

def click(freq=3200, sec=0.03, decay=0.004):
    return env(np.sin(2 * np.pi * freq * t(sec)) + 0.5 * noise(sec), 0.0002, decay)
def seq(parts, total):
    out = np.zeros(int(SR * total))
    for at, sig, gain in parts:
        i = int(SR * at); out[i:i + len(sig)] += sig[:len(out) - i] * gain
    return norm(out, 0.8)
def rattle(sec, rate, f):
    out = np.zeros(int(SR * sec))
    for k in range(int(sec * rate)):
        c = click(f * (0.9 + 0.2 * rng.random()), 0.02, 0.003); i = int(k * SR / rate); out[i:i + len(c)] += c[:len(out) - i]
    return out

S = {
 "shot/rifle": [shot(0.12, 0.01, 70, 0.9, 0.08) for _ in range(3)],
 "shot/pistol": [shot(0.06, 0.006, 110, 0.5, 0.15) for _ in range(3)],
 "shot/smg": [shot(0.05, 0.005, 95, 0.35, 0.12) for _ in range(3)],
 "shot/mg": [shot(0.045, 0.004, 80, 0.3, 0.1) for _ in range(3)],
 "shot/assault": [shot(0.07, 0.006, 85, 0.45, 0.1) for _ in range(3)],
 "shot/launcher": [norm(env(lowpass(noise(1.2), 0.03), 0.02, 0.35) + 0.4 * env(noise(1.2), 0.001, 0.05))],
 "reload/bolt": [seq([(0.0, click(1800, 0.05, 0.01), 1), (0.25, click(1200, 0.06, 0.012), 1), (0.6, rattle(0.4, 18, 2600), 0.6),
                      (1.15, click(1400, 0.06, 0.012), 1), (1.4, click(2000, 0.05, 0.01), 1)], 1.6)],
 "reload/magazine": [seq([(0.0, click(1500, 0.05, 0.01), 1), (0.35, env(noise(0.15), 0.001, 0.03), 0.4),
                          (0.9, click(1100, 0.06, 0.015), 1), (1.3, click(2200, 0.05, 0.008), 1)], 1.5)],
 "reload/belt": [seq([(0.0, click(900, 0.08, 0.02), 1), (0.4, rattle(0.7, 25, 2000), 0.7), (1.4, click(1000, 0.08, 0.02), 1),
                      (2.0, click(1600, 0.06, 0.012), 1)], 2.3)],
 "reload/pistol": [seq([(0.0, click(1900, 0.04, 0.008), 1), (0.5, click(1300, 0.05, 0.01), 1), (0.8, click(2400, 0.04, 0.008), 1)], 1.0)],
 "empty": [norm(click(2600, 0.05, 0.006), 0.6)],
 "grenade/throw": [norm(env(lowpass(noise(0.4), 0.25), 0.05, 0.12), 0.5)],
 "equipment/binoculars": [norm(seq([(0, click(900, 0.06, 0.02), 1), (0.12, click(700, 0.06, 0.02), 1)], 0.3), 0.4)],
 "equipment/bandage": [norm(env(lowpass(noise(0.8), 0.4), 0.1, 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t(0.8))), 0.45)],
 "equipment/telephone": [norm(pad(np.sin(2 * np.pi * 440 * t(0.9)) * (np.sin(2 * np.pi * 20 * t(0.9)) > 0) * np.exp(-t(0.9) * 0.5), 0.1), 0.5)],
 "equipment/toolkit": [seq([(0, click(3000, 0.05, 0.01), 1), (0.2, click(2500, 0.05, 0.01), 1), (0.45, click(3400, 0.05, 0.012), 1)], 0.7)],
 "equipment/pack": [norm(env(lowpass(noise(0.5), 0.3), 0.03, 0.12), 0.5)],
}
os.makedirs(OUT, exist_ok=True)
sounds = {}
for key, variants in S.items():
    os.makedirs(os.path.join(OUT, os.path.dirname(key)), exist_ok=True)
    names = []
    for i, sig in enumerate(variants):
        name = f"{key}{i + 1}" if len(variants) > 1 else key
        sf.write(os.path.join(OUT, name + ".ogg"), np.asarray(sig, dtype=np.float32), SR, format="OGG", subtype="VORBIS")
        names.append("historical_nations_arsenal:" + name)
    event = key.replace("/", ".")
    sounds[event] = {"subtitle": "subtitles.historical_nations_arsenal." + event, "sounds": names}
json.dump(sounds, open("src/main/resources/assets/historical_nations_arsenal/sounds.json", "w"), indent=1)
print(len(sounds), "events")
