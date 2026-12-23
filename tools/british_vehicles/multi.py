"""Multiplayer sync trial: a production dedicated server drives vehicles, two real clients write down what they see.

python tools/british_vehicles/multi.py <name>        (JAVA_HOME = JDK 17, needs build/crew-launch.json)
The first client rides in lane one, the second flies beside it. Positions are compared at the same game tick.
"""
import bisect, json, math, os, pathlib, shutil, statistics, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/british_vehicles"))
import fleet_trial as ft
from gallery import quote
OUT = ROOT / "build/gb_vehicles/multi"
LANES = ["hna_gb.gb_bedford_oy+hna_gb.gb_trailer_water", "hna_gb.gb_austin_10", "hna_gb.gb_norton_big4", "hna_de.de_opel_blitz", "hna_su.su_zis_5"]
PORT = 25981


def server(d):
    d.mkdir(parents=True); (d / "mods").mkdir(); (d / "config").mkdir()
    subprocess.run(["cmd", "/c", "mklink", "/J", str(d / "libraries"), str(ft.SRC / "libraries")], check=True, stdout=subprocess.DEVNULL)
    shutil.copy(ft.SRC / "eula.txt", d); shutil.copy(ft.SRC / "config/mtsconfig.json", d / "config")
    for m in ("historical_nations-14.2.1", "immersive_aircraft-1.4.1", "mts-23.0.0", "open-parties-and-claims-forge-1.20.1-0.33.0", "recruits-1.15.2", "workers-1.20.1-1.7.9.1-all"):
        os.link(ft.SRC / f"mods/{m}.jar", d / f"mods/{m}.jar")
    for m in ("historical_nations_arsenal", "hna_german_vehicles", "hna_soviet_vehicles", "hna_british_vehicles"):
        shutil.copy(ROOT / f"build/libs/{m}-{ft.version}.jar", d / "mods")
    (d / "server.properties").write_text(f"server-ip=127.0.0.1\nserver-port={PORT}\nonline-mode=false\nenforce-secure-profile=false\nlevel-type=minecraft:flat\ngamemode=creative\nallow-flight=true\n"
                                         "level-name=fleet\nview-distance=6\nsimulation-distance=6\nmax-tick-time=-1\ngenerate-structures=false\nspawn-protection=0\n")
    (d / "lanes.txt").write_text("\n".join(LANES) + "\n")
    return subprocess.Popen([ft.JAVA, "-Xmx2200M", "-XX:ActiveProcessorCount=4", "-Dhna.fleettrial=lanes.txt", "-Dhna.fleettrial.players=2", "@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt", "nogui"],
                            cwd=d, stdout=(d / "server.log").open("wb"), stderr=subprocess.STDOUT, stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)


def client(d, name):
    c = d / name
    c.mkdir(); (c / "mods").mkdir(); (c / "config").mkdir(); (c / "classes").mkdir()
    for p in ("german", "soviet", "british"):
        shutil.copy(ROOT / f"build/libs/hna_{p}_vehicles-{ft.version}.jar", c / "mods")
    shutil.copy(ROOT / "build/armor-test/config/mtsconfig.json", c / "config")
    (c / "options.txt").write_text("onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:6\nnarrator:0\nskipMultiplayerWarning:true\nmaxFps:60\nenableVsync:false\n")
    q = json.loads((ROOT / "build/crew-launch.json").read_text())
    a = q["arguments"]; i = a.index("--quickPlaySingleplayer"); a = a[:i] + ["--quickPlayMultiplayer", f"127.0.0.1:{PORT}"] + a[i + 2:]
    a[a.index("--username") + 1] = name
    java = pathlib.Path(ft.JAVA)
    (c / "javac.args").write_text("\n".join(map(quote, ["-proc:none", "-encoding", "UTF-8", "-classpath", q["classpath"], "-d", str(c / "classes"), str(ROOT / "tools/british_vehicles/SyncWatch.java")])))
    r = subprocess.run([str(java.with_name("javac.exe")), "@javac.args"], cwd=c, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-3000:])
    vm = [v for v in q["vm"] if v != "-version" and not v.startswith(("-Dhna.", "-Xmx"))] + ["-Xmx3G", "-XX:ActiveProcessorCount=5"]
    (c / "game.args").write_text("\n".join(map(quote, vm + ["-classpath", q["classpath"] + os.pathsep + str(c / "classes"), q["main"]] + a)))
    env = dict(os.environ, MOD_CLASSES=q["mods"] + ";historical_nations_arsenal%%" + str(c / "classes"), ALSOFT_DRIVERS="null")
    return subprocess.Popen([ft.JAVA, "@game.args"], cwd=c, env=env, stdout=(c / "console.log").open("wb"), stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)


def read(f):
    cars, people = {}, {}
    for l in f.read_text(errors="replace").splitlines():
        t = l.split()
        if t[0] == "V" and len(t) == 15:
            cars.setdefault((t[2], t[3]), {})[int(t[1])] = ([float(x) for x in t[4:12]], t[12] == "true", float(t[13]), float(t[14]))
        elif t[0] == "P" and len(t) == 7:
            people.setdefault(t[2], {})[int(t[1])] = ([float(x) for x in t[3:6]], t[6] == "true")
    return cars, people


def compare(d, names):
    sc, sp = read(d / "sync-server.txt"); bad = 0
    lead = min(sc, key=lambda k: min(v[0][0] for v in sc[k].values()))
    for n in names:
        cc, cp = read(d / n / "sync-client.txt")
        print(f"== {n}: sees {len(cc)} of {len(sc)} vehicles")
        bad += len(cc) < len(sc)
        for key, track in sc.items():
            mine = cc.get(key)
            if not mine:
                print("  NOT SEEN", key[1]); continue
            gaps, turns, engine, rest = [], [], 0, []
            ticks = sorted(track)
            for g, (p, on, rpm, fuel) in track.items():
                # the client clock runs a few ticks beside the server's: take the nearest of +-6 ticks along the path
                near = [mine[g + k] for k in range(-6, 7) if g + k in mine]
                if not near:
                    continue
                best = min(near, key=lambda m: math.dist(m[0][:3], p[:3]))
                gaps.append(math.dist(best[0][:3], p[:3])); turns.append(abs((best[0][3] - p[3] + 180) % 360 - 180)); engine += best[1] != on
                i = bisect.bisect_left(ticks, g)
                if i and math.dist(track[ticks[i - 1]][0][:3], p[:3]) < .002:
                    rest.append(gaps[-1])
            if not gaps:
                print("  NO COMMON TICKS", key[1]); bad += 1; continue
            gaps.sort(); q = gaps[int(len(gaps) * .95)]
            ok = q < .75 and max(turns) < 15 and (not rest or statistics.median(rest) < .15); bad += not ok
            print(f"  {'ok ' if ok else 'BAD'} {key[1]:<24} samples {len(gaps):>4}  gap median {statistics.median(gaps):.3f} 95% {q:.3f} max {gaps[-1]:.3f} m  at rest {statistics.median(rest) if rest else 0:.3f} m  heading max {max(turns):.1f} deg  engine state differs {engine}")
        ride = [(g, x) for g, x in cp.get(n, {}).items() if x[1]]
        if ride:
            car = cc[lead]; far = [math.dist(x[0], car[g][0][:3]) for g, x in ride if g in car]
            print(f"  passenger ride: {len(far)} ticks aboard {lead[1]}, distance to vehicle origin {min(far):.2f}..{max(far):.2f} m")
    return bad


def main():
    d = OUT / sys.argv[1]; names = ["RiderOne", "WatcherTwo"]; begun = time.time()
    s = server(d); cs = []
    try:
        cs = []
        while b"Done (" not in (d / "server.log").read_bytes():
            time.sleep(1)
            if s.poll() is not None or time.time() - begun > 120:
                sys.exit("server did not start")
        cs = [client(d, n) for n in names]
        while time.time() - begun < 400:
            time.sleep(1); log = (d / "server.log").read_bytes()
            if b"[fleet] FINISHED" in log or b"[fleet] FAILED" in log or s.poll() is not None or any(c.poll() is not None for c in cs):
                break
        time.sleep(3)
    finally:
        for p in cs + [s]:
            if p.poll() is None:
                p.kill()
    print("run", round(time.time() - begun), "s")
    if not (d / "sync-server.txt").exists():
        print((d / "server.log").read_text(errors="replace")[-2500:])
        for n in names:
            print(n, (d / n / "console.log").read_text(errors="replace")[-1500:])
        sys.exit(1)
    for o in json.loads((d / "fleettrial.json").read_text())["lanes"]:
        print({k: o.get(k) for k in ("spec", "error", "player", "distance", "npcMoved")})
    bad = compare(d, names)
    print("MULTI", "PASS" if not bad else f"{bad} problems")


if __name__ == "__main__":
    main()
