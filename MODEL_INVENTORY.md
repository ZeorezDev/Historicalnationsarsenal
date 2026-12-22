# Model inventory

## 0.12.0 — Soviet Union Phase V: naval and maritime · 22 December 2026

61 editable Blockbench projects (`art/blockbench/naval/su_*.bbmodel`) with 41,759 elements, built through the real Blockbench MCP by `tools/soviet_naval/build_models.mjs` from the hull descriptions in `tools/fleet/soviet_*.py`. No German model was recoloured, and no paid or generative 3D service was used. [In-game gallery](docs/soviet/naval/gallery.jpg) · [interiors](docs/soviet/naval/interiors.jpg).

Ships of one historical class share construction code (three Gangut battleships, six Kirov cruisers, three Project 51 icebreakers) but differ in bridge, funnels, armament, camouflage and lettering. Other vessels have their own hull lines and superstructure. They are stylised at the balanced gameplay scale of the German fleet and are not drawing-accurate replicas.

`tools/soviet_naval/audit.py` checks every exported mesh for loose parts and open hull edges, and `walk.py` floods every deck and compartment to prove that all posts can be reached on foot. Both report no findings for the 61 ships.

| Project | Length × beam | Elements | Rooms | Gun mounts | In game |
|---|---|---:|---:|---:|---|
| [su_marat](art/blockbench/naval/su_marat.bbmodel) | 72 × 10.4 | 1034 | 5 | 20 | [JPG](docs/soviet/naval/su_marat.jpg) |
| [su_oktyabrskaya_revolyutsiya](art/blockbench/naval/su_oktyabrskaya_revolyutsiya.bbmodel) | 72 × 10.4 | 1040 | 5 | 20 | [JPG](docs/soviet/naval/su_oktyabrskaya_revolyutsiya.jpg) |
| [su_parizhskaya_kommuna](art/blockbench/naval/su_parizhskaya_kommuna.bbmodel) | 72 × 11.3 | 1068 | 5 | 20 | [JPG](docs/soviet/naval/su_parizhskaya_kommuna.jpg) |
| [su_arkhangelsk](art/blockbench/naval/su_arkhangelsk.bbmodel) | 74 × 11.5 | 1146 | 6 | 20 | [JPG](docs/soviet/naval/su_arkhangelsk.jpg) |
| [su_kirov](art/blockbench/naval/su_kirov.bbmodel) | 56 × 5.9 | 1109 | 5 | 13 | [JPG](docs/soviet/naval/su_kirov.jpg) |
| [su_voroshilov](art/blockbench/naval/su_voroshilov.bbmodel) | 56 × 5.9 | 1132 | 5 | 13 | [JPG](docs/soviet/naval/su_voroshilov.jpg) |
| [su_maxim_gorky](art/blockbench/naval/su_maxim_gorky.bbmodel) | 56 × 5.9 | 1083 | 5 | 13 | [JPG](docs/soviet/naval/su_maxim_gorky.jpg) |
| [su_molotov](art/blockbench/naval/su_molotov.bbmodel) | 56 × 5.9 | 1060 | 5 | 13 | [JPG](docs/soviet/naval/su_molotov.jpg) |
| [su_kalinin](art/blockbench/naval/su_kalinin.bbmodel) | 56 × 5.9 | 1046 | 5 | 11 | [JPG](docs/soviet/naval/su_kalinin.jpg) |
| [su_kaganovich](art/blockbench/naval/su_kaganovich.bbmodel) | 56 × 5.9 | 1046 | 5 | 11 | [JPG](docs/soviet/naval/su_kaganovich.jpg) |
| [su_krasny_kavkaz](art/blockbench/naval/su_krasny_kavkaz.bbmodel) | 50 × 5.5 | 918 | 4 | 10 | [JPG](docs/soviet/naval/su_krasny_kavkaz.jpg) |
| [su_krasny_krym](art/blockbench/naval/su_krasny_krym.bbmodel) | 47 × 5.5 | 904 | 4 | 12 | [JPG](docs/soviet/naval/su_krasny_krym.jpg) |
| [su_chervona_ukraina](art/blockbench/naval/su_chervona_ukraina.bbmodel) | 49 × 5.5 | 898 | 4 | 12 | [JPG](docs/soviet/naval/su_chervona_ukraina.jpg) |
| [su_admiral_makarov](art/blockbench/naval/su_admiral_makarov.bbmodel) | 50 × 6 | 904 | 4 | 11 | [JPG](docs/soviet/naval/su_admiral_makarov.jpg) |
| [su_novik](art/blockbench/naval/su_novik.bbmodel) | 33 × 3.7 | 563 | 3 | 4 | [JPG](docs/soviet/naval/su_novik.jpg) |
| [su_leningrad](art/blockbench/naval/su_leningrad.bbmodel) | 40.5 × 4.5 | 767 | 4 | 7 | [JPG](docs/soviet/naval/su_leningrad.jpg) |
| [su_minsk](art/blockbench/naval/su_minsk.bbmodel) | 40.5 × 4.5 | 801 | 4 | 9 | [JPG](docs/soviet/naval/su_minsk.jpg) |
| [su_tashkent](art/blockbench/naval/su_tashkent.bbmodel) | 44 × 5.1 | 754 | 4 | 6 | [JPG](docs/soviet/naval/su_tashkent.jpg) |
| [su_gnevny](art/blockbench/naval/su_gnevny.bbmodel) | 36 × 3.96 | 719 | 4 | 8 | [JPG](docs/soviet/naval/su_gnevny.jpg) |
| [su_storozhevoy](art/blockbench/naval/su_storozhevoy.bbmodel) | 36 × 4.04 | 734 | 4 | 8 | [JPG](docs/soviet/naval/su_storozhevoy.jpg) |
| [su_ognevoy](art/blockbench/naval/su_ognevoy.bbmodel) | 37.4 × 4.36 | 688 | 4 | 5 | [JPG](docs/soviet/naval/su_ognevoy.jpg) |
| [su_skoryy](art/blockbench/naval/su_skoryy.bbmodel) | 38.6 × 4.64 | 777 | 4 | 7 | [JPG](docs/soviet/naval/su_skoryy.jpg) |
| [su_uragan](art/blockbench/naval/su_uragan.bbmodel) | 23 × 3.5 | 543 | 3 | 4 | [JPG](docs/soviet/naval/su_uragan.jpg) |
| [su_g5](art/blockbench/naval/su_g5.bbmodel) | 10.4 × 2.24 | 126 | 1 | 1 | [JPG](docs/soviet/naval/su_g5.jpg) |
| [su_d3](art/blockbench/naval/su_d3.bbmodel) | 12 × 2.76 | 255 | 1 | 2 | [JPG](docs/soviet/naval/su_d3.jpg) |
| [su_mo4](art/blockbench/naval/su_mo4.bbmodel) | 13.8 × 2.8 | 344 | 1 | 3 | [JPG](docs/soviet/naval/su_mo4.jpg) |
| [su_fugas](art/blockbench/naval/su_fugas.bbmodel) | 21 × 3.6 | 488 | 3 | 4 | [JPG](docs/soviet/naval/su_fugas.jpg) |
| [su_pr122](art/blockbench/naval/su_pr122.bbmodel) | 18 × 3 | 405 | 2 | 3 | [JPG](docs/soviet/naval/su_pr122.jpg) |
| [su_bka1124](art/blockbench/naval/su_bka1124.bbmodel) | 13.6 × 2.84 | 293 | 1 | 3 | [JPG](docs/soviet/naval/su_bka1124.jpg) |
| [su_bka1125](art/blockbench/naval/su_bka1125.bbmodel) | 11.6 × 2.6 | 255 | 1 | 2 | [JPG](docs/soviet/naval/su_bka1125.jpg) |
| [su_zheleznyakov](art/blockbench/naval/su_zheleznyakov.bbmodel) | 20 × 3.9 | 465 | 3 | 5 | [JPG](docs/soviet/naval/su_zheleznyakov.jpg) |
| [su_marti](art/blockbench/naval/su_marti.bbmodel) | 42 × 5.4 | 772 | 4 | 8 | [JPG](docs/soviet/naval/su_marti.jpg) |
| [su_dekabrist](art/blockbench/naval/su_dekabrist.bbmodel) | 28 × 3.44 | 277 | 1 | 2 | [JPG](docs/soviet/naval/su_dekabrist.jpg) |
| [su_leninets](art/blockbench/naval/su_leninets.bbmodel) | 29.5 × 3.92 | 281 | 1 | 2 | [JPG](docs/soviet/naval/su_leninets.jpg) |
| [su_shchuka](art/blockbench/naval/su_shchuka.bbmodel) | 21.6 × 3.6 | 262 | 1 | 2 | [JPG](docs/soviet/naval/su_shchuka.jpg) |
| [su_srednyaya](art/blockbench/naval/su_srednyaya.bbmodel) | 28.4 × 3.76 | 278 | 1 | 2 | [JPG](docs/soviet/naval/su_srednyaya.jpg) |
| [su_malyutka](art/blockbench/naval/su_malyutka.bbmodel) | 19.2 × 2.8 | 221 | 1 | 1 | [JPG](docs/soviet/naval/su_malyutka.jpg) |
| [su_kreyser](art/blockbench/naval/su_kreyser.bbmodel) | 34.8 × 4.56 | 292 | 1 | 2 | [JPG](docs/soviet/naval/su_kreyser.jpg) |
| [su_pravda](art/blockbench/naval/su_pravda.bbmodel) | 31.6 × 3.96 | 280 | 1 | 2 | [JPG](docs/soviet/naval/su_pravda.jpg) |
| [su_kommuna](art/blockbench/naval/su_kommuna.bbmodel) | 35 × 7.2 | 460 | 3 | 0 | [JPG](docs/soviet/naval/su_kommuna.jpg) |
| [su_harbour_tug](art/blockbench/naval/su_harbour_tug.bbmodel) | 12.8 × 3.9 | 259 | 2 | 0 | [JPG](docs/soviet/naval/su_harbour_tug.jpg) |
| [su_epron_rescue](art/blockbench/naval/su_epron_rescue.bbmodel) | 22 × 4.7 | 381 | 4 | 0 | [JPG](docs/soviet/naval/su_epron_rescue.jpg) |
| [su_moskvitch](art/blockbench/naval/su_moskvitch.bbmodel) | 15.2 × 3.2 | 353 | 2 | 0 | [JPG](docs/soviet/naval/su_moskvitch.jpg) |
| [su_moscow_canal](art/blockbench/naval/su_moscow_canal.bbmodel) | 34 × 5.8 | 673 | 3 | 0 | [JPG](docs/soviet/naval/su_moscow_canal.jpg) |
| [su_river_barge](art/blockbench/naval/su_river_barge.bbmodel) | 30 × 5.4 | 369 | 3 | 0 | [JPG](docs/soviet/naval/su_river_barge.jpg) |
| [su_lesovoz](art/blockbench/naval/su_lesovoz.bbmodel) | 46 × 7 | 721 | 6 | 0 | [JPG](docs/soviet/naval/su_lesovoz.jpg) |
| [su_liberty](art/blockbench/naval/su_liberty.bbmodel) | 58 × 7.9 | 839 | 8 | 2 | [JPG](docs/soviet/naval/su_liberty.jpg) |
| [su_sovetskaya_neft](art/blockbench/naval/su_sovetskaya_neft.bbmodel) | 60 × 8.2 | 733 | 5 | 0 | [JPG](docs/soviet/naval/su_sovetskaya_neft.jpg) |
| [su_kooperatsiya](art/blockbench/naval/su_kooperatsiya.bbmodel) | 45 × 7 | 863 | 6 | 0 | [JPG](docs/soviet/naval/su_kooperatsiya.jpg) |
| [su_krim](art/blockbench/naval/su_krim.bbmodel) | 51 × 7.2 | 1206 | 7 | 0 | [JPG](docs/soviet/naval/su_krim.jpg) |
| [su_abkhaziya](art/blockbench/naval/su_abkhaziya.bbmodel) | 51 × 7.2 | 1142 | 7 | 0 | [JPG](docs/soviet/naval/su_abkhaziya.jpg) |
| [su_iosif_stalin](art/blockbench/naval/su_iosif_stalin.bbmodel) | 60 × 8.4 | 1258 | 5 | 0 | [JPG](docs/soviet/naval/su_iosif_stalin.jpg) |
| [su_ib_stalin](art/blockbench/naval/su_ib_stalin.bbmodel) | 41 × 8.8 | 823 | 4 | 0 | [JPG](docs/soviet/naval/su_ib_stalin.jpg) |
| [su_ib_kaganovich](art/blockbench/naval/su_ib_kaganovich.bbmodel) | 41 × 8.8 | 795 | 4 | 0 | [JPG](docs/soviet/naval/su_ib_kaganovich.jpg) |
| [su_ib_mikoyan](art/blockbench/naval/su_ib_mikoyan.bbmodel) | 41 × 8.8 | 859 | 4 | 4 | [JPG](docs/soviet/naval/su_ib_mikoyan.jpg) |
| [su_ib_lenin](art/blockbench/naval/su_ib_lenin.bbmodel) | 33 × 7.8 | 727 | 4 | 0 | [JPG](docs/soviet/naval/su_ib_lenin.jpg) |
| [su_motobot](art/blockbench/naval/su_motobot.bbmodel) | 9.4 × 2.5 | 197 | 1 | 0 | [JPG](docs/soviet/naval/su_motobot.jpg) |
| [su_seiner](art/blockbench/naval/su_seiner.bbmodel) | 13.6 × 3.5 | 248 | 2 | 0 | [JPG](docs/soviet/naval/su_seiner.jpg) |
| [su_trawler_rt](art/blockbench/naval/su_trawler_rt.bbmodel) | 18.4 × 4.4 | 292 | 3 | 0 | [JPG](docs/soviet/naval/su_trawler_rt.jpg) |
| [su_sovetsky_soyuz](art/blockbench/naval/su_sovetsky_soyuz.bbmodel) | 90 × 13.2 | 1322 | 6 | 17 | [JPG](docs/soviet/naval/su_sovetsky_soyuz.jpg) |
| [su_kronshtadt](art/blockbench/naval/su_kronshtadt.bbmodel) | 82 × 10.6 | 1211 | 6 | 13 | [JPG](docs/soviet/naval/su_kronshtadt.jpg) |

<!-- end of Soviet navy -->

## 0.12.0 — Soviet Union Phase IV: aviation · 22 December 2026

54 editable Blockbench projects (`art/blockbench/vehicles/su_*.bbmodel`) with 8,328 elements, all built through the real Blockbench MCP by `tools/soviet_aviation/build_models.mjs` from `roster.py` and `model.js`. No German project, texture or generated mesh was reused and no paid generator was involved. [In-game gallery](docs/soviet/aviation/gallery.jpg).

Moving parts are separate groups with their own pivots: propellers, ailerons, elevators, rudders, main and nose or tail gear, stick and throttle. Glazing is a separate group drawn last. Related types share construction code, for example the Yak and Lavochkin families, but each has its own dimensions, engine, canopy, livery and texture. They are stylised at 1 block = 1 m and are not drawing-accurate replicas.

Measured span and length stay within 2.5% of the real figures. Most models are 12 to 23 cm too long because the elevator edge projects past the tail, and the Tu-4 and Be-6 are 52 cm too long at the tail turret. `contact.py` measures the true distance between surfaces and found every element of all 54 aircraft attached. `audit_geometry.py` found no non-finite UVs, degenerate faces or overlapping faces. `view.py` casts rays from the pilot's eye and sets the seat height; the clear share of the forward view is at least 0.90 in every type.

| Aircraft | Elements | Span × length (blocks) | Seats | Project |
|---|---:|---|---:|---|
| Polikarpov I-15 | 119 | 9.76 × 6.25 | 1 | su_i15.bbmodel |
| Polikarpov I-15bis | 120 | 10.21 × 6.43 | 1 | su_i15bis.bbmodel |
| Polikarpov I-16 | 111 | 9.01 × 6.28 | 1 | su_i16.bbmodel |
| Polikarpov I-153 Chaika | 119 | 10.01 × 6.32 | 1 | su_i153.bbmodel |
| Mikoyan-Gurevich MiG-1 | 133 | 10.21 × 8.32 | 1 | su_mig1.bbmodel |
| Mikoyan-Gurevich MiG-3 | 133 | 10.21 × 8.41 | 1 | su_mig3.bbmodel |
| Yakovlev Yak-1 | 135 | 10.01 × 8.64 | 1 | su_yak1.bbmodel |
| Yakovlev Yak-7B | 135 | 10.01 × 8.66 | 1 | su_yak7.bbmodel |
| Yakovlev Yak-9 | 131 | 9.75 × 8.71 | 1 | su_yak9.bbmodel |
| Yakovlev Yak-3 | 132 | 9.21 × 8.66 | 1 | su_yak3.bbmodel |
| Lavochkin-Gorbunov-Gudkov LaGG-3 | 135 | 9.81 × 8.97 | 1 | su_lagg3.bbmodel |
| Lavochkin La-5 | 130 | 9.81 × 8.83 | 1 | su_la5.bbmodel |
| Lavochkin La-5FN | 128 | 9.81 × 8.83 | 1 | su_la5fn.bbmodel |
| Lavochkin La-7 | 130 | 9.81 × 8.76 | 1 | su_la7.bbmodel |
| Bell P-39Q Airacobra (Lend-Lease) | 133 | 10.37 × 9.35 | 1 | su_p39.bbmodel |
| Lavochkin La-9 | 129 | 9.81 × 8.79 | 1 | su_la9.bbmodel |
| Lavochkin La-11 | 129 | 9.81 × 8.78 | 1 | su_la11.bbmodel |
| Ilyushin Il-2 | 136 | 14.61 × 11.83 | 1 | su_il2.bbmodel |
| Ilyushin Il-2M (Two-Seat) | 140 | 14.61 × 11.83 | 2 | su_il2m.bbmodel |
| Ilyushin Il-10 | 138 | 13.41 × 11.29 | 2 | su_il10.bbmodel |
| Sukhoi Su-2 | 136 | 14.31 × 10.63 | 2 | su_su2.bbmodel |
| Tupolev TB-3 | 238 | 41.81 × 25.31 | 6 | su_tb3.bbmodel |
| Tupolev SB | 163 | 20.34 × 12.40 | 3 | su_sb.bbmodel |
| Ilyushin DB-3 | 192 | 21.45 × 14.36 | 4 | su_db3.bbmodel |
| Ilyushin Il-4 | 192 | 21.45 × 14.95 | 4 | su_il4.bbmodel |
| Petlyakov Pe-2 | 167 | 17.17 × 12.88 | 3 | su_pe2.bbmodel |
| Petlyakov Pe-8 | 257 | 39.14 × 23.79 | 8 | su_pe8.bbmodel |
| Tupolev Tu-2 | 193 | 18.87 × 14.03 | 4 | su_tu2.bbmodel |
| Tupolev Tu-4 | 267 | 43.06 × 30.70 | 8 | su_tu4.bbmodel |
| Lisunov Li-2 | 225 | 28.82 × 19.76 | 14 | su_li2.bbmodel |
| Douglas C-47 Skytrain (Lend-Lease) | 230 | 29.12 × 19.54 | 14 | su_c47.bbmodel |
| Ilyushin Il-12 | 245 | 31.71 × 21.43 | 16 | su_il12.bbmodel |
| Antonov An-2 | 208 | 18.19 × 12.92 | 10 | su_an2.bbmodel |
| Ilyushin Il-14 (1950 Prototype) | 245 | 31.71 × 21.44 | 16 | su_il14.bbmodel |
| Polikarpov R-5 | 130 | 15.51 × 10.73 | 2 | su_r5.bbmodel |
| Polikarpov U-2 / Po-2 | 150 | 11.41 × 8.33 | 2 | su_po2.bbmodel |
| Yakovlev UT-1 | 108 | 7.31 × 5.89 | 1 | su_ut1.bbmodel |
| Yakovlev UT-2 | 140 | 10.21 × 7.15 | 2 | su_ut2.bbmodel |
| Petlyakov Pe-3 | 160 | 17.17 × 12.88 | 2 | su_pe3.bbmodel |
| Yakovlev Yak-11 | 153 | 9.41 × 8.66 | 2 | su_yak11.bbmodel |
| Yakovlev Yak-18 | 154 | 10.61 × 8.23 | 2 | su_yak18.bbmodel |
| Beriev MBR-2 | 133 | 19.01 × 13.64 | 3 | su_mbr2.bbmodel |
| Beriev Be-4 | 131 | 12.01 × 10.62 | 2 | su_be4.bbmodel |
| Consolidated PBY-5A Catalina (Soviet Navy) | 213 | 31.71 × 19.63 | 6 | su_pby5.bbmodel |
| Beriev Be-6 (1949 Prototype) | 203 | 33.01 × 24.02 | 6 | su_be6.bbmodel |
| Mikoyan-Gurevich MiG-9 | 117 | 10.01 × 9.87 | 1 | su_mig9.bbmodel |
| Sukhoi Su-9 (1946 Prototype) | 118 | 11.21 × 10.61 | 1 | su_su9_46.bbmodel |
| Yakovlev Yak-15 | 118 | 9.21 × 8.75 | 1 | su_yak15.bbmodel |
| Yakovlev Yak-17 | 121 | 9.36 × 8.75 | 1 | su_yak17.bbmodel |
| Mikoyan-Gurevich MiG-15 | 122 | 10.09 × 10.02 | 1 | su_mig15.bbmodel |
| Lavochkin La-15 | 122 | 8.84 × 9.66 | 1 | su_la15.bbmodel |
| Yakovlev Yak-23 | 117 | 8.74 × 8.17 | 1 | su_yak23.bbmodel |
| Mikoyan-Gurevich MiG-15bis | 124 | 10.09 × 10.03 | 1 | su_mig15bis.bbmodel |
| Ilyushin Il-28 | 140 | 21.46 × 17.76 | 3 | su_il28.bbmodel |

<!-- end of Soviet aviation -->

## 0.12.0 — Soviet Union Phase III · 22 December 2026

47 free-format Blockbench projects with embedded 256 × 256 atlases, 27,355 elements and 216 seat positions. The tables follow [the gameplay gallery](docs/soviet/armor/gallery.jpg), left to right. Dimensions are art targets in blocks, excluding gun overhang and aerials.

The native OBJ is exported in Blockbench. The exporter groups faces by movement pivot, converts axes to MTS and renders inventory icons. The moving groups are controlled by MTS JSON and HNA variables. The editable files contain the geometry and pivots without a baked animation timeline. The Soviet ammunition item uses the existing Soviet supply box art.

See the [Blockbench checks](docs/soviet/armor/blockbench-checks.json) for per-model warnings. The final pass reported no coplanar overlaps. Blockbench flags parts such as isolated cube groups attached to mesh surfaces for manual review. A bounding-box contact pass found six disconnected lamps on three vehicles. A crossmember was added and the full pass found zero separated parts. Bounding-box contact cannot certify every mesh seam, hidden face, seat clearance or animated joint. Curved end runs are fixed, with moving straight track runs and rotating wheels. Auxiliary turrets are visual details. The closed interiors and the lighter scout silhouettes still need individual review.

| Source | Elements | MTS groups | Hull L × W and target height |
|---|---:|---:|---|
| [su_t26.bbmodel](art/blockbench/vehicles/su_t26.bbmodel) | 637 | 33 | 4.62 × 2.44 × 2.33 |
| [su_bt5.bbmodel](art/blockbench/vehicles/su_bt5.bbmodel) | 581 | 25 | 5.58 × 2.23 × 2.25 |
| [su_bt7.bbmodel](art/blockbench/vehicles/su_bt7.bbmodel) | 581 | 25 | 5.66 × 2.29 × 2.42 |
| [su_bt7m.bbmodel](art/blockbench/vehicles/su_bt7m.bbmodel) | 587 | 25 | 5.66 × 2.29 × 2.42 |
| [su_t37a.bbmodel](art/blockbench/vehicles/su_t37a.bbmodel) | 503 | 24 | 3.73 × 1.94 × 1.84 |
| [su_t38.bbmodel](art/blockbench/vehicles/su_t38.bbmodel) | 511 | 24 | 3.78 × 2.33 × 1.63 |
| [su_t40.bbmodel](art/blockbench/vehicles/su_t40.bbmodel) | 519 | 24 | 4.11 × 2.33 × 1.91 |
| [su_t50.bbmodel](art/blockbench/vehicles/su_t50.bbmodel) | 616 | 29 | 5.2 × 2.47 × 2.16 |
| [su_t60.bbmodel](art/blockbench/vehicles/su_t60.bbmodel) | 514 | 25 | 4.1 × 2.3 × 1.75 |
| [su_t70.bbmodel](art/blockbench/vehicles/su_t70.bbmodel) | 546 | 27 | 4.29 × 2.32 × 2.04 |
| [su_t80.bbmodel](art/blockbench/vehicles/su_t80.bbmodel) | 549 | 27 | 4.29 × 2.42 × 2.18 |
| [su_t28.bbmodel](art/blockbench/vehicles/su_t28.bbmodel) | 860 | 41 | 7.44 × 2.87 × 2.82 |
| [su_t34_40.bbmodel](art/blockbench/vehicles/su_t34_40.bbmodel) | 622 | 27 | 5.92 × 3.0 × 2.41 |
| [su_t34_41.bbmodel](art/blockbench/vehicles/su_t34_41.bbmodel) | 622 | 27 | 5.92 × 3.0 × 2.43 |
| [su_t34_42.bbmodel](art/blockbench/vehicles/su_t34_42.bbmodel) | 630 | 27 | 6.1 × 3.0 × 2.45 |
| [su_t34_43.bbmodel](art/blockbench/vehicles/su_t34_43.bbmodel) | 630 | 27 | 6.1 × 3.0 × 2.6 |
| [su_t34_85.bbmodel](art/blockbench/vehicles/su_t34_85.bbmodel) | 633 | 27 | 6.1 × 3.0 × 2.72 |
| [su_t44.bbmodel](art/blockbench/vehicles/su_t44.bbmodel) | 630 | 27 | 6.07 × 3.18 × 2.46 |
| [su_t54_47.bbmodel](art/blockbench/vehicles/su_t54_47.bbmodel) | 630 | 27 | 6.04 × 3.27 × 2.4 |
| [su_t54_49.bbmodel](art/blockbench/vehicles/su_t54_49.bbmodel) | 630 | 27 | 6.04 × 3.27 × 2.4 |
| [su_t35.bbmodel](art/blockbench/vehicles/su_t35.bbmodel) | 873 | 33 | 9.72 × 3.2 × 3.43 |
| [su_kv1.bbmodel](art/blockbench/vehicles/su_kv1.bbmodel) | 681 | 29 | 6.75 × 3.32 × 2.71 |
| [su_kv1s.bbmodel](art/blockbench/vehicles/su_kv1s.bbmodel) | 681 | 29 | 6.75 × 3.25 × 2.64 |
| [su_kv2.bbmodel](art/blockbench/vehicles/su_kv2.bbmodel) | 693 | 29 | 6.8 × 3.32 × 3.65 |
| [su_kv85.bbmodel](art/blockbench/vehicles/su_kv85.bbmodel) | 686 | 29 | 6.9 × 3.25 × 2.78 |
| [su_is1.bbmodel](art/blockbench/vehicles/su_is1.bbmodel) | 678 | 29 | 6.77 × 3.07 × 2.74 |
| [su_is2.bbmodel](art/blockbench/vehicles/su_is2.bbmodel) | 682 | 29 | 6.77 × 3.07 × 2.73 |
| [su_is3.bbmodel](art/blockbench/vehicles/su_is3.bbmodel) | 690 | 29 | 6.9 × 3.2 × 2.45 |
| [su_is4.bbmodel](art/blockbench/vehicles/su_is4.bbmodel) | 706 | 31 | 6.6 × 3.26 × 2.48 |
| [su_su76.bbmodel](art/blockbench/vehicles/su_su76.bbmodel) | 600 | 28 | 4.88 × 2.74 × 2.2 |
| [su_su76m.bbmodel](art/blockbench/vehicles/su_su76m.bbmodel) | 591 | 26 | 4.88 × 2.74 × 2.2 |
| [su_su85.bbmodel](art/blockbench/vehicles/su_su85.bbmodel) | 630 | 26 | 6.1 × 3.0 × 2.45 |
| [su_su100.bbmodel](art/blockbench/vehicles/su_su100.bbmodel) | 630 | 26 | 6.1 × 3.0 × 2.25 |
| [su_su122.bbmodel](art/blockbench/vehicles/su_su122.bbmodel) | 633 | 26 | 6.1 × 3.0 × 2.32 |
| [su_su152.bbmodel](art/blockbench/vehicles/su_su152.bbmodel) | 685 | 28 | 6.75 × 3.25 × 2.45 |
| [su_isu122.bbmodel](art/blockbench/vehicles/su_isu122.bbmodel) | 681 | 28 | 6.77 × 3.07 × 2.48 |
| [su_isu152.bbmodel](art/blockbench/vehicles/su_isu152.bbmodel) | 685 | 28 | 6.77 × 3.07 × 2.48 |
| [su_ba6.bbmodel](art/blockbench/vehicles/su_ba6.bbmodel) | 151 | 15 | 4.9 × 2.07 × 2.36 |
| [su_ba10.bbmodel](art/blockbench/vehicles/su_ba10.bbmodel) | 151 | 15 | 4.65 × 2.07 × 2.21 |
| [su_ba20.bbmodel](art/blockbench/vehicles/su_ba20.bbmodel) | 116 | 12 | 4.31 × 1.75 × 2.13 |
| [su_ba64.bbmodel](art/blockbench/vehicles/su_ba64.bbmodel) | 116 | 12 | 3.66 × 1.69 × 1.9 |
| [su_btr40.bbmodel](art/blockbench/vehicles/su_btr40.bbmodel) | 124 | 7 | 5.0 × 1.9 × 2.04 |
| [su_btr152.bbmodel](art/blockbench/vehicles/su_btr152.bbmodel) | 179 | 9 | 6.83 × 2.32 × 2.36 |
| [su_smk.bbmodel](art/blockbench/vehicles/su_smk.bbmodel) | 812 | 33 | 8.75 × 3.36 × 3.35 |
| [su_t100.bbmodel](art/blockbench/vehicles/su_t100.bbmodel) | 807 | 33 | 8.5 × 3.4 × 3.43 |
| [su_t43.bbmodel](art/blockbench/vehicles/su_t43.bbmodel) | 630 | 27 | 6.03 × 3.05 × 2.58 |
| [su_is7.bbmodel](art/blockbench/vehicles/su_is7.bbmodel) | 733 | 31 | 7.38 × 3.4 × 2.49 |

<!-- end of Soviet armour -->

## 0.12.0 — Soviet ground vehicles (Blockbench MCP)

Every model was built in a live Blockbench 5.2.4 through Blockbench MCP from a generated spec (`vehicles/specs_su/gen_su_*.py`) by `tools/soviet_vehicles/bb_runner.mjs`, at 1:1 scale (16 px = 1 m). The runner ran fix_z_fighting, pack_uv, create_texture, detail_cubes and check_model; `tools/soviet_vehicles/issues_su.py` reports 0 floating parts and 0 coplanar overlaps for all 49 vehicle models. The 13 wheel models still report coplanar faces inside their hubs. Sources: `art/blockbench/vehicles/su_*.bbmodel`; review renders were written to `build/su_vehicle_reviews/` (not shipped).

| id | cubes | texture | layout |
|---|---|---|---|
| su_gaz_a | 225 | 256×512 | car, 4 seats, 4 opening doors |
| su_gaz_m1 | 259 | 512×512 | car, 4 seats, 4 opening doors |
| su_gaz_m1_taxi | 262 | 512×512 | car, 4 seats, 4 opening doors |
| su_gaz_m1_nkvd | 260 | 512×512 | car, 4 seats, 4 opening doors |
| su_gaz_11_73 | 253 | 512×512 | car, 4 seats, 4 opening doors |
| su_gaz_61 | 259 | 512×512 | car, 4 seats, 4 opening doors |
| su_gaz_m20 | 210 | 512×256 | car, 4 seats, 4 opening doors |
| su_gaz_m20_taxi | 213 | 512×256 | car, 4 seats, 4 opening doors |
| su_kim_10 | 211 | 256×512 | car, 4 seats, 2 opening doors |
| su_moskvich_400 | 227 | 256×512 | car, 4 seats, 4 opening doors |
| su_zis_101 | 290 | 512×512 | car, 6 seats, 4 opening doors |
| su_zis_110 | 232 | 512×512 | car, 6 seats, 4 opening doors |
| su_gaz_aa | 231 | 512×512 | truck, 6 seats, 2 opening doors |
| su_gaz_mm | 222 | 512×512 | truck, 6 seats, 2 opening doors |
| su_gaz_aaa | 289 | 512×512 | truck, 8 seats, 2 opening doors |
| su_gaz_55 | 249 | 512×512 | truck, 5 seats, 4 opening doors |
| su_gaz_aaa_prm | 272 | 512×512 | truck, 3 seats, 4 opening doors |
| su_gaz_51 | 228 | 512×512 | truck, 6 seats, 2 opening doors |
| su_gaz_63 | 258 | 512×512 | truck, 6 seats, 2 opening doors |
| su_zis_5 | 233 | 512×512 | truck, 6 seats, 2 opening doors |
| su_zis_6 | 266 | 512×512 | truck, 6 seats, 2 opening doors |
| su_zis_6_bz35 | 274 | 512×1024 | truck, 2 seats, 2 opening doors |
| su_zis_5_pmz2 | 284 | 512×1024 | truck, 8 seats, 2 opening doors |
| su_yag_6 | 231 | 512×512 | truck, 6 seats, 2 opening doors |
| su_yag_10 | 264 | 512×1024 | truck, 6 seats, 2 opening doors |
| su_zis_150 | 222 | 512×512 | truck, 6 seats, 2 opening doors |
| su_zis_151 | 269 | 512×1024 | truck, 10 seats, 2 opening doors |
| su_studebaker_us6 | 282 | 512×1024 | truck, 8 seats, 2 opening doors |
| su_gaz_03_30 | 221 | 512×512 | bus, 20 seats, 2 opening doors |
| su_zis_8 | 231 | 1024×512 | bus, 24 seats, 2 opening doors |
| su_zis_16 | 238 | 1024×1024 | bus, 28 seats, 2 opening doors |
| su_zis_154 | 284 | 1024×1024 | bus, 32 seats, 3 opening doors |
| su_zis_155 | 255 | 1024×1024 | bus, 28 seats, 3 opening doors |
| su_gaz_64 | 215 | 256×512 | jeep, 4 seats, 0 opening doors |
| su_gaz_67 | 215 | 256×512 | jeep, 4 seats, 0 opening doors |
| su_gaz_67b | 233 | 256×512 | jeep, 4 seats, 0 opening doors |
| su_stz_1 | 186 | 256×512 | wheeled_tractor, 1 seats, 0 opening doors |
| su_universal | 185 | 256×256 | wheeled_tractor, 1 seats, 0 opening doors |
| su_kommunar | 365 | 512×512 | crawler, 1 seats, 0 opening doors |
| su_stz_3 | 302 | 512×256 | crawler, 1 seats, 0 opening doors |
| su_s_60 | 334 | 512×512 | crawler, 1 seats, 0 opening doors |
| su_s_65 | 353 | 512×512 | crawler, 1 seats, 2 opening doors |
| su_dt_54 | 323 | 512×256 | crawler, 1 seats, 2 opening doors |
| su_pmz_a750 | 119 | 128×128 | motorcycle, 2 seats, 0 opening doors |
| su_pmz_a750_sidecar | 185 | 128×256 | motorcycle, 3 seats, 0 opening doors |
| su_tiz_am600 | 112 | 128×128 | motorcycle, 2 seats, 0 opening doors |
| su_tiz_am600_sidecar | 178 | 128×256 | motorcycle, 3 seats, 0 opening doors |
| su_m72 | 127 | 128×128 | motorcycle, 2 seats, 0 opening doors |
| su_m72_sidecar | 193 | 128×256 | motorcycle, 3 seats, 0 opening doors |

Animated parts: doors and door glass (`$door_*`, `$window_door_*`), steering wheels or motorcycle forks, crawler road wheels, idlers and sprockets, moving track links and steering clutch levers. Glass objects are named `window*` so MTS renders them translucent. Item icons are 16×16 pixel-art from `art/icons/vehicles/`.

## 0.12.0 — Soviet equipment

98 editable Blockbench projects with embedded original textures, 3,192 cubes and 84 animation clips. The 128 × 128 box UV layout uses 256 × 256 PNGs. The 62 wearables follow HNA humanoid parts. The 36 handheld items have their own idle tracks. Firearms also move the action and feed groups.

[Blockbench MCP source](tools/soviet/blockbench.js) accepts batches of rows from [models.json](tools/soviet/models.json). Run one batch at a time with at most ten rows and the project folders present. The Blockbench session writes projects, geometry, animation and previews. The script uses the repository's Windows location. Run `python tools/soviet/bundle.py` from the project root after export and `python tools/soviet/audit.py` to check files, UV bounds, animation references, faces and rest-pose bounding-box connectivity. This check cannot prove clearance during motion.

| Editable project | Cubes | Bones | Animation clips |
|---|---:|---:|---|
| [su_worker_cap](art/blockbench/soviet/su_worker_cap.bbmodel) | 7 | 1 | Humanoid pose |
| [su_miner_cap](art/blockbench/soviet/su_miner_cap.bbmodel) | 19 | 1 | Humanoid pose |
| [su_rail_cap](art/blockbench/soviet/su_rail_cap.bbmodel) | 10 | 1 | Humanoid pose |
| [su_nurse_cap](art/blockbench/soviet/su_nurse_cap.bbmodel) | 6 | 1 | Humanoid pose |
| [su_civil_hat](art/blockbench/soviet/su_civil_hat.bbmodel) | 10 | 1 | Humanoid pose |
| [su_factory](art/blockbench/soviet/su_factory.bbmodel) | 16 | 3 | Humanoid pose |
| [su_miner](art/blockbench/soviet/su_miner.bbmodel) | 16 | 3 | Humanoid pose |
| [su_farmer](art/blockbench/soviet/su_farmer.bbmodel) | 16 | 3 | Humanoid pose |
| [su_railway](art/blockbench/soviet/su_railway.bbmodel) | 29 | 3 | Humanoid pose |
| [su_builder](art/blockbench/soviet/su_builder.bbmodel) | 16 | 3 | Humanoid pose |
| [su_fisher](art/blockbench/soviet/su_fisher.bbmodel) | 24 | 3 | Humanoid pose |
| [su_merchant](art/blockbench/soviet/su_merchant.bbmodel) | 20 | 3 | Humanoid pose |
| [su_official](art/blockbench/soviet/su_official.bbmodel) | 29 | 3 | Humanoid pose |
| [su_doctor](art/blockbench/soviet/su_doctor.bbmodel) | 20 | 3 | Humanoid pose |
| [su_nurse](art/blockbench/soviet/su_nurse.bbmodel) | 13 | 3 | Humanoid pose |
| [su_citizen](art/blockbench/soviet/su_citizen.bbmodel) | 16 | 3 | Humanoid pose |
| [su_civil_winter](art/blockbench/soviet/su_civil_winter.bbmodel) | 28 | 3 | Humanoid pose |
| [su_work_legs](art/blockbench/soviet/su_work_legs.bbmodel) | 10 | 2 | Humanoid pose |
| [su_civil_legs](art/blockbench/soviet/su_civil_legs.bbmodel) | 8 | 2 | Humanoid pose |
| [su_work_boots](art/blockbench/soviet/su_work_boots.bbmodel) | 10 | 2 | Humanoid pose |
| [su_shoes](art/blockbench/soviet/su_shoes.bbmodel) | 16 | 2 | Humanoid pose |
| [su_meshok](art/blockbench/soviet/su_meshok.bbmodel) | 14 | 1 | idle |
| [su_pouches](art/blockbench/soviet/su_pouches.bbmodel) | 17 | 1 | idle |
| [su_flask](art/blockbench/soviet/su_flask.bbmodel) | 13 | 1 | idle |
| [su_field_bag](art/blockbench/soviet/su_field_bag.bbmodel) | 10 | 1 | idle |
| [su_binoculars](art/blockbench/soviet/su_binoculars.bbmodel) | 78 | 1 | idle |
| [su_spade](art/blockbench/soviet/su_spade.bbmodel) | 11 | 1 | idle |
| [su_medical](art/blockbench/soviet/su_medical.bbmodel) | 11 | 1 | idle |
| [su_radio](art/blockbench/soviet/su_radio.bbmodel) | 35 | 1 | idle |
| [su_tools](art/blockbench/soviet/su_tools.bbmodel) | 10 | 1 | idle |
| [su_rifle_ammo](art/blockbench/soviet/su_rifle_ammo.bbmodel) | 11 | 1 | idle |
| [su_pistol_ammo](art/blockbench/soviet/su_pistol_ammo.bbmodel) | 10 | 1 | idle |
| [su_service_ammo](art/blockbench/soviet/su_service_ammo.bbmodel) | 12 | 1 | idle |
| [su_pilotka](art/blockbench/soviet/su_pilotka.bbmodel) | 7 | 1 | Humanoid pose |
| [su_budenovka](art/blockbench/soviet/su_budenovka.bbmodel) | 13 | 1 | Humanoid pose |
| [su_border_hood](art/blockbench/soviet/su_border_hood.bbmodel) | 13 | 1 | Humanoid pose |
| [su_visor](art/blockbench/soviet/su_visor.bbmodel) | 10 | 1 | Humanoid pose |
| [su_border_cap](art/blockbench/soviet/su_border_cap.bbmodel) | 10 | 1 | Humanoid pose |
| [su_general_cap](art/blockbench/soviet/su_general_cap.bbmodel) | 10 | 1 | Humanoid pose |
| [su_ushanka](art/blockbench/soviet/su_ushanka.bbmodel) | 10 | 1 | Humanoid pose |
| [su_ssh36](art/blockbench/soviet/su_ssh36.bbmodel) | 15 | 1 | Humanoid pose |
| [su_ssh39](art/blockbench/soviet/su_ssh39.bbmodel) | 11 | 1 | Humanoid pose |
| [su_ssh40](art/blockbench/soviet/su_ssh40.bbmodel) | 13 | 1 | Humanoid pose |
| [su_tank_helmet](art/blockbench/soviet/su_tank_helmet.bbmodel) | 43 | 1 | Humanoid pose |
| [su_flight_helmet](art/blockbench/soviet/su_flight_helmet.bbmodel) | 62 | 1 | Humanoid pose |
| [su_navy_cap](art/blockbench/soviet/su_navy_cap.bbmodel) | 8 | 1 | Humanoid pose |
| [su_gas_mask](art/blockbench/soviet/su_gas_mask.bbmodel) | 37 | 1 | Humanoid pose |
| [su_gym35](art/blockbench/soviet/su_gym35.bbmodel) | 22 | 3 | Humanoid pose |
| [su_summer35](art/blockbench/soviet/su_summer35.bbmodel) | 22 | 3 | Humanoid pose |
| [su_officer35](art/blockbench/soviet/su_officer35.bbmodel) | 30 | 3 | Humanoid pose |
| [su_general40](art/blockbench/soviet/su_general40.bbmodel) | 28 | 3 | Humanoid pose |
| [su_greatcoat](art/blockbench/soviet/su_greatcoat.bbmodel) | 23 | 3 | Humanoid pose |
| [su_tank_suit](art/blockbench/soviet/su_tank_suit.bbmodel) | 19 | 3 | Humanoid pose |
| [su_flight](art/blockbench/soviet/su_flight.bbmodel) | 24 | 3 | Humanoid pose |
| [su_sailor](art/blockbench/soviet/su_sailor.bbmodel) | 23 | 3 | Humanoid pose |
| [su_marine](art/blockbench/soviet/su_marine.bbmodel) | 23 | 3 | Humanoid pose |
| [su_artillery](art/blockbench/soviet/su_artillery.bbmodel) | 22 | 3 | Humanoid pose |
| [su_engineer](art/blockbench/soviet/su_engineer.bbmodel) | 28 | 3 | Humanoid pose |
| [su_medic](art/blockbench/soviet/su_medic.bbmodel) | 27 | 3 | Humanoid pose |
| [su_padded](art/blockbench/soviet/su_padded.bbmodel) | 31 | 3 | Humanoid pose |
| [su_scout](art/blockbench/soviet/su_scout.bbmodel) | 34 | 3 | Humanoid pose |
| [su_border](art/blockbench/soviet/su_border.bbmodel) | 22 | 3 | Humanoid pose |
| [su_gym43](art/blockbench/soviet/su_gym43.bbmodel) | 24 | 3 | Humanoid pose |
| [su_officer43](art/blockbench/soviet/su_officer43.bbmodel) | 34 | 3 | Humanoid pose |
| [su_parade45](art/blockbench/soviet/su_parade45.bbmodel) | 33 | 3 | Humanoid pose |
| [su_army46](art/blockbench/soviet/su_army46.bbmodel) | 26 | 3 | Humanoid pose |
| [su_sn42](art/blockbench/soviet/su_sn42.bbmodel) | 22 | 3 | Humanoid pose |
| [su_breeches](art/blockbench/soviet/su_breeches.bbmodel) | 8 | 2 | Humanoid pose |
| [su_officer_legs](art/blockbench/soviet/su_officer_legs.bbmodel) | 8 | 2 | Humanoid pose |
| [su_crew_legs](art/blockbench/soviet/su_crew_legs.bbmodel) | 8 | 2 | Humanoid pose |
| [su_navy_legs](art/blockbench/soviet/su_navy_legs.bbmodel) | 8 | 2 | Humanoid pose |
| [su_winter_legs](art/blockbench/soviet/su_winter_legs.bbmodel) | 14 | 2 | Humanoid pose |
| [su_boots](art/blockbench/soviet/su_boots.bbmodel) | 10 | 2 | Humanoid pose |
| [su_valenki](art/blockbench/soviet/su_valenki.bbmodel) | 10 | 2 | Humanoid pose |
| [su_nagant](art/blockbench/soviet/su_nagant.bbmodel) | 46 | 3 | idle, fire, reload |
| [su_tt33](art/blockbench/soviet/su_tt33.bbmodel) | 46 | 3 | idle, fire, reload |
| [su_mosin30](art/blockbench/soviet/su_mosin30.bbmodel) | 47 | 3 | idle, fire, reload |
| [su_mosin38](art/blockbench/soviet/su_mosin38.bbmodel) | 47 | 3 | idle, fire, reload |
| [su_mosin44](art/blockbench/soviet/su_mosin44.bbmodel) | 49 | 3 | idle, fire, reload |
| [su_avs36](art/blockbench/soviet/su_avs36.bbmodel) | 61 | 3 | idle, fire, reload |
| [su_svt38](art/blockbench/soviet/su_svt38.bbmodel) | 63 | 3 | idle, fire, reload |
| [su_svt40](art/blockbench/soviet/su_svt40.bbmodel) | 63 | 3 | idle, fire, reload |
| [su_sks](art/blockbench/soviet/su_sks.bbmodel) | 50 | 3 | idle, fire, reload |
| [su_ppd34](art/blockbench/soviet/su_ppd34.bbmodel) | 62 | 3 | idle, fire, reload |
| [su_ppd40](art/blockbench/soviet/su_ppd40.bbmodel) | 81 | 3 | idle, fire, reload |
| [su_ppsh41](art/blockbench/soviet/su_ppsh41.bbmodel) | 90 | 3 | idle, fire, reload |
| [su_pps42](art/blockbench/soviet/su_pps42.bbmodel) | 84 | 3 | idle, fire, reload |
| [su_pps43](art/blockbench/soviet/su_pps43.bbmodel) | 78 | 3 | idle, fire, reload |
| [su_dp27](art/blockbench/soviet/su_dp27.bbmodel) | 89 | 3 | idle, fire, reload |
| [su_dpm](art/blockbench/soviet/su_dpm.bbmodel) | 109 | 3 | idle, fire, reload |
| [su_dt29](art/blockbench/soviet/su_dt29.bbmodel) | 96 | 3 | idle, fire, reload |
| [su_maxim](art/blockbench/soviet/su_maxim.bbmodel) | 106 | 3 | idle, fire, reload |
| [su_ds39](art/blockbench/soviet/su_ds39.bbmodel) | 49 | 3 | idle, fire, reload |
| [su_sg43](art/blockbench/soviet/su_sg43.bbmodel) | 88 | 3 | idle, fire, reload |
| [su_dshk](art/blockbench/soviet/su_dshk.bbmodel) | 106 | 3 | idle, fire, reload |
| [su_rp46](art/blockbench/soviet/su_rp46.bbmodel) | 102 | 3 | idle, fire, reload |
| [su_rpd](art/blockbench/soviet/su_rpd.bbmodel) | 95 | 3 | idle, fire, reload |
| [su_ak47](art/blockbench/soviet/su_ak47.bbmodel) | 69 | 3 | idle, fire, reload |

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
