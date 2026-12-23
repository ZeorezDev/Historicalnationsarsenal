"""Runs KitTrial.java in two dev clients at once: English with the Create factory test, Turkish for the texts and tabs.

python tools/british_vehicles/kit_trial.py <name>     (JAVA_HOME = JDK 17; needs build/crew-launch.w2.json)
"""
import json, os, pathlib, shutil, subprocess, sys, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
JAVA = pathlib.Path(os.environ["JAVA_HOME"]) / "bin"
OUT = ROOT / "build/gb_vehicles/kits"
version = next(l.split("=")[1].strip() for l in (ROOT / "gradle.properties").read_text().splitlines() if l.startswith("mod_version="))
q = json.loads((ROOT / "build/crew-launch.w2.json").read_text())
cache = ROOT / "build/gradle-local/caches"
q["arguments"][q["arguments"].index("--assetsDir") + 1] = str(cache / "forge_gradle/assets")
begun = time.time()
runs = []


def args(folder, name, values):
    (folder / name).write_text("\n".join('"' + v.replace("\\", "/") + '"' for v in values))
    return "@" + name


for lang in ("en_us", "tr_tr"):
    d = OUT / f"{sys.argv[1]}-{lang}"
    world = d / "saves/hna_render_test"
    world.mkdir(parents=True)
    shutil.copy(ROOT / "build/naval-test/saves/hna_render_test/level.dat", world)
    (d / "options.txt").write_text(f"onboardAccessibility:false\ntutorialStep:none\npauseOnLostFocus:false\nguiScale:2\nrenderDistance:4\nnarrator:0\nlang:{lang}\nmaxFps:30\n")
    (d / "mods").mkdir(); (d / "config").mkdir(); (d / "classes").mkdir()
    for p in ("german", "soviet", "british"):
        shutil.copy(ROOT / f"build/libs/hna_{p}_vehicles-{version}.jar", d / "mods")
    for g in ("create-1.20.1-6.0.8-289*slim.jar", "flywheel-forge-1.20.1-1.0.5*.jar", "Ponder-Forge-1.20.1-1.0.91*.jar", "Registrate-MC1.20-1.3.3*.jar"):
        shutil.copy(next((cache / "forge_gradle/deobf_dependencies").rglob(g)), d / "mods")
    if "mixinextras-forge" not in json.dumps(q):
        shutil.copy(next((cache / "modules-2").rglob("mixinextras-forge-0.4.1.jar")), d / "mods")
    shutil.copy(ROOT / "build/armor-test/config/mtsconfig.json", d / "config")
    cp = os.pathsep.join([q["classpath"], str(d / "classes")] + [str(j) for j in (d / "mods").glob("*.jar")])
    r = subprocess.run([str(JAVA / "javac.exe"), args(d, "javac.args", ["-proc:none", "-encoding", "UTF-8", "-classpath", cp, "-d", str(d / "classes"),
                        str(ROOT / "tools/british_vehicles/KitTrial.java")])], cwd=d, capture_output=True, text=True)
    if r.returncode:
        sys.exit(r.stderr[-6000:])
    vm = [v for v in q["vm"] if v != "-version" and not v.startswith(("-Dhna.", "-Xmx"))] + ["-Xmx3G", "-XX:ActiveProcessorCount=6"]
    env = dict(os.environ, MOD_CLASSES=q["mods"] + ";historical_nations_arsenal%%" + str(d / "classes"), ALSOFT_DRIVERS="null")
    runs.append((d, subprocess.Popen([str(JAVA / "java.exe"), args(d, "game.args", vm + ["-classpath", cp, q["main"]] + q["arguments"])], cwd=d, env=env,
                                     stdout=(d / "console.log").open("wb"), stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)))
ok = True
for d, p in runs:
    try:
        p.wait(max(5, begun + 300 - time.time()))
    except subprocess.TimeoutExpired:
        p.kill(); print("TIMEOUT", d.name)
    log = (d / "console.log").read_text(errors="replace")
    print("==", d.name, round(time.time() - begun), "s")
    lines = log.splitlines()
    for i, l in enumerate(lines):
        if "[kit]" in l:
            print(l[l.index("[kit]"):][:400])
            if "FAIL" in l:
                ok = False; print("\n".join(x[:220] for x in lines[i + 1:i + 9]))
    ok &= "[kit] FINISHED" in log and "TABS PASS" in log and ("FACTORY PASS" in log or d.name.endswith("tr_tr"))
sys.exit(0 if ok else "kit trial failed")
