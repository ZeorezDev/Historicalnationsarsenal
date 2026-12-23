"""Headless acceptance trial of the vehicle packs on real dedicated servers (see crew/DevFleetTrial.java).

python tools/british_vehicles/fleet_trial.py <name> [--shards N] [--again] [lane ...]
Without lanes: every British vehicle alone, every trailer behind a suitable tractor, implements, recovery and services.
Shards run at the same time, each in its own folder under build/gb_vehicles/trials/<name>-<n>; results are merged into
build/gb_vehicles/trials/<name>.json. --again restarts the same worlds and compares what was saved.
"""
import json, os, pathlib, shutil, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "build/gb_vehicles/trials"
SRC = ROOT / "build/naval-dedicated"
JAVA = os.environ.get("JAVA_HOME", r"C:\Program Files\Java\jdk-17") + r"\bin\java.exe"
version = next(l.split("=")[1].strip() for l in (ROOT / "gradle.properties").read_text().splitlines() if l.startswith("mod_version="))


def lanes():
    sys.path.insert(0, str(ROOT / "vehicles/defs_gb"))
    from data_gb import load
    d = load()
    out = [f"hna_gb.{i}" for i, v in d.items() if v["tab"] != "trailers"]
    g = "hna_gb."
    tow = {"gb_trailer_farm": "gb_fordson_e27n", "gb_trailer_harvest": "gb_david_brown_cropmaster", "gb_trailer_low_loader": "gb_scammell_r100",
           "gb_trailer_fire_pump": "gb_austin_k4_fire", "gb_trailer_tank": "gb_aec_matador", "gb_trailer_water": "gb_bedford_oy"}
    names = {i for i in d}
    for i, v in d.items():
        if v["tab"] == "trailers":
            t = tow.get(i, "gb_leyland_retriever")
            if t not in names:
                t = next(k for k in names if t.split("_")[1] in k)
            out.append(f"{g}{t}+{g}{i}")
    out += [f"{g}gb_scammell_pioneer^{g}gb_bedford_oy", f"{g}gb_cmp_wrecker^hna_de.de_mb_170v", f"{g}gb_scammell_pioneer^hna_su.su_zis_5",
            f"{g}gb_scammell_r100+{g}gb_trailer_low_loader^{g}gb_fordson_n",
            f"{g}gb_fordson_n*gb_implement_plough", f"{g}gb_ferguson_te20*gb_implement_drill", f"{g}gb_field_marshall_2*gb_implement_mower", f"{g}gb_fowler_vf*gb_implement_plough",
            f"{g}gb_bedford_oy_tanker!fuel", f"{g}gb_trailer_tank!fuel", "hna_su.su_zis_6_bz35!fuel", f"{g}gb_retriever_workshop!repair", "hna_su.su_gaz_aaa_prm!repair",
            f"{g}gb_austin_k2y!treat", "hna_de.de_opel_blitz_ambulance!treat", f"{g}gb_dennis_light4!fire", f"{g}gb_trailer_fire_pump!fire", "hna_su.su_zis_5_pmz2!fire",
            f"{g}gb_bedford_o_tipper!tip", f"{g}gb_muirhill_dumper!tip", f"{g}gb_aveling_roller!roll", f"{g}gb_climax_forklift!lift"]
    return out


def start(name, n, spec, again):
    d = OUT / f"{name}-{n}"
    if not again:
        d.mkdir(parents=True)
        (d / "mods").mkdir(); (d / "config").mkdir()
        subprocess.run(["cmd", "/c", "mklink", "/J", str(d / "libraries"), str(SRC / "libraries")], check=True, stdout=subprocess.DEVNULL)
        shutil.copy(SRC / "eula.txt", d)
        shutil.copy(SRC / "config/mtsconfig.json", d / "config")
        for m in ("create-1.20.1-6.0.8", "historical_nations-14.2.1", "immersive_aircraft-1.4.1", "mts-23.0.0", "open-parties-and-claims-forge-1.20.1-0.33.0", "recruits-1.15.2", "workers-1.20.1-1.7.9.1-all"):
            os.link(SRC / f"mods/{m}.jar", d / f"mods/{m}.jar")
        for m in (f"historical_nations_arsenal-{version}", f"hna_german_vehicles-{version}", f"hna_soviet_vehicles-{version}", f"hna_british_vehicles-{version}"):
            shutil.copy(ROOT / f"build/libs/{m}.jar", d / "mods")
        (d / "server.properties").write_text(f"server-ip=127.0.0.1\nserver-port={25901 + n + int(os.environ.get("HNA_TRIAL_PORT", "0"))}\nonline-mode=false\nenforce-secure-profile=false\nlevel-type=minecraft:flat\n"
                                             "level-name=fleet\nview-distance=4\nsimulation-distance=4\nmax-tick-time=-1\ngenerate-structures=false\nspawn-protection=0\n")
        (d / "lanes.txt").write_text("\n".join(spec) + "\n")
    args = [JAVA, "-Xmx2200M", "-XX:ActiveProcessorCount=4", "-Dhna.fleettrial=lanes.txt"] + (["-Dhna.fleettrial.again=true"] if again else [])
    log = (d / ("again.log" if again else "server.log")).open("wb")
    return d, subprocess.Popen(args + ["@libraries/net/minecraftforge/forge/1.20.1-47.4.28/win_args.txt", "nogui"], cwd=d, stdout=log, stderr=subprocess.STDOUT,
                               stdin=subprocess.PIPE, creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    a = sys.argv[1:]
    name = a.pop(0); again = "--again" in a; shards = 3
    if again:
        a.remove("--again")
    if "--shards" in a:
        i = a.index("--shards"); shards = int(a[i + 1]); del a[i:i + 2]
    spec = a or lanes()
    if again:
        shards = len([p for p in OUT.glob(f"{name}-*") if p.is_dir()])
    shards = min(shards, len(spec)) if not again else shards
    begun = time.time()
    runs = [start(name, n, spec[n::shards], again) for n in range(shards)]
    end = begun + 540
    left = list(runs)
    while left:
        time.sleep(1)
        for d, p in list(left):
            if p.poll() is not None:
                left.remove((d, p)); continue
            text = (d / ("again.log" if again else "server.log")).read_bytes()[-20000:]
            # a finished or crashed server can hang while its mods stop their threads
            if b"[fleet] FINISHED" in text and b"All dimensions are saved" in text or b"crash report has been saved" in text or time.time() > end:
                time.sleep(2); p.kill(); left.remove((d, p))
                if b"FINISHED" not in text:
                    print("STOPPED", d.name)
    if again:
        bad = 0; n = 0
        for d, _ in runs:
            old = json.loads((d / "fleettrial.json").read_text())["fleet"]; new = json.loads((d / "fleettrial2.json").read_text())
            n += len(old)
            for k in old.keys() | new.keys():
                if old.get(k) != new.get(k):
                    bad += 1; print("CHANGED", d.name, k, old.get(k), "->", new.get(k))
        print(f"restart: {n} vehicles, {bad} changed, {time.time() - begun:.0f} s")
        return
    out = []
    for d, _ in runs:
        f = d / "fleettrial.json"
        if not f.exists():
            print("NO RESULT", d.name); print((d / "server.log").read_text(errors="replace")[-3000:]); continue
        r = json.loads(f.read_text()); out += r["lanes"]; print(d.name, "average tick", round(r["tickMillis"], 1), "ms")
    (OUT / f"{name}.json").write_text(json.dumps(out, indent=1))
    print(len(out), "lanes in", round(time.time() - begun), "s;", sum("error" in o for o in out), "with errors")


if __name__ == "__main__":
    main()
