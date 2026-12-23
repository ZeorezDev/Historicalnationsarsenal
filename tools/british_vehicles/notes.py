"""Writes the hand-written 0.13.0 Phase II sections (changelog, progress, compatibility, README). Safe to run again."""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parents[2]
HEAD = "## 0.13.0 — British Empire Phase II: ground vehicles · 23 December 2026"
B, E = "<!-- gb-phase2:begin -->", "<!-- gb-phase2:end -->"

CHANGELOG = """
- Added the `hna_british_vehicles` pack with 127 British and Commonwealth vehicles and trailers: 22 cars, 10 light military vehicles, 25 lorries, 14 Commonwealth types, 10 buses, 11 motorcycles, 13 farm and industrial machines, 13 emergency and special vehicles and 9 trailers. Every model is an original Blockbench project with interior, dashboard and right-hand drive. The American Willys and Dodge keep left-hand drive.
- Added nine creative tabs, kits, Create pairs, periods, sources and descriptions in English and Turkish. The Willys MB and both Dodges are imports and need a foreign licence.
- Added working vehicles: tankers refuel, workshops repair with iron from their storage, ambulances treat with medical kits, fire engines put out fires with water from their tank, tippers unload onto the ground, the roller surfaces a path, the forklift moves a chest's contents, and tractors plough, drill and mow. Everything comes from real storage. Matching German and Soviet types do the same. `vehicles.workingVehicles` in the server config turns it off.
- Added recovery towing. The Scammell Pioneer, CMP wrecker and the low loader take vehicles of all three packs in tow.
- Fixed for all packs: when a Workers or Recruits driver started an engine, other players saw and heard it standing still with the engine off. Clients now start the engine too.
- Fixed for all packs: hard corners no longer throw up a thick white burnout cloud.
- Fixed for all packs: vehicles climb full blocks on their wheels and no longer stop in front of a slab, motorcycles and sidecars no longer hang on ledges, long full-throttle work no longer destroys engines, and a wall costs damage by speed instead of blowing up the vehicle.
- Fixed: the doors of the British vehicles swung into the cab. All 215 now open outwards.
- Fixed: the forks of the BMW R 75 and the Soviet motorcycles and the front wheels of six Soviet armoured cars and carriers turned against the steering. The BMW's front mudguard and headlight now turn with the fork, and so does the headlight glass of every motorcycle.
- Fixed: riders of the German and Soviet vehicles stuck out of the bodywork. Seats, rider size and direction now follow each body, and passengers on side benches face inwards. The crews of closed armour, the Sd.Kfz. 251 crew and the drivers of the BTR-40 and BTR-152 are not drawn, so the driver's view stays as it was. A commander who opens the hatch is visible.
- Fixed: the last seats of the BTR-40 and BTR-152 were behind the rear wall, outside the vehicle.
- Fixed: the steering wheels of the Lanz Bulldog, VW Type 11 and 82, Kommunar, STZ-1 and Universal were tilted away from the driver. Wheel, column and turning axis now match.
- Fixed: a towing loop with two trailers could lock the server tick.
- German and Soviet vehicles gained exhaust smoke by load, body roll and pitch, and dust, mud and water at the wheels.
- See [vehicles, dates and inputs](CONTENT_CATALOG.md), [models](MODEL_INVENTORY.md), [sources](HISTORICAL_REFERENCES.md) and [test results and limits](DEVELOPMENT_PROGRESS.md).
"""

PROGRESS = """
**Local development build**, nothing deployed or pushed. British Empire Phase II adds ground vehicles only. Phase III, tanks and armoured vehicles, has not been started. [Catalogue](CONTENT_CATALOG.md) · [Models](MODEL_INVENTORY.md) · [References](HISTORICAL_REFERENCES.md) · [Compatibility](COMPATIBILITY.md)

Pictures from the game: [cars](docs/british/vehicles/cars.jpg) · [light military](docs/british/vehicles/utility.jpg) · [lorries](docs/british/vehicles/trucks.jpg) · [Commonwealth](docs/british/vehicles/dominion.jpg) · [buses](docs/british/vehicles/buses.jpg) · [motorcycles](docs/british/vehicles/bikes.jpg) · [farm and industry](docs/british/vehicles/farm.jpg) · [emergency](docs/british/vehicles/emergency.jpg) · [trailers](docs/british/vehicles/trailers.jpg) · [tab in English](docs/british/vehicles/tab_en.png) · [tab in Turkish](docs/british/vehicles/tab_tr.png)

Films from the game, silent: [Bedford OY with water trailer](docs/british/vehicles/bedford_oy_water_trailer.mp4) · [AEC Regent III RT](docs/british/vehicles/aec_regent_rt.mp4) · [Morris Minor](docs/british/vehicles/morris_minor.mp4) · [Norton Big Four](docs/british/vehicles/norton_big4.mp4) · [Ferguson ploughing](docs/british/vehicles/ferguson_plough.mp4) · [Fowler VF crawler ploughing](docs/british/vehicles/fowler_vf.mp4) · [tipper](docs/british/vehicles/bedford_tipper.mp4) · [fire engine](docs/british/vehicles/dennis_fire.mp4)

### Local verification

| Area | Result and scope |
|---|---|
| Driving | A dedicated server drove every powered British vehicle through engine start, acceleration, steps, braking, reversing, steering both ways and an NPC-driven leg. Together with trailers, implements, recovery and services this makes 149 lanes. @FLEET@ |
| German and Soviet | The same course for 117 older vehicles: 0 errors, all NPC legs finished. The Universal tractor (121 °C) and STZ-1 (103 °C) run hottest. Neither lost its engine. The M-72 and TIZ sidecar outfits pull about a metre to one side over 84 m. |
| Restart | @RESTART@ |
| Two clients | One server, two clients and five trains: Bedford OY with trailer, Austin 10, Norton Big Four, Opel Blitz and ZIS-5. @SYNC@ |
| NPC transport | A Workers citizen drove a civilian Bedford O, unloaded 13 real items at the second store and kept the same citizen ID. The Opel Blitz and GAZ-51 runs passed as well. The AEC Regal passed the paid bus trial: ticket offer, fare, treasury credit and refusal without funds. A civilian worker is refused in a military lorry, as intended. |
| Factory and ownership | All 127 pairs were tried on 1 January 1936: 15 allowed, 112 too early, imports refused without a licence. Private, municipal and state ownership passed against HNC. |
| Tabs and language | All 127 kits and vehicles appear in their nine tabs in both languages. English and Turkish have the same keys. |
| Appearance | All 127 vehicles were photographed in the game from three sides and from the driver's seat, and every picture was viewed. This led to new seats in the Austin A40, Morris Minor, Bedford OB and OWB, both Dodges and the open utility vehicles, which were then photographed again. Bus passengers were later moved up to 9 cm inwards, and the ten buses repeated the driving course on the final JAR. |
| Geometry | A final audit of all 127 vehicles found no gaps, stray parts or flickering coplanar faces above its limits. It had first caught four flush edges on the Bedford OWB and Morris Minor, which were moved. The fleet trials predate that change of a few millimetres, which left every driving definition the same. The Bedford buses and the Minor were photographed again. Each export was compared face by face with its Blockbench project. |
| Doors and steering | `door_check.py` turns the real vertices of all 343 doors in the three packs by their defined angle: every one moves outwards and stays on its hinge. The same check covers 55 forks and steered wheels, and that all 132 steering wheels face the driver and turn in their own plane. The six corrected ones were photographed in the game and drove the course again with 0 errors. Thirteen vehicles with open doors and ten motorcycles and armoured vehicles with turned steering were photographed in the game. Nine of the changed types repeated the driving course without errors. |
| Riders | All 117 German and Soviet vehicles were photographed with every seat taken, and the 63 whose seats were adjusted were photographed again until no rider showed through the body, roof or floor. The 117 lanes were then repeated with 0 errors. The two carriers, the ambulances, the Type 82 and the Sd.Kfz. 251 changed once more afterwards and passed another run of six lanes. |
| Phase I | The British Phase I trial was repeated and passed. It now looks up 270 pairs, 143 for equipment and 127 for vehicles. |

### Limits

- The engine, gear, horn and work sounds are original synthesised recordings. They load and play by definition, but nobody has listened to them in the game yet.
- The two-client test ran on one computer. Remote connections, many players at once and long sessions were not tested.
- Municipal bus lines and lorry routes were tested with one vehicle each. International trade settlement by lorry and routes across the 1:500 Earth map were not.
- Riders are fitted to the bodywork while facing forward, and were photographed as villagers without armour. In the BTR-40 and BTR-152 the driver's place looks empty from above. Buses also leave room for a passenger who looks round, after an elbow showed through the side of a Bedford OWB. In the smallest cars a turning rider, or one in armour, may still touch the bodywork for a moment.
- Dimensions and performance are rounded for play. Estimates are marked in the references.

### Reproduction

`tools/british_vehicles` holds the pipeline (`build.mjs`, `export.py`) and the trials: `fleet_trial.py NAME --shards 4`, the same with `--again` for the restart, `multi.py NAME`, `door_check.py`, `kit_trial.py NAME` and `gallery.py`. `python tools/crew_trial.py transport-gb NAME` and `public-gb NAME` need the test classes: run `gradlew -PhnaNavalTest classes` first and build the release jars again afterwards.
"""

COMPAT = """
Install `hna_british_vehicles-0.13.0.jar` next to the main JAR on the server and every client. It needs Immersive Vehicles (MTS) 23.0.0. Replace all Arsenal JARs together: the German and Soviet packs changed as well, under the same file names.

- Existing vehicles keep their IDs, owners, cargo and parts. The older packs gain smoke, body movement and towing eyes, and stop differently at walls and steps.
- Military vehicles of the British pack follow their factory sector. Workers citizens may drive civilian types only, Recruits soldiers may drive both.
- `workingVehicles = false` in the `vehicles` section of the server config switches refuelling, repair, treatment, firefighting, tipping, rolling, lifting and field work off.
- Tankers and workshops work with the handbrake on. Every working vehicle uses only its own tank or storage, and changes blocks only where its driver, or the player who sent its NPC crew, may build.
- The crews of closed armoured vehicles are hidden on the client only. They stay in their seats and can be hit as before.
- Driving effects follow the existing client setting for effect quality and stop beyond 44 blocks.
- With the current HNC and MTS versions the log still shows `Failed to load entity on builder` once or twice on entering a world. It also occurs without the British pack, and no vehicle was lost in the restart trial.
"""


def put(name, body):
    p = ROOT / name
    s = p.read_text(encoding="utf-8")
    s = re.sub(re.escape(B) + ".*?" + re.escape(E) + "\n\n", "", s, flags=re.S)
    at = s.index("## 0.13.0 — British Empire Phase I ·")
    p.write_text(s[:at] + f"{B}\n{HEAD}\n{body}\n{E}\n\n" + s[at:], encoding="utf-8", newline="\n")


def main():
    r = dict(l.split("=", 1) for l in (ROOT / "tools/british_vehicles/results.txt").read_text(encoding="utf-8").splitlines() if "=" in l)
    text = PROGRESS
    for k, v in r.items():
        text = text.replace(f"@{k}@", v)
    assert "@" not in text
    put("CHANGELOG.md", CHANGELOG)
    put("DEVELOPMENT_PROGRESS.md", text)
    put("COMPATIBILITY.md", COMPAT)


if __name__ == "__main__":
    main()
