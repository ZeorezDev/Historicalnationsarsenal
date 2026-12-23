"""Runs the in-game vehicle camera (client/DevFleetGallery.java) in real Minecraft clients.

python tools/british_vehicles/gallery.py <name> [--clients N] [--timeout S] <file with stand lines | ->
"-" photographs every British vehicle and trailer. Clients run side by side, each in build/gb_vehicles/gallery/<name>-<n>.
"""
import json, os, pathlib, shutil, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "build/gb_vehicles/gallery"
JAVA = os.environ.get("JAVA_HOME", r"C:\Program Files\Java\jdk-17") + r"\bin\java.exe"
version = next(l.split("=")[1].strip() for l in (ROOT / "gradle.properties").read_text().splitlines() if l.startswith("mod_version="))


def quote(x):
    return '"' + x.replace("\\", "\\\\").replace('"', '\\"') + '"'


def start(name, n, lines, lang):
    d = OUT / f"{name}-{n}"
    w = d / "saves/hna_render_test"
    (w / "serverconfig").mkdir(parents=True)
    shutil.copy(ROOT / "run/saves/hna_render_test/level.dat", w)
    (d / "mods").mkdir(); (d / "config").mkdir()
    for p in ("german", "soviet", "british"):
        shutil.copy(ROOT / f"build/libs/hna_{p}_vehicles-{version}.jar", d / "mods")
    shutil.copy(ROOT / "build/armor-test/config/mtsconfig.json", d / "config")
    (d / "options.txt").write_text(f"onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:6\nnarrator:0\nlang:{lang}\nmaxFps:60\nenableVsync:false\nrenderClouds:\"false\"\n")
    (d / "stands.txt").write_text("\n".join(lines) + "\n")
    q = json.loads((ROOT / "build/crew-launch.json").read_text())
    vm = [v for v in q["vm"] if v != "-version" and not v.startswith(("-Dhna.", "-Xmx"))] + ["-Xmx3G", "-XX:ActiveProcessorCount=5", "-Dhna.fleetgallery=stands.txt"]
    (d / "game.args").write_text("\n".join(map(quote, vm + ["-classpath", q["classpath"], q["main"]] + q["arguments"])))
    env = dict(os.environ, MOD_CLASSES=q["mods"], ALSOFT_DRIVERS="null")
    return d, subprocess.Popen([JAVA, "@game.args"], cwd=d, env=env, stdout=(d / "console.log").open("wb"), stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)


def main():
    a = sys.argv[1:]; name = a.pop(0); clients = 1; limit = 420; lang = "en_us"
    for key in ("--clients", "--timeout", "--lang"):
        if key in a:
            i = a.index(key); v = a[i + 1]; del a[i:i + 2]
            if key == "--clients": clients = int(v)
            elif key == "--timeout": limit = int(v)
            else: lang = v
    if a[0] == "-":
        sys.path.insert(0, str(ROOT / "vehicles/defs_gb"))
        from data_gb import load
        lines = [f"shot hna_gb.{i}" for i in load()]
    else:
        lines = [l for l in pathlib.Path(a[0]).read_text().splitlines() if l.strip()]
    begun = time.time()
    size = -(-len(lines) // clients)
    runs = [start(name, n, lines[n * size:(n + 1) * size], lang) for n in range(clients)]
    for d, p in runs:
        try:
            p.wait(max(5, begun + limit - time.time()))
        except subprocess.TimeoutExpired:
            p.kill(); print("TIMEOUT", d.name)
        log = (d / "console.log").read_text(errors="replace")
        print(d.name, "finished" if "[gallery] FINISHED" in log else "NOT FINISHED", len(list((d / "screenshots").glob("*.png"))) if (d / "screenshots").exists() else 0, "pictures", round(time.time() - begun), "s")
        for l in log.splitlines():
            if "did not get ID" in l:
                continue
            if "[gallery]" in l and ("FAILED" in l or "ERROR" in l) or "hna_gb" in l and ("ERROR" in l or "WARN" in l):
                print("  ", l[:260])


if __name__ == "__main__":
    main()
