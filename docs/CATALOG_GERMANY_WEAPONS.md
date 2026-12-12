# Germany — weapons and equipment inventory (v0.3.0)

Produced before modeling, as the brief requires. It lists **historical identification, introduction dates and
museum records only**. Gameplay values in the content files are abstract, fictional Minecraft numbers; nothing
here describes construction, mechanisms or real-world performance.

Introduction dates are the documented adoption or first issue; an item is never dated earlier than that.
"Periods" are the country periods of the `germany` profile in which the item is listed.

## Weapons (10)

| ID | Name | Type (gameplay) | Introduced | Periods | Museum record(s) |
|---|---|---|---|---|---|
| de_kar98k | Karabiner 98k | rifle | 1935 | prewar, wartime | IWM 30035946 (Mauser, Oberndorf, 1939); AWM C1262244 |
| de_gewehr43 | Gewehr 43 | rifle (self-loading) | 1943 | wartime | AWM REL/05157 (1945) |
| de_luger_p08 | Pistole 08 | pistol | 1908 | prewar, wartime | AWM C1006959 |
| de_walther_p38 | Walther P 38 | pistol | 1940 | wartime | DHM W 69/4 (1938–45); Royal Museums Greenwich rmgc-object-221950 |
| de_mp40 | Maschinenpistole 40 | smg | 1940 | wartime | DHM W 93/23 (MP 38/40 magazine, prob. 1943) |
| de_mg34 | Maschinengewehr 34 | mg | 1936 | prewar, wartime | AWM C375022 (captured, Libya 1941); US Navy History and Heritage Command MG34 |
| de_mg42 | Maschinengewehr 42 | mg | 1942 | wartime | Royal Armouries "MG42 machine gun"; Musée de l'Armée (Gustloff-Werke) |
| de_stg44 | Sturmgewehr 44 | assault | 1944 | wartime | DHM W 72/16; AWM C1081085 (1945); IWM 30034544 (MP 43 variant) |
| de_panzerfaust | Panzerfaust 30 | launcher (single use) | 1943 | wartime | DHM 1989/1505.1 (Panzerfaust 30 m klein) |
| de_stick_grenade | Stielhandgranate 24 | grenade | 1924 | prewar, wartime | AWM REL24253; AWM REL/16085 (dated 1938) |

The MP 40 was preceded by the MP 38 (1938) and the StG 44 by the MP 43 (1943); this catalog uses the later,
documented designations and dates.

## Fictional ammunition (3)

| ID | Used by | Introduced (earliest user) | Record |
|---|---|---|---|
| de_rifle_ammo | Kar98k, G43, MG34, MG42 | 1935 | AWM REL32728 (Patronenkasten 15, MG34/42 ammunition box) |
| de_pistol_ammo | P08, P38, MP40 | 1908 | DHM W 93/23 (MP 38/40 magazine) |
| de_short_rifle_ammo | StG 44 | 1944 | AWM C1081085 (StG 44 with magazine) |

Ammunition is a gameplay abstraction: one item is one shot for any weapon of its group.

## Equipment (11)

| ID | Name | Function (gameplay) | Introduced | Record(s) |
|---|---|---|---|---|
| de_binoculars | Dienstglas 6×30 | binoculars (zoom) | 1936 | Museum Platkow kI-06 (Wehrmacht service binoculars, 1940) |
| de_field_telephone | Feldfernsprecher 33 | field_telephone | 1933 | Einrichmuseum 00523 (FF 33, 1939); museum comp:ex, Ratingen (FF 33, 1938) |
| de_tornister | Tornister 34 | storage, 3 rows | 1934 | Museum Berlin-Karlshorst 209285 (after 1934) |
| de_bread_bag | Brotbeutel | storage, 1 row | 1936 | Museum Berlin-Karlshorst 200083 (1940/41) |
| de_cartridge_pouches | Patronentaschen | storage, 1 row | 1936 | Museum Berlin-Karlshorst 200086 (1940), 208777-1 (before 1936) |
| de_canteen | Feldflasche | canteen | 1936 | Museum Berlin-Karlshorst 200085 (1940/41), 204382 (before 1945) |
| de_field_spade | Feldspaten | shovel | 1936 | Gedenkstätte Seelower Höhen (Wehrmacht fixed-handle spade) |
| de_medical_bag | Sanitätstasche | medical_kit | 1936 | PENDING: WWII record; visual reference Verbandtasche, Historisches Museum der Pfalz (1914–18) |
| de_pistol_holster | Pistolentasche (officer) | storage, 1 row | 1936 | Museum Berlin-Karlshorst 204854 (1930s) |
| de_mining_pick | Spitzhacke (Doppelkeilhaue) | pickaxe | 1936 | Hammerschmiede Reichenbach RE-2021-2-0007 (20th century) |
| de_weapon_toolkit | Waffenreinigungsgerät | toolkit (repairs weapons) | 1936 | PENDING: dated cleaning-kit record; visual reference Werkzeugtasche, Museum des Heimatvereins Hörde 2022.2060 (1960s) |

Not included: rifle grenades, flamethrowers, mortars, mines and any crew-served artillery (later versions or out
of scope), and anything associated with party or SS organisations.

## Sources
- Imperial War Museums: https://www.iwm.org.uk/collections/item/object/30035946, …/30034544
- Australian War Memorial: https://www.awm.gov.au/collection/C1262244, C236768, C1006959, C375022, C1081085, C302032, C222193, REL32728
- Deutsches Historisches Museum (via Deutsche Digitale Bibliothek): W 69/4, W 93/23, W 72/16, 1989/1505.1
- Royal Museums Greenwich: https://www.rmg.co.uk/collections/objects/rmgc-object-221950
- Royal Armouries: https://royalarmouries.org/objects-and-stories/up-close-online-exhibition/mg42-machine-gun
- US Navy NHHC: https://www.history.navy.mil/our-collections/artifacts/arms-and-ordnance/small-arms/automatic-weapons/german-mg34-machine-gun.html
- museum-digital: Berlin-Karlshorst objects 82394, 73196, 73199, 81886, 73198, 77492, 77963; Museum Platkow 2002950;
  Einrichmuseum 3128458; Seelower Höhen 28531; Reichenbach 2412645; Historisches Museum der Pfalz 62733
