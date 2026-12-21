# Model inventory

## 0.11.0 · Commercial fishing rig

[Editable Blockbench assembly](art/blockbench/naval/trawl_rig.bbmodel) · [deployed net](docs/crew/naval_crew_net.png). This accessory uses 305 cubes and 27 meshes. The exporter emits a separate atlas and OBJ with fixed gantry and bins, a rotating drum and a deployable net. The renderer attaches the assembly to de_trawler in the existing vessel pose. The detached accessory check cannot see the host deck or cylinder contacts. Blockbench resolved 179 remaining coplanar warnings before export. Verify placement in the host model when changing the hull. No hull kit is added.

## 0.10.0 · Blockbench naval library

Each project under `art/blockbench/naval/` has an OBJ under `models/naval/`, its embedded atlas under `textures/naval/` and a kit icon. The [portal crane](art/blockbench/naval/harbour_crane.bbmodel) has separate hook and cable groups. The gallery includes all 32 hulls. The gun count denotes rotating mounts with independent barrel groups. Moving parts are animated in Java.

| Project | Length × beam | Rooms | Gun mounts | Moving groups | In game |
|---|---|---:|---:|---|---|
| [de_harbour_tug](art/blockbench/naval/de_harbour_tug.bbmodel) | 13 × 4.4 | 2 | 0 | anchor, rudder, prop | [PNG](docs/naval/naval_fleet_de_harbour_tug.png) |
| [de_trawler](art/blockbench/naval/de_trawler.bbmodel) | 16 × 4.7 | 2 | 0 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_trawler.png) |
| [de_coaster](art/blockbench/naval/de_coaster.bbmodel) | 24 × 5.04 | 2 | 0 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_coaster.png) |
| [de_ferry](art/blockbench/naval/de_ferry.bbmodel) | 26 × 6 | 2 | 0 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_ferry.png) |
| [de_transport](art/blockbench/naval/de_transport.bbmodel) | 32 × 6.9 | 2 | 0 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_transport.png) |
| [de_cargo_steamer](art/blockbench/naval/de_cargo_steamer.bbmodel) | 48 × 7.4 | 2 | 0 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_cargo_steamer.png) |
| [de_hansa_a](art/blockbench/naval/de_hansa_a.bbmodel) | 50 × 7.92 | 2 | 0 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_hansa_a.png) |
| [de_tanker](art/blockbench/naval/de_tanker.bbmodel) | 56 × 8.52 | 2 | 0 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_tanker.png) |
| [de_europa](art/blockbench/naval/de_europa.bbmodel) | 82 × 10.76 | 4 | 0 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_europa.png) |
| [de_bremen](art/blockbench/naval/de_bremen.bbmodel) | 83 × 10.88 | 4 | 0 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_bremen.png) |
| [de_s100](art/blockbench/naval/de_s100.bbmodel) | 16 × 3.2 | 1 | 2 | propL, propR, prop, rudder, anchor | [PNG](docs/naval/naval_fleet_de_s100.png) |
| [de_vorpostenboot](art/blockbench/naval/de_vorpostenboot.bbmodel) | 20 × 4.4 | 2 | 2 | anchor, prop, rudder | [PNG](docs/naval/naval_fleet_de_vorpostenboot.png) |
| [de_m1935](art/blockbench/naval/de_m1935.bbmodel) | 26 × 4 | 3 | 3 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_m1935.png) |
| [de_t22_1939](art/blockbench/naval/de_t22_1939.bbmodel) | 29 × 3.85 | 3 | 4 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_t22_1939.png) |
| [de_z1_1934](art/blockbench/naval/de_z1_1934.bbmodel) | 38 × 4.4 | 3 | 7 | anchor, rudder, propL, propR | [PNG](docs/naval/naval_fleet_de_z1_1934.png) |
| [de_z17_1936](art/blockbench/naval/de_z17_1936.bbmodel) | 39 × 4.4 | 3 | 7 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_z17_1936.png) |
| [de_z23_1936a](art/blockbench/naval/de_z23_1936a.bbmodel) | 40 × 4.6 | 3 | 7 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_z23_1936a.png) |
| [de_leipzig](art/blockbench/naval/de_leipzig.bbmodel) | 48 × 5.8 | 3 | 5 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_leipzig.png) |
| [de_nuernberg](art/blockbench/naval/de_nuernberg.bbmodel) | 50 × 6 | 3 | 5 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_nuernberg.png) |
| [de_admiral_graf_spee](art/blockbench/naval/de_admiral_graf_spee.bbmodel) | 52 × 6.8 | 3 | 7 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_admiral_graf_spee.png) |
| [de_deutschland](art/blockbench/naval/de_deutschland.bbmodel) | 52 × 6.8 | 3 | 7 | anchor, propL, propR, rudder | [PNG](docs/naval/naval_fleet_de_deutschland.png) |
| [de_admiral_hipper](art/blockbench/naval/de_admiral_hipper.bbmodel) | 58 × 6.8 | 3 | 8 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_admiral_hipper.png) |
| [de_prinz_eugen](art/blockbench/naval/de_prinz_eugen.bbmodel) | 59 × 6.8 | 3 | 8 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_prinz_eugen.png) |
| [de_gneisenau](art/blockbench/naval/de_gneisenau.bbmodel) | 75 × 10.56 | 3 | 11 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_gneisenau.png) |
| [de_scharnhorst](art/blockbench/naval/de_scharnhorst.bbmodel) | 76 × 10.64 | 3 | 11 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_scharnhorst.png) |
| [de_bismarck](art/blockbench/naval/de_bismarck.bbmodel) | 84 × 11.9 | 3 | 12 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_bismarck.png) |
| [de_tirpitz](art/blockbench/naval/de_tirpitz.bbmodel) | 84 × 11.9 | 3 | 12 | anchor, propL, propR, prop, rudder | [PNG](docs/naval/naval_fleet_de_tirpitz.png) |
| [de_uboot_xxiii](art/blockbench/naval/de_uboot_xxiii.bbmodel) | 18 × 2.7 | 1 | 0 | prop, rudder, anchor | [PNG](docs/naval/naval_fleet_de_uboot_xxiii.png) |
| [de_uboot_iib](art/blockbench/naval/de_uboot_iib.bbmodel) | 19 × 2.8 | 1 | 1 | propL, propR, rudder, anchor | [PNG](docs/naval/naval_fleet_de_uboot_iib.png) |
| [de_uboot_viic](art/blockbench/naval/de_uboot_viic.bbmodel) | 28 × 3.8 | 1 | 2 | propL, propR, rudder, anchor | [PNG](docs/naval/naval_fleet_de_uboot_viic.png) |
| [de_uboot_ixc](art/blockbench/naval/de_uboot_ixc.bbmodel) | 32.5 × 4.1 | 1 | 3 | propL, propR, rudder, anchor | [PNG](docs/naval/naval_fleet_de_uboot_ixc.png) |
| [de_uboot_xxi](art/blockbench/naval/de_uboot_xxi.bbmodel) | 34 × 4.2 | 1 | 2 | propL, propR, rudder, anchor | [PNG](docs/naval/naval_fleet_de_uboot_xxi.png) |


## 0.9.0 · German aircraft additions

The following editable projects are in `art/blockbench/vehicles`. Measured dimensions use the exported rest mesh. One block represents approximately one metre. Immersive Aircraft seat counts represent playable positions. The original Fi 156 is recorded separately below.

| Aircraft | Elements | Span × length in blocks | Seats | Blockbench source |
|---|---:|---|---:|---|
| Messerschmitt Bf 109 E | 126 | 9.88 × 8.63 | 1 | de_bf109_e.bbmodel |
| Messerschmitt Bf 109 F | 122 | 9.93 × 8.93 | 1 | de_bf109_f.bbmodel |
| Messerschmitt Bf 109 G | 127 | 9.93 × 9.02 | 1 | de_bf109_g.bbmodel |
| Messerschmitt Bf 109 K | 124 | 9.93 × 9.04 | 1 | de_bf109_k.bbmodel |
| Focke-Wulf Fw 190 A | 131 | 10.52 × 8.95 | 1 | de_fw190_a.bbmodel |
| Focke-Wulf Fw 190 D | 144 | 10.52 × 10.18 | 1 | de_fw190_d.bbmodel |
| Focke-Wulf Ta 152 H | 144 | 14.45 × 10.81 | 1 | de_ta152.bbmodel |
| Messerschmitt Bf 110 C | 150 | 16.26 × 12.07 | 2 | de_bf110.bbmodel |
| Messerschmitt Me 262 | 131 | 12.61 × 10.60 | 1 | de_me262.bbmodel |
| Heinkel He 162 | 118 | 7.21 × 9.05 | 1 | de_he162.bbmodel |
| Junkers Ju 87 B Stuka | 137 | 13.81 × 11.00 | 2 | de_ju87.bbmodel |
| Junkers Ju 88 A-1 | 196 | 18.38 × 14.36 | 4 | de_ju88.bbmodel |
| Heinkel He 111 P | 196 | 22.61 × 16.40 | 4 | de_he111.bbmodel |
| Dornier Do 17 Z | 195 | 18.01 × 15.80 | 3 | de_do17.bbmodel |
| Dornier Do 217 E | 199 | 19.01 × 18.20 | 4 | de_do217.bbmodel |
| Henschel Hs 129 B | 145 | 14.21 × 9.75 | 1 | de_hs129.bbmodel |
| Heinkel He 177 Greif | 211 | 31.45 × 22.00 | 6 | de_he177.bbmodel |
| Arado Ar 234 B Blitz | 136 | 14.42 × 12.64 | 1 | de_ar234.bbmodel |
| Junkers Ju 52/3m | 282 | 29.26 × 18.89 | 12 | de_ju52.bbmodel |
| Junkers Ju 90 | 349 | 35.03 × 26.30 | 16 | de_ju90.bbmodel |
| Focke-Wulf Fw 200 Condor | 328 | 32.85 × 23.45 | 14 | de_fw200.bbmodel |
| Messerschmitt Me 323 Gigant | 508 | 55.01 × 28.20 | 20 | de_me323.bbmodel |
| Siebel Si 204 D | 211 | 21.34 × 11.90 | 6 | de_si204.bbmodel |
| Focke-Wulf Fw 189 Uhu | 156 | 18.41 × 12.03 | 3 | de_fw189.bbmodel |
| Henschel Hs 126 | 119 | 14.51 × 10.85 | 2 | de_hs126.bbmodel |
| Arado Ar 96 | 114 | 11.01 × 9.12 | 2 | de_ar96.bbmodel |
| Bücker Bü 131 Jungmann | 117 | 7.41 × 6.62 | 2 | de_bu131.bbmodel |

The live Blockbench MCP build script is `tools/airframe_blockbench.js`. Supply one entry from `tools/airframes.json` as params, save the project, export the OBJ to `build/vehicles/<id>.raw.obj`, then run `tools/airframe_export.py` from the repository root after all exports. The texture is embedded in each project. Runtime hinges and animations live in the aviation addon. Coplanar face warnings remain for some layered details.

## 0.9.0 - Aviation

| Project | Elements | Exported bounds in blocks, width × height × length | Motion |
|---|---:|---|---|
| de_fi156.bbmodel | 238 cubes, 49 meshes | 14.25 × 3.48 × 9.93 | Propeller, main wheels, ailerons, elevator, rudder |

Exported with `tools/flight_export.py` from the live Blockbench MCP project. `check_model`: the wrong-side group labels were fixed and the four pedals were closed onto the floor on 19 December 2026. It still lists 72 "floating" cubes: each of them was measured against the fuselage, wing, cowling, spinner and instrument meshes and touches them (box gap 0). The checker counts cube-to-cube contact only. A texel-density note on 54 faces of large panels remains.

## 0.8.0 - Armour

Editable Blockbench MCP projects live in `art/blockbench/vehicles/`. Run `tools/check_armor.py 0.8.0` to check the packaged geometry, language keys, pivots and inventory definitions.

| Project | Elements | Exported bounds in blocks, width × height × length | Motion |
|---|---:|---|---|
| de_tiger_i.bbmodel | 797 | 3.636 × 3.010 × 8.497 | Hull, turret, cannon, recoil, coaxial gun, loader, hatches, road wheels and tread runs |
| de_251_8.bbmodel | 564 | 2.261 × 2.151 × 5.982 | Front wheels supplied by MTS pack, steering wheel, rear doors, track wheels and tread runs |
| hna_shell.bbmodel | 5 meshes | Render-scaled | Shared entity mesh oriented along flight |
| de_pz_i_b.bbmodel | 928 | 2.160 × 2.997 × 4.954 | Tanks below: hull kick, turret, gun, recoil, secondary, hatch, loader door or flap, wheels, sprocket, idler, tread runs |
| de_pz_ii_f.bbmodel | 976 | 2.240 × 3.167 × 5.345 | as above |
| de_pz_38t.bbmodel | 951 | 2.145 × 3.297 × 5.142 | as above |
| de_pz_iii_m.bbmodel | 1034 | 3.185 × 3.393 × 6.726 | as above, turret side doors |
| de_stug_iii_g.bbmodel | 1026 | 3.185 × 3.133 × 7.082 | as above; cupola and loader flap on the fixed casemate |
| de_pz_iv_h.bbmodel | 1191 | 3.225 × 3.564 × 7.355 | as above, turret side doors |
| de_panther_g.bbmodel | 1103 | 3.465 × 3.913 × 8.665 | as above, rear escape hatch |
| de_tiger_ii.bbmodel | 1213 | 3.765 × 4.079 × 10.515 | as above, rear escape hatch |

The 1939-1945 tank line is built by `tools/tank_blockbench.js`, run inside Blockbench through Blockbench MCP `execute_script` on an empty free project, then saved, exported and packaged by `vehicles/tanks.py`. Heights include the antenna. Element counts are before Blockbench's z-fighting pass. Remaining check_model "floating" notes are cubes resting on mesh wheels, rings and barrels (track teeth, idler spokes, muzzle baffles, girders) and two small leaf-spring gaps of under 1 cm on the Panzer II.

Bounds include exterior fittings. The curved end sections of the tracks are stationary. The MCP geometry check reported no coplanar overlaps. Disconnected or hidden details, texture density and a face orientation warning still need visual review, particularly on the half-track.

## 0.7.0 — German vehicles

All built in Blockbench 5.2.4 through Blockbench MCP 0.5.0 (`tools/bb_vehicle.py` with specs from `vehicles/specs/gen_*.py`), 1:1 scale, checked with `check_model` until 0 geometry issues, z-fighting fixed. Editable sources in `art/blockbench/vehicles/`; exported OBJ and PNG in `vehicles/hna_de/assets/hna_de/objmodels/vehicles/` and `textures/vehicles/`. Animated groups exported as separate OBJ objects: `$door_*` (doors), `$steering_wheel`, `&headlight_*` / `&taillight_*` (lights), `tarp` / `top` where present; wheels are separate MTS parts.

| Model | Elements | Texture | Notes |
|---|---|---|---|
| de_vw_type82 | 223 | 256×256 | four doors, top and windscreen groups |
| de_horch_901 | 248 | 512×512 | four doors |
| de_bmw_r75 | 157 | 256×128 | motorcycle and sidecar; three wheels |
| de_opel_blitz | 269 | 512×512 | canvas tarp group |
| de_opel_blitz_ambulance | 236 | 512×512 | rear doors |
| de_opel_blitz_bus | 279 | 512×1024 | 25 seats |
| de_mb_170v | 240 | 512×256 | four doors |
| de_mb_170v_taxi | 244 | 512×256 | variant of the 170 V body with roof sign; not a separate vehicle |
| de_mb_170v_police | 242 | 512×256 | variant of the 170 V body with roof sign; not a separate vehicle |
| de_opel_olympia | 203 | 256×512 | two doors |
| de_mb_770 | 239 | 512×512 | open tourer, four doors |
| de_vw_type11 | 219 | 256×512 | split rear window |
| de_lanz_bulldog | 156 | 256×256 | single-cylinder tractor, flywheel |
| de_cargo_trailer | 142 | 512×512 | canvas cover group |
| wheels (8) | 184–198 each | 64×64 to 128×128 | de_wheel_190x20, 450x16, 525x16, 525x16_road, 600x18, 700x17, tractor_front, tractor_rear |

Known reuse: the engine item icons of five engines are copies of the Opel engine icon.

0.6.0-dev uses the existing equipment art, native Create machinery and player-built factories. No original vehicle or facility model has been added in this checkpoint.

v0.5.0 reuses the item previews of the 91 existing registered items. No new geometry or texture was specified for the technology interface. No existing Blockbench source was replaced. The bundled definitions carry each model path. The content validator checks these paths and the item models. See [model workflow](docs/BLOCKBENCH_WORKFLOW.md).
