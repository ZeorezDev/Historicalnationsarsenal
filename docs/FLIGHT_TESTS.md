# Flight results · 0.9.0 · 20 December 2026

All 28 aircraft completed the automated flat-world course. The complete run recorded 272 successful checks and zero failed checks. Input timing is fixed. These are Minecraft measurements. They do not describe historical performance.

The pilot applies W, then S at idle, accelerates, climbs, turns left and reduces power. W and S show forward and reverse travel in blocks. Peak is height above the field in blocks. Bank is the highest absolute roll in degrees. Landing requires ground contact at field elevation with the aircraft alive and the pilot still aboard. A fixed undercarriage remains extended.

| Aircraft | W | S | Peak | Bank | Gear raised | Landing tick |
|---|---:|---:|---:|---:|---|---:|
| Fieseler Fi 156 Storch | 0.61 | -2.60 | 8.9 | 17.9 | Fixed | 228 |
| Messerschmitt Bf 109 E | 0.64 | -2.85 | 18.8 | 22.4 | Yes | 251 |
| Messerschmitt Bf 109 F | 0.64 | -2.85 | 18.8 | 22.4 | Yes | 251 |
| Messerschmitt Bf 109 G | 0.64 | -2.85 | 18.9 | 22.4 | Yes | 252 |
| Messerschmitt Bf 109 K | 0.64 | -2.85 | 19.0 | 22.4 | Yes | 252 |
| Focke-Wulf Fw 190 A | 0.63 | -2.86 | 17.3 | 22.3 | Yes | 248 |
| Focke-Wulf Fw 190 D | 0.64 | -2.86 | 17.9 | 22.3 | Yes | 248 |
| Focke-Wulf Ta 152 H | 0.64 | -2.85 | 17.8 | 21.2 | Yes | 251 |
| Messerschmitt Bf 110 C | 0.64 | -2.84 | 17.7 | 20.6 | Yes | 253 |
| Messerschmitt Me 262 | 0.65 | -2.83 | 30.0 | 23.7 | Yes | 288 |
| Heinkel He 162 | 0.65 | -2.84 | 30.5 | 22.9 | Yes | 281 |
| Junkers Ju 87 B Stuka | 0.64 | -2.85 | 9.8 | 21.3 | Fixed | 229 |
| Junkers Ju 88 A-1 | 0.64 | -2.83 | 8.9 | 19.9 | Yes | 229 |
| Heinkel He 111 P | 0.64 | -2.82 | 8.2 | 18.7 | Yes | 228 |
| Dornier Do 17 Z | 0.65 | -2.83 | 9.2 | 20.0 | Yes | 229 |
| Dornier Do 217 E | 0.64 | -2.83 | 9.1 | 19.7 | Yes | 231 |
| Henschel Hs 129 B | 0.64 | -2.84 | 10.0 | 21.2 | Yes | 231 |
| Heinkel He 177 Greif | 0.65 | -2.78 | 6.9 | 16.3 | Yes | 227 |
| Arado Ar 234 B Blitz | 0.65 | -2.83 | 29.7 | 21.2 | Yes | 291 |
| Junkers Ju 52/3m | 0.64 | -2.80 | 7.3 | 17.0 | Fixed | 228 |
| Junkers Ju 90 | 0.64 | -2.77 | 6.1 | 18.8 | Yes | 230 |
| Focke-Wulf Fw 200 Condor | 0.68 | -2.77 | 6.6 | 19.2 | Yes | 231 |
| Messerschmitt Me 323 Gigant | 0.69 | -2.54 | 3.1 | 14.5 | Fixed | 217 |
| Siebel Si 204 D | 0.68 | -2.82 | 9.1 | 20.3 | Yes | 237 |
| Focke-Wulf Fw 189 Uhu | 0.68 | -2.82 | 10.0 | 21.1 | Yes | 237 |
| Henschel Hs 126 | 0.68 | -2.84 | 10.7 | 22.7 | Fixed | 235 |
| Arado Ar 96 | 0.68 | -2.84 | 11.7 | 23.4 | Yes | 236 |
| Bücker Bü 131 Jungmann | 0.68 | -2.85 | 12.2 | 22.8 | Fixed | 235 |

The separate loopback test used two Minecraft clients in the Bf 110. Both recorded retraction, extension and touchdown. Their terminal positions differed by 0.13 blocks. Peak bank measured 24.6 degrees at the pilot and 16.2 degrees at the passenger. The passenger sees an approximation calculated from heading changes.

The local source log is `build/prepare-peer.log`. The client fixture lives under `src/flightTest` and requires an isolated flat test world.
