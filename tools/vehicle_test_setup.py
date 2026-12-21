"""Writes the vehicle acceptance-test scene into the render-test world's datapack.

Usage: python -I tools/vehicle_test_setup.py <vehicle-count>
Scene (superflat, ground y=-61): a 7 m grey road along +Z, a two-storey brick building (3 m storeys) beside it,
and a uniformed armor stand plus the third-person player beside each vehicle for scale. Vehicles are placed by
DevVehicleTest along x=0 at z = 8, 18, 28 ... facing +Z. The camera tour visits each vehicle from the side,
the front three-quarter and the rear three-quarter (8 s apart, matching -Dhna.autoshot=160).
Run with: gradlew runClient -PhnaMts -PhnaVehicleTest="hna_de.de_vw_type82@0,8,0"
"""
import pathlib, sys

NS = "historical_nations_arsenal"
D = pathlib.Path("run/saves/hna_render_test/datapacks/hna_render_test/data/hna_test/functions")
drive = "--drive" in sys.argv          # driving session: one vehicle, no camera tour
args = [a for a in sys.argv[1:] if a != "--drive"]
n = int(args[0]) if args else 1
UNIFORM = '[{id:"%s:de_marching_boots",Count:1b},{id:"%s:de_m36_field_trousers",Count:1b},' \
          '{id:"%s:de_m36_field_tunic",Count:1b},{id:"%s:de_m35_steel_helmet",Count:1b}]' % ((NS,) * 4)
length = 10 * n + 12
setup = ["gamerule doDaylightCycle false", "gamerule doMobSpawning false", "time set 6000", "weather clear",
         "difficulty peaceful", "kill @e[type=!player]",
         f"fill -12 -61 -6 22 -50 {length} air replace", f"fill -12 -61 -6 22 -61 {length} grass_block",
         f"fill -3 -61 -6 3 -61 {length} gray_concrete", f"fill -4 -61 -6 -4 -61 {length} smooth_stone",
         f"fill 4 -61 -6 4 -61 {length} smooth_stone",
         # two-storey building, 8 x 10 m footprint, 3 m storeys, windows and a 3 m wide garage door
         "fill 7 -60 2 15 -55 12 bricks hollow", "fill 7 -54 2 15 -54 12 dark_oak_slab",
         "fill 7 -59 4 7 -58 5 glass_pane", "fill 7 -56 4 7 -55 5 glass_pane", "fill 7 -56 9 7 -55 10 glass_pane",
         "fill 7 -60 8 7 -58 10 air", "setblock 7 -61 9 smooth_stone"]
tours = []
for i in range(n):
    z = 8 + 10 * i
    setup.append(f"summon armor_stand 2.2 -60 {z - 1.2} {{NoGravity:1b,ShowArms:1b,NoBasePlate:1b,"
                 f"Rotation:[270f,0f],ArmorItems:{UNIFORM}}}")
    tours += [f"tp @p 1.8 -60 {z + 0.6} 90 8",          # player beside the left side, camera behind (side view)
              f"tp @p 4.2 -59 {z + 4.2} 140 18",        # front three-quarter
              f"tp @p -4.0 -59 {z - 4.4} -40 18"]       # rear three-quarter
tours += ["tp @p 0 -50 -12 0 35"]                       # overview with the building
if drive:
    tours = [f"tp @p 1.6 -60 8 90 10"]          # beside the driver's door
setup.append(tours[0])
D.mkdir(parents=True, exist_ok=True)
(D / "setup.mcfunction").write_text("\n".join(setup + ["scoreboard players operation @s hna = #run hna",
                                                         *([] if drive else ["schedule function hna_test:tour_2 160t"])]) + "\n",
                                    encoding="utf-8")
for k, line in enumerate(tours[1:], start=2):
    nxt = f"\nschedule function hna_test:tour_{k + 1} 160t" if k < len(tours) else ""
    (D / f"tour_{k}.mcfunction").write_text(line + nxt + "\n", encoding="utf-8")
print(f"vehicle scene for {n} vehicle(s), {len(tours)} camera stops")
