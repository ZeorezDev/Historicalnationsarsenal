"""Historical data for every Soviet ground vehicle in the hna_su pack, and the builder that turns it plus the
`layout` block of the Blockbench model spec (vehicles/specs_su/<id>.json) into a VEHICLE definition.

Each vehicles/defs_su/su_<id>.py is a two-line stub that calls make("<id>"), so a seat, wheel or door can never sit
somewhere the model does not have one: positions come from the spec the model was built from.
Figures are rounded period data from the cited secondary sources.
"""
import json, math, pathlib
from urllib.parse import quote
from common_su import (PACK, wheels, single_wheels, seat, crate, barrel, engine, door, body, steering, headlights,
                       taillights, brakelights, exhaust_smoke, vehicle_sounds, ref, hitch)
from parts_su import ALL_ENGINES, ALL_WHEELS

SPECS = pathlib.Path(__file__).resolve().parent.parent / "specs_su"


def wiki(title, lang="en"):
    return f"https://{lang}.wikipedia.org/wiki/{quote(title.replace(' ', '_'), safe='_()-.,')}"


def W(title, note, lang="en"):
    return ref(title, f"Wikipedia ({lang})", wiki(title, lang), note + " (secondary source)")


PRE, WAR, POST = "prewar", "wartime", "postwar"
CIV, MIL, IND = "civilian", "military", "industrial"

# id: name(en,tr), historical name, desc(en,tr), introduced, periods, note, sector, subtab, role, engine,
#     mass kg, fuel litres, axle ratio, drive, horn, refs, extras
F = {}


def add(id_, name, hist, desc, intro, periods, note, sector, subtab, role, eng, mass, fuel, axle, drive="rwd",
        horn="horn_car", refs=(), **kw):
    F[id_] = dict(name=name, hist=hist, desc=desc, intro=intro, periods=periods, note=note, sector=sector,
                  subtab=subtab, role=role, engine=eng, mass=mass, fuel=fuel, axle=axle, drive=drive, horn=horn,
                  refs=list(refs), **kw)


# ---------------------------------------------------------------- passenger cars
add("su_gaz_a", ("GAZ-A phaeton", "GAZ-A faeton"), "GAZ-A",
    ("Gorky's first car, a licensed Ford Model A phaeton with a folding canvas hood. Seats four.",
     "Gorki'nin ilk otomobili; katlanır branda tavanlı, lisanslı Ford Model A faeton. Dört kişiliktir."),
    "1932", [PRE], "Built 1932-1936; many stayed in service with offices and the army into the war.",
    "TRANSPORT", CIV, "car", "su_engine_gaz_a", 1080, 40, 3.8,
    refs=[W("GAZ-A", "Ford Model A licence, 3.28 l 40 hp, 4-seat phaeton, about 1,080 kg, built 1932-1936")])
add("su_gaz_m1", ("GAZ-M1 'Emka'", "GAZ-M1 'Emka'"), "GAZ-M1",
    ("The standard Soviet four-door saloon of the late 1930s, used by officials, the army and the NKVD.",
     "1930'ların sonunun standart dört kapılı Sovyet sedanı; memurlar, ordu ve NKVD tarafından kullanıldı."),
    "1936", [PRE, WAR], "Built 1936-1942 at Gorky, about 63,000 made.", "TRANSPORT", CIV, "car", "su_engine_gaz_m",
    1370, 60, 4.0,
    refs=[W("GAZ-M1", "4.625 x 1.77 x 1.78 m, wheelbase 2.845 m, 3.28 l 50 hp, about 1,370 kg, built 1936-1942")])
add("su_gaz_m1_taxi", ("GAZ-M1 taxi", "GAZ-M1 taksi"), "GAZ-M1 (taxi livery)",
    ("GAZ-M1 saloon in Moscow taxi livery with the chequer band and roof lamp.",
     "Dama şeritli ve tavan lambalı Moskova taksi boyasında GAZ-M1 sedan."),
    "1936", [PRE], "City taxi fleets in Moscow and Leningrad ran the M1 before the war.", "TRANSPORT", CIV, "taxi",
    "su_engine_gaz_m", 1370, 60, 4.0,
    refs=[W("GAZ-M1", "taxi fleets used the M1 from 1936 (secondary source)")])
add("su_gaz_m1_nkvd", ("GAZ-M1 (NKVD)", "GAZ-M1 (NKVD)"), "GAZ-M1 (service car)",
    ("Black GAZ-M1 used as a state security and staff car.", "Devlet güvenliği ve kurmay aracı olarak kullanılan siyah GAZ-M1."),
    "1936", [PRE, WAR], "The black M1 became the image of the NKVD car of 1937-1938.", "MILITARY", MIL, "staff",
    "su_engine_gaz_m", 1370, 60, 4.0, refs=[W("GAZ-M1", "service and staff use by state bodies")])
add("su_gaz_11_73", ("GAZ-11-73", "GAZ-11-73"), "GAZ-11-73",
    ("Modernised Emka with the six-cylinder GAZ-11 engine and a new grille.",
     "Altı silindirli GAZ-11 motorlu ve yeni ızgaralı modernize Emka."),
    "1940", [PRE, WAR], "Built 1940-1948 in small numbers.", "TRANSPORT", CIV, "car", "su_engine_gaz_11", 1500, 60,
    4.1, refs=[W("GAZ-M1", "GAZ-11-73: six-cylinder 76 hp version, 1940-1948")])
add("su_gaz_61", ("GAZ-61-73", "GAZ-61-73"), "GAZ-61-73",
    ("Four-wheel-drive staff saloon on GAZ-11-73 body, used by front commanders including Zhukov and Konev.",
     "GAZ-11-73 gövdeli dört çeker kurmay sedanı; Jukov ve Konev gibi cephe komutanları kullandı."),
    "1941", [WAR], "Fewer than 200 built 1941-1945; prized for its ability off the road.", "MILITARY", MIL, "staff",
    "su_engine_gaz_11", 1580, 60, 5.1, drive="awd",
    refs=[W("GAZ-61", "4x4 saloon, 3.48 l 76 hp, about 1,580 kg, ground clearance 0.235 m, 1941-1945")])
add("su_gaz_m20", ("GAZ-M20 Pobeda", "GAZ-M20 Pobeda"), "GAZ-M20 Pobeda",
    ("The postwar 'Victory' saloon with an envelope body, the first Soviet car without running boards.",
     "Zarf gövdeli savaş sonrası 'Zafer' sedanı; basamaksız ilk Sovyet otomobili."),
    "1946", [POST], "Production began in June 1946.", "TRANSPORT", CIV, "car", "su_engine_gaz_m20", 1460, 55, 5.1,
    refs=[W("GAZ-M20 Pobeda", "4.665 x 1.695 x 1.64 m, wheelbase 2.70 m, 2.12 l 50 hp, about 1,460 kg")])
add("su_gaz_m20_taxi", ("GAZ-M20 Pobeda taxi", "GAZ-M20 Pobeda taksi"), "GAZ-M20 Pobeda (taxi livery)",
    ("Pobeda in taxi livery with the chequer band.", "Dama şeritli taksi boyasında Pobeda."),
    "1946", [POST], "Taxi parks took Pobedas from 1946.", "TRANSPORT", CIV, "taxi", "su_engine_gaz_m20", 1460, 55, 5.1,
    refs=[W("GAZ-M20 Pobeda", "used as a taxi from 1946")])
add("su_kim_10", ("KIM-10-50", "KIM-10-50"), "KIM-10-50",
    ("The first Soviet small car, a two-door saloon built just before the war.",
     "Savaştan hemen önce üretilen, iki kapılı ilk Sovyet küçük otomobili."),
    "1940", [PRE], "About 500 built 1940-1941 before the plant turned to war work.", "TRANSPORT", CIV, "car",
    "su_engine_kim_i4", 840, 31, 5.0,
    refs=[W("KIM-10", "3.96 x 1.43 x 1.65 m, wheelbase 2.385 m, 1.17 l 30 hp, about 840 kg")])
add("su_moskvich_400", ("Moskvich-400", "Moskvich-400"), "Moskvich-400-420",
    ("Postwar four-door small car built at the MZMA plant.", "MZMA fabrikasında yapılan savaş sonrası dört kapılı küçük otomobil."),
    "1946", [POST], "Production began in December 1946.", "TRANSPORT", CIV, "car", "su_engine_kim_i4", 855, 31, 5.14,
    refs=[W("Moskvitch 400", "3.855 x 1.40 x 1.55 m, wheelbase 2.34 m, 1.07 l 23 hp, about 855 kg")])
add("su_zis_101", ("ZIS-101", "ZIS-101"), "ZIS-101",
    ("Seven-seat state limousine with a straight-eight engine, built for the Soviet leadership.",
     "Sovyet yönetimi için yapılan, sıralı sekiz silindirli yedi kişilik devlet limuzini."),
    "1936", [PRE], "About 8,750 built 1936-1941.", "TRANSPORT", CIV, "state", "su_engine_zis_i8", 2550, 80, 4.6,
    horn="horn_truck",
    refs=[W("ZIS-101", "5.75 x 1.89 x 1.87 m, wheelbase 3.605 m, 6.06 l 90-110 hp, about 2,550 kg, 1936-1941")])
add("su_zis_110", ("ZIS-110", "ZIS-110"), "ZIS-110",
    ("Postwar flagship limousine of the Soviet government.", "Sovyet hükümetinin savaş sonrası amiral limuzini."),
    "1945", [POST], "Production began in 1945.", "TRANSPORT", CIV, "state", "su_engine_zis_i8", 2575, 80, 4.45,
    horn="horn_truck",
    refs=[W("ZIS-110", "6.00 x 1.96 x 1.73 m, wheelbase 3.76 m, 6.0 l 140 hp, about 2,575 kg")])

# ---------------------------------------------------------------- trucks and special bodies
TR = "horn_truck"
add("su_gaz_aa", ("GAZ-AA", "GAZ-AA"), "GAZ-AA 'Polutorka'",
    ("The 1.5-ton 'Polutorka', the most numerous Soviet truck of the period. Wooden bed, two seats in the cab.",
     "Dönemin en çok üretilen Sovyet kamyonu, 1,5 tonluk 'Polutorka'. Ahşap kasa, kabinde iki koltuk."),
    "1932", [PRE, WAR, POST], "Built 1932-1950; about 985,000 GAZ-AA and GAZ-MM made.", "MILITARY", MIL, "cargo",
    "su_engine_gaz_a", 1810, 40, 6.6, horn=TR,
    refs=[W("GAZ-AA", "5.335 x 2.03 x 1.97 m, wheelbase 3.44 m, 40-50 hp, payload 1.5 t, 1932-1950")])
add("su_gaz_mm", ("GAZ-MM-V (wartime)", "GAZ-MM-V (savaş tipi)"), "GAZ-MM-V",
    ("The 1942 simplified GAZ-MM: one headlight, wooden cab with canvas doors, flat mudguards.",
     "1942'nin sadeleştirilmiş GAZ-MM'i: tek far, branda kapılı ahşap kabin, düz çamurluklar."),
    "1942", [WAR], "Wartime shortages removed the bumper, one headlight and the steel cab.", "MILITARY", MIL, "cargo",
    "su_engine_gaz_m", 1750, 40, 6.6, horn=TR,
    refs=[W("GAZ-AA", "GAZ-MM-V simplified wartime version from 1942")])
add("su_gaz_aaa", ("GAZ-AAA", "GAZ-AAA"), "GAZ-AAA",
    ("Three-axle 6x4 version of the GAZ-AA, used as a troop carrier and gun tractor.",
     "GAZ-AA'nın üç akslı 6x4 sürümü; asker taşıyıcı ve top çekici olarak kullanıldı."),
    "1934", [PRE, WAR], "Built 1934-1943, about 37,000 made.", "MILITARY", MIL, "troops", "su_engine_gaz_a", 2475,
    80, 6.6, horn=TR, refs=[W("GAZ-AAA", "6x4, 5.335 m, payload 2 t off road, built 1934-1943")])
add("su_gaz_55", ("GAZ-55 ambulance", "GAZ-55 ambulans"), "GAZ-55",
    ("Ambulance on the GAZ-AA chassis with four stretchers. Its medical cabinet treats wounded riders.",
     "GAZ-AA şasisinde dört sedyeli ambulans. Sıhhiye dolabı yaralı yolcuları tedavi eder."),
    "1938", [PRE, WAR, POST], "Built 1938-1950 as the standard Red Army ambulance.", "MILITARY", MIL, "ambulance",
    "su_engine_gaz_m", 2200, 40, 6.6, horn=TR, siren="siren",
    refs=[W("GAZ-55", "ambulance on GAZ-AA, 4 stretchers or 10 seated, built 1938-1950")])
add("su_gaz_aaa_prm", ("PRM type A workshop (GAZ-AAA)", "PRM A tipi atölye (GAZ-AAA)"), "PRM type A on GAZ-AAA",
    ("Mobile repair workshop van. With iron and tools in its locker it repairs damaged vehicles nearby.",
     "Seyyar tamir atölyesi. Dolabında demir ve alet varken yakındaki hasarlı araçları onarır."),
    "1936", [PRE, WAR], "Workshop bodies on the GAZ-AAA served tank and motor units.", "MILITARY", MIL, "repair",
    "su_engine_gaz_a", 3100, 80, 6.6, horn=TR,
    refs=[W("GAZ-AAA", "workshop and radio bodies on GAZ-AAA chassis")])
add("su_gaz_51", ("GAZ-51", "GAZ-51"), "GAZ-51",
    ("Postwar 2.5-ton truck with a six-cylinder engine and an all-steel cab.",
     "Altı silindirli motorlu ve tamamen çelik kabinli savaş sonrası 2,5 tonluk kamyon."),
    "1946", [POST], "Series production from 1946; built until 1975.", "TRANSPORT", IND, "cargo", "su_engine_gaz_11",
    2710, 90, 6.67, horn=TR,
    refs=[W("GAZ-51", "5.715 x 2.28 x 2.13 m, wheelbase 3.30 m, 3.48 l 70 hp, payload 2.5 t")])
add("su_gaz_63", ("GAZ-63", "GAZ-63"), "GAZ-63",
    ("Four-wheel-drive two-ton army truck derived from the GAZ-51, with single tyres all round.",
     "GAZ-51'den türetilmiş, tüm tekerlekleri tekli dört çeker iki tonluk ordu kamyonu."),
    "1948", [POST], "Built from 1948.", "MILITARY", MIL, "troops", "su_engine_gaz_11", 3200, 195, 7.6, drive="awd",
    horn=TR, refs=[W("GAZ-63", "4x4, 5.525 x 2.20 x 2.245 m, wheelbase 3.30 m, 70 hp, payload 2 t")])
add("su_zis_5", ("ZIS-5", "ZIS-5"), "ZIS-5 'Zakhar'",
    ("The three-ton workhorse of the Red Army and of Soviet industry.", "Kızıl Ordu'nun ve Sovyet sanayisinin üç tonluk iş beygiri."),
    "1933", [PRE, WAR, POST], "Built 1933-1948; the ZIS-5V of 1942 had a wooden cab.", "MILITARY", MIL, "cargo",
    "su_engine_zis_5", 3100, 60, 6.41, horn=TR,
    refs=[W("ZIS-5", "6.06 x 2.235 x 2.16 m, wheelbase 3.81 m, 5.55 l 73 hp, payload 3 t")])
add("su_zis_6", ("ZIS-6", "ZIS-6"), "ZIS-6",
    ("6x4 four-ton truck, also the chassis of the BM-13 Katyusha.", "6x4 dört tonluk kamyon; BM-13 Katyuşa'nın da şasisi."),
    "1933", [PRE, WAR], "About 21,000 built 1933-1941.", "MILITARY", MIL, "cargo", "su_engine_zis_5", 4230, 105,
    7.0, horn=TR, refs=[W("ZIS-6", "6x4, 6.60 x 2.235 x 2.16 m, payload 4 t on road, 1933-1941")])
add("su_zis_6_bz35", ("BZ-35 fuel tanker (ZIS-6)", "BZ-35 akaryakıt tankeri (ZIS-6)"), "BZ-35 on ZIS-6",
    ("Fuel tanker. Its cistern refuels vehicles parked beside it.", "Akaryakıt tankeri. Sarnıcı yanında duran araçlara yakıt verir."),
    "1936", [PRE, WAR], "BZ-35 cisterns of about 3.5 m3 on ZIS-6 chassis.", "MILITARY", MIL, "fuel",
    "su_engine_zis_5", 4900, 105, 7.0, horn=TR, refs=[W("ZIS-6", "tanker bodies on ZIS-6 chassis")])
add("su_zis_5_pmz2", ("PMZ-2 fire engine", "PMZ-2 itfaiye aracı"), "PMZ-2 on ZIS-11",
    ("Fire engine with a centrifugal pump, hose reels and a water tank, built on the ZIS-5 family chassis.",
     "ZIS-5 ailesi şasisinde santrifüj pompalı, hortum makaralı ve su tanklı itfaiye aracı."),
    "1934", [PRE, WAR, POST], "PMZ-2 bodies were mounted on ZIS-11 and ZIS-5 chassis.", "TRANSPORT", IND, "fire",
    "su_engine_zis_5", 4200, 60, 6.41, horn=TR, siren="siren",
    refs=[W("ZIS-5", "ZIS-11 fire engine chassis")])
add("su_yag_6", ("YaG-6", "YaG-6"), "YaG-6",
    ("Five-ton heavy truck from Yaroslavl.", "Yaroslavl yapımı beş tonluk ağır kamyon."),
    "1936", [PRE, WAR], "About 8,000 built 1936-1942.", "TRANSPORT", IND, "cargo", "su_engine_zis_5", 4800, 120, 8.3,
    horn=TR, refs=[W("ЯГ-6", "6.50 x 2.47 x 2.55 m, wheelbase 4.20 m, 73 hp, payload 5 t, 1936-1942", lang="ru")])
add("su_yag_10", ("YaG-10", "YaG-10"), "YaG-10",
    ("6x4 eight-ton heavy truck, also used to carry anti-aircraft guns.",
     "6x4 sekiz tonluk ağır kamyon; uçaksavar topu taşımak için de kullanıldı."),
    "1932", [PRE], "About 330 built 1932-1940.", "MILITARY", MIL, "cargo", "su_engine_hercules_jxd", 6600, 150, 8.6,
    horn=TR, refs=[W("YaG-10", "6x4, payload 8 t on road, Hercules-YXC 93 hp, 1932-1940")])
add("su_zis_150", ("ZIS-150", "ZIS-150"), "ZIS-150",
    ("Postwar four-ton truck that replaced the ZIS-5.", "ZIS-5'in yerini alan savaş sonrası dört tonluk kamyon."),
    "1947", [POST], "Built from 1947.", "TRANSPORT", IND, "cargo", "su_engine_zis_120", 3900, 150, 7.63, horn=TR,
    refs=[W("ZIS-150", "6.72 x 2.385 x 2.18 m, wheelbase 4.00 m, 5.55 l 90 hp, payload 4 t")])
add("su_zis_151", ("ZIS-151", "ZIS-151"), "ZIS-151",
    ("6x6 army truck based on the wartime Studebaker experience.", "Savaş yıllarındaki Studebaker deneyimine dayanan 6x6 ordu kamyonu."),
    "1948", [POST], "Built from 1948.", "MILITARY", MIL, "troops", "su_engine_zis_120", 5580, 300, 6.67, drive="awd",
    horn=TR, refs=[W("ZIS-151", "6x6, 6.93 x 2.32 x 2.74 m, 92 hp, payload 4.5 t on road")])
add("su_studebaker_us6", ("Studebaker US6 (Lend-Lease)", "Studebaker US6 (Ödünç Verme)"), "Studebaker US6 U3",
    ("American 6x6 truck supplied under Lend-Lease, the favourite truck of the Red Army and the BM-13 carrier.",
     "Ödünç Verme ile gelen Amerikan 6x6 kamyon; Kızıl Ordu'nun gözdesi ve BM-13 taşıyıcısı."),
    "1942", [WAR, POST], "Over 150,000 delivered to the USSR 1942-1945. Imported: no domestic licence.", "MILITARY",
    MIL, "troops", "su_engine_hercules_jxd", 4500, 150, 6.6, drive="awd", horn=TR, imported=True,
    origin_country="united_states",
    refs=[W("Studebaker US6 2½-ton 6×6 truck", "6.19 x 2.235 x 2.21 m, Hercules JXD 87 hp, Lend-Lease to the USSR")])

# ---------------------------------------------------------------- buses
add("su_gaz_03_30", ("GAZ-03-30 bus", "GAZ-03-30 otobüsü"), "GAZ-03-30",
    ("Seventeen-seat bus on the GAZ-AA chassis, used in towns and as an army staff bus.",
     "GAZ-AA şasisinde 17 kişilik otobüs; kasabalarda ve ordu kurmay otobüsü olarak kullanıldı."),
    "1933", [PRE, WAR, POST], "Built 1933-1950.", "TRANSPORT", CIV, "bus", "su_engine_gaz_a", 2600, 40, 6.6, horn=TR,
    refs=[W("ГАЗ-03-30", "17 seats, GAZ-AA chassis, built 1933-1950", lang="ru")])
add("su_zis_8", ("ZIS-8 bus", "ZIS-8 otobüsü"), "ZIS-8",
    ("City bus on a lengthened ZIS-5 chassis.", "Uzatılmış ZIS-5 şasisinde şehir otobüsü."), "1934", [PRE],
    "Built 1934-1938.", "TRANSPORT", CIV, "bus", "su_engine_zis_5", 3800, 60, 6.41, horn=TR,
    refs=[W("ЗИС-8", "21 seats, ZIS-5 chassis lengthened, 1934-1938", lang="ru")])
add("su_zis_16", ("ZIS-16 bus", "ZIS-16 otobüsü"), "ZIS-16",
    ("Streamlined city bus of the late 1930s.", "1930'ların sonunun aerodinamik şehir otobüsü."), "1938", [PRE],
    "Built 1938-1941; many were converted to ambulances in 1941.", "TRANSPORT", CIV, "bus", "su_engine_zis_5",
    5000, 60, 6.41, horn=TR, refs=[W("ЗИС-16", "26 seats, 8.525 m, 1938-1941", lang="ru")])
add("su_zis_154", ("ZIS-154 bus", "ZIS-154 otobüsü"), "ZIS-154",
    ("Postwar forward-control diesel-electric city bus with an aluminium body.",
     "Alüminyum gövdeli, önden kumandalı savaş sonrası dizel-elektrik şehir otobüsü."),
    "1947", [POST], "Built 1947-1950.", "TRANSPORT", CIV, "bus", "su_engine_yaaz_204d", 6900, 150, 6.0, horn=TR,
    diesel=True, refs=[W("ЗИС-154", "9.50 m, 34 seats, diesel-electric, 1947-1950", lang="ru")])
add("su_zis_155", ("ZIS-155 bus", "ZIS-155 otobüsü"), "ZIS-155",
    ("Forward-control city bus on ZIS-150 components.", "ZIS-150 parçalarıyla yapılmış önden kumandalı şehir otobüsü."),
    "1949", [POST], "Built from 1949.", "TRANSPORT", CIV, "bus", "su_engine_zis_120", 6700, 150, 7.63, horn=TR,
    refs=[W("ZIS-155", "8.26 m, 28 seats, 95 hp, from 1949")])

# ---------------------------------------------------------------- light 4x4
add("su_gaz_64", ("GAZ-64", "GAZ-64"), "GAZ-64",
    ("The first Soviet light four-wheel-drive car, with a narrow track.", "Dar izli ilk Sovyet hafif dört çeker aracı."),
    "1941", [WAR], "About 670 built 1941-1943.", "MILITARY", MIL, "staff", "su_engine_gaz_m", 1200, 50, 5.1,
    drive="awd", refs=[W("GAZ-64", "3.36 x 1.53 x 1.69 m, wheelbase 2.10 m, track 1.25 m, 50 hp, 1941-1943")])
add("su_gaz_67", ("GAZ-67", "GAZ-67"), "GAZ-67",
    ("Wide-track development of the GAZ-64.", "GAZ-64'ün geniş izli geliştirmesi."), "1943", [WAR],
    "Built 1943-1944.", "MILITARY", MIL, "staff", "su_engine_gaz_m", 1220, 50, 5.1, drive="awd",
    refs=[W("GAZ-67", "3.35 x 1.685 x 1.70 m, track 1.446 m, 54 hp")])
add("su_gaz_67b", ("GAZ-67B", "GAZ-67B"), "GAZ-67B",
    ("Strengthened GAZ-67 with a canvas top, built through the end of the war and after.",
     "Branda tavanlı, güçlendirilmiş GAZ-67; savaşın sonuna ve sonrasına kadar üretildi."),
    "1944", [WAR, POST], "About 92,800 GAZ-67 and 67B built 1943-1953.", "MILITARY", MIL, "staff", "su_engine_gaz_m",
    1320, 50, 5.1, drive="awd", refs=[W("GAZ-67", "GAZ-67B from 1944, 3.345 x 1.685 x 1.70 m, about 1,320 kg")])

# ---------------------------------------------------------------- tractors
AG = "horn_truck"
add("su_stz_1", ("STZ-1 tractor", "STZ-1 traktörü"), "STZ-1 (STZ 15/30)",
    ("Wheeled kerosene tractor of the Stalingrad Tractor Plant. Its implement box holds seeds and tools.",
     "Stalingrad Traktör Fabrikası'nın tekerlekli gazyağı traktörü. Alet sandığı tohum ve alet taşır."),
    "1930", [PRE], "About 390,000 built 1930-1937.", "TRANSPORT", IND, "agri", "su_engine_tractor_kero", 3000, 140,
    26.0, horn=AG, refs=[W("СХТЗ 15/30", "International 15-30 pattern, 30 hp, about 3 t", lang="ru")])
add("su_universal", ("Universal U-2 tractor", "Universal U-2 traktörü"), "Universal U-2",
    ("Row-crop tricycle tractor from the Krasny Putilovets plant.", "Krasny Putilovets fabrikasının üç tekerlekli sıra arası traktörü."),
    "1934", [PRE, WAR], "Built 1934-1940 in Leningrad and until 1955 at Vladimir.", "TRANSPORT", IND, "agri",
    "su_engine_tractor_kero", 2150, 90, 26.0, horn=AG,
    refs=[W("Универсал (трактор)", "Farmall pattern, 22 hp, row-crop tricycle", lang="ru")])
add("su_kommunar", ("Kommunar crawler tractor", "Kommunar paletli traktör"), "Kommunar",
    ("Heavy crawler from Kharkov, used to tow artillery and logs.", "Harkov'un ağır paletlisi; top ve kütük çekmek için kullanıldı."),
    "1924", [PRE], "Built 1924-1931; many towed guns into the late 1930s.", "MILITARY", IND, "tractor",
    "su_engine_tractor_kero", 9600, 250, 18.0, horn=AG,
    refs=[W("Коммунар (трактор)", "Hanomag WD Z25 pattern, 90 hp, about 9.6 t", lang="ru")])
add("su_stz_3", ("STZ-3 crawler tractor", "STZ-3 paletli traktör"), "STZ-3 (STZ-NATI)",
    ("Light crawler tractor of the Stalingrad plant, used on farms and as an artillery tractor.",
     "Stalingrad fabrikasının hafif paletli traktörü; tarlada ve top çekici olarak kullanıldı."),
    "1937", [PRE, WAR, POST], "Built 1937-1952.", "TRANSPORT", IND, "tractor", "su_engine_tractor_kero", 5300, 160,
    13.0, horn=AG, refs=[W("СТЗ-3", "3.69 x 1.86 x 2.21 m, 52 hp, about 5.3 t", lang="ru")])
add("su_s_60", ("S-60 Stalinets", "S-60 Stalinets"), "S-60 Stalinets",
    ("Heavy crawler of the Chelyabinsk plant for farm, construction and artillery work.",
     "Çelyabinsk fabrikasının tarım, inşaat ve topçuluk işleri için ağır paletlisi."),
    "1933", [PRE, WAR], "About 69,000 built 1933-1937.", "MILITARY", IND, "tractor", "su_engine_tractor_kero", 9500,
    250, 18.0, horn=AG, refs=[W("S-60 (tractor)", "Caterpillar Sixty pattern, 60 hp, about 9.5 t")])
add("su_s_65", ("S-65 Stalinets", "S-65 Stalinets"), "S-65 Stalinets",
    ("Diesel S-60 with a closed cab, the main heavy artillery tractor of 1941.",
     "Kapalı kabinli dizel S-60; 1941'in başlıca ağır top çekicisi."),
    "1937", [PRE, WAR], "About 37,600 built 1937-1941.", "MILITARY", MIL, "tractor", "su_engine_tractor_diesel",
    11200, 290, 18.0, horn=AG, diesel=True, refs=[W("Сталинец-65", "M-17 diesel 65 hp, about 11.2 t", lang="ru")])
add("su_dt_54", ("DT-54 crawler tractor", "DT-54 paletli traktör"), "DT-54",
    ("Postwar diesel crawler tractor with a closed cab.", "Kapalı kabinli savaş sonrası dizel paletli traktör."),
    "1949", [POST], "Built from 1949.", "TRANSPORT", IND, "tractor", "su_engine_tractor_diesel", 5400, 235, 13.0,
    horn=AG, diesel=True, refs=[W("ДТ-54", "3.66 x 1.865 x 2.30 m, D-54 diesel 54 hp, about 5.4 t", lang="ru")])

# ---------------------------------------------------------------- motorcycles
MO = "horn_moto"
for _id, _nm, _hist, _intro, _per, _note, _mass, _src in [
    ("su_pmz_a750", ("PMZ-A-750", "PMZ-A-750"), "PMZ-A-750", "1934", [PRE, WAR], "Built 1934-1939 at Podolsk.", 330,
     W("PMZ-A-750", "750 cc V-twin 15 hp, girder fork, 1934-1939")),
    ("su_tiz_am600", ("TIZ-AM-600", "TIZ-AM-600"), "TIZ-AM-600", "1931", [PRE, WAR], "Built 1931-1943 at Taganrog.", 320,
     W("ТИЗ-АМ-600", "600 cc single 16 hp, 1931-1943", lang="ru")),
    ("su_m72", ("M-72", "M-72"), "M-72", "1941", [WAR, POST], "Built from 1941 at Moscow and Irbit.", 350,
     W("М-72 (мотоцикл)", "750 cc flat twin 22 hp, shaft drive, BMW R71 pattern", lang="ru")),
]:
    _mil = _id == "su_m72"
    add(_id, _nm, _hist, (f"Soviet heavy motorcycle. Seats a rider and a pillion.",
                          f"Sovyet ağır motosikleti. Sürücü ve arka yolcu taşır."),
        _intro, _per, _note, "MILITARY" if _mil else "TRANSPORT", MIL if _mil else CIV, "motorcycle",
        "su_engine_moto_twin", _mass, 22, 4.6, horn=MO, refs=[_src])
    add(_id + "_sidecar", (_nm[0] + " with sidecar", "Sepetli " + _nm[1]), _hist + " with sidecar",
        ("Soviet heavy motorcycle with a sidecar on the right. Seats a rider, a pillion and one in the sidecar.",
         "Sağda sepetli Sovyet ağır motosikleti. Sürücü, arka yolcu ve sepette bir kişi taşır."),
        _intro, _per, _note + " Army machines were fitted with sidecars.", "MILITARY", MIL, "motorcycle",
        "su_engine_moto_twin", _mass + 120, 22, 5.0, horn=MO, refs=[_src])

WHEEL_OF = {
    "su_gaz_a": "su_wheel_gaz_a", "su_gaz_m1": "su_wheel_emka", "su_gaz_m1_taxi": "su_wheel_emka",
    "su_gaz_m1_nkvd": "su_wheel_emka", "su_gaz_11_73": "su_wheel_emka", "su_gaz_61": "su_wheel_gaz_offroad",
    "su_gaz_m20": "su_wheel_pobeda", "su_gaz_m20_taxi": "su_wheel_pobeda", "su_kim_10": "su_wheel_compact",
    "su_moskvich_400": "su_wheel_compact", "su_zis_101": "su_wheel_zis_limo", "su_zis_110": "su_wheel_zis_limo",
}
SIZE = {   # real overall length, width, height in metres where the model's box differs (mirrors, tilts)
    "su_gaz_a": (4.25, 1.71, 1.78), "su_gaz_m1": (4.625, 1.77, 1.78), "su_gaz_m1_taxi": (4.625, 1.77, 1.78),
    "su_gaz_m1_nkvd": (4.625, 1.77, 1.78), "su_gaz_11_73": (4.625, 1.77, 1.775), "su_gaz_61": (4.68, 1.77, 1.90),
    "su_gaz_m20": (4.665, 1.695, 1.64), "su_gaz_m20_taxi": (4.665, 1.695, 1.64), "su_kim_10": (3.96, 1.43, 1.65),
    "su_moskvich_400": (3.855, 1.40, 1.55), "su_zis_101": (5.75, 1.89, 1.87), "su_zis_110": (6.00, 1.96, 1.73),
    "su_gaz_aa": (5.335, 2.03, 1.97), "su_gaz_mm": (5.335, 2.03, 1.97), "su_gaz_aaa": (5.40, 2.04, 2.85),
    "su_gaz_55": (5.40, 2.04, 2.27), "su_gaz_aaa_prm": (5.50, 2.10, 2.40), "su_gaz_51": (5.715, 2.28, 2.13),
    "su_gaz_63": (5.525, 2.20, 2.245), "su_zis_5": (6.06, 2.235, 2.16), "su_zis_6": (6.60, 2.235, 2.16),
    "su_zis_6_bz35": (6.60, 2.235, 2.30), "su_zis_5_pmz2": (6.40, 2.25, 2.55), "su_yag_6": (6.50, 2.47, 2.55),
    "su_yag_10": (7.00, 2.47, 2.55), "su_zis_150": (6.72, 2.385, 2.18), "su_zis_151": (6.93, 2.32, 2.74),
    "su_studebaker_us6": (6.19, 2.235, 2.21), "su_gaz_03_30": (5.30, 2.10, 2.53), "su_zis_8": (7.37, 2.30, 2.75),
    "su_zis_16": (8.525, 2.40, 2.80), "su_zis_154": (9.50, 2.50, 2.94), "su_zis_155": (8.26, 2.50, 2.94),
    "su_gaz_64": (3.36, 1.53, 1.69), "su_gaz_67": (3.35, 1.69, 1.70), "su_gaz_67b": (3.345, 1.685, 1.70),
    "su_stz_1": (3.40, 1.85, 1.75), "su_universal": (3.15, 1.90, 1.86), "su_kommunar": (4.60, 2.00, 2.50),
    "su_stz_3": (3.69, 1.86, 2.21), "su_s_60": (4.07, 2.42, 2.72), "su_s_65": (4.09, 2.42, 2.72),
    "su_dt_54": (3.66, 1.865, 2.30), "su_pmz_a750": (2.18, 0.82, 1.00), "su_pmz_a750_sidecar": (2.40, 1.60, 1.00),
    "su_tiz_am600": (2.23, 0.82, 1.04), "su_tiz_am600_sidecar": (2.40, 1.62, 1.04), "su_m72": (2.13, 0.815, 0.98),
    "su_m72_sidecar": (2.42, 1.615, 1.10),
}


def _wheel_slots(L, wheel_default):
    out = []
    for w in L["wheels"]:
        wid = w.get("part") or (L.get("wheel_rear") if w.get("rear") else L.get("wheel_front") if "wheel_front" in L
                                else None) or wheel_default
        h = ALL_WHEELS[wid]["ground"]["height"]
        s = single_wheels([(w["pos"][0], w["pos"][1], w["pos"][2], w["steer"], w["mirror"])], wid,
                          round(h * 0.9, 3), round(h * 1.1, 3))[0]
        out.append((s, wid))
    return out


def make(id_):
    d = F[id_]
    spec = json.loads((SPECS / f"{id_}.json").read_text(encoding="utf-8"))
    L = spec["layout"]
    kind = L["kind"]
    wdef = WHEEL_OF.get(id_) or L.get("wheel")
    slots = _wheel_slots(L, wdef)
    parts = [s for s, _ in slots]
    wheel_ids = sorted({w for _, w in slots})
    parts.append(engine(L["engine"], d["engine"]))
    for i, s in enumerate(L["seats"]):
        parts.append(seat(s["pos"], s.get("controller", False), s.get("dismount"), compact=s.get("compact", False)))
    for c in L["crates"]:
        parts.append(crate(c["pos"], c["part"]))
    for c in L["barrels"]:
        parts.append(barrel(c["pos"], c["part"]))

    awd = d["drive"] == "awd" or kind == "crawler"
    mot = {"isRearWheelDrive": True, "axleRatio": d["axle"], "emptyMass": d["mass"],
           "fuelCapacity": d["fuel"] * 1000, "defaultFuelQty": 0, "hasHeadlights": True, "hasRunningLights": True,
           "brakingFactor": 1.0}
    if awd:
        mot["isFrontWheelDrive"] = True
    if kind == "crawler":
        mot["hasPermanentSkidSteer"] = True
        mot["brakingFactor"] = 1.3
    if kind in ("jeep", "motorcycle", "wheeled_tractor") or (kind == "crawler" and not L["doors"]) \
            or id_ == "su_gaz_a" or id_ == "su_zis_5_pmz2":
        mot["hasOpenTop"] = True
    if d["role"] in ("bus",):
        mot["hasRunningLights"] = True

    anim = []
    st = L["steering"]
    if "levers" in st:
        # crawler steering clutch levers swing back with the rudder input
        for obj, pivot in st["levers"]:
            sgn = 1 if obj.endswith("l") else -1
            anim.append({"objectName": obj, "animations": [{"animationType": "rotation", "variable": "rudder",
                                                            "centerPoint": [round(v, 4) for v in pivot],
                                                            "axis": [-0.6 * sgn, 0, 0], "clampMin": -30 if sgn > 0 else 0,
                                                            "clampMax": 0 if sgn > 0 else 30}]})
    elif "axis" in st:      # motorcycle: the fork turns about the raked steering axis, as on the BMW R 75
        anim.append(steering(st["center"], [-v for v in st["axis"]]))    # right rudder turns the fork to the right, like its wheel
        anim.append({"objectName": "&headlight_c", "applyAfter": "$steering_wheel", "animations": []})
    else:
        # the wheel turns six times the road-wheel angle about its own face normal, pointing away from the driver
        t = math.radians(st["tilt"])
        ax = [0, -6 * math.cos(t), 6 * math.sin(t)] if st.get("axis_y") else [0, -6 * math.sin(t), 6 * math.cos(t)]
        anim.append(steering(st["center"], ax))
    for dr in L["doors"]:
        anim.append(door(dr["obj"], dr["hinge"], dr["sign"]))
    for sp in L.get("spinners", []):
        side = sp["side"]
        # every wheel turns at the speed of the track: its angle is the travelled distance over its own radius
        k = L["track_radius"] / sp["radius"]
        anim.append({"objectName": sp["obj"], "animations": [{"animationType": "rotation", "variable": f"hna_spin{side}",
                                                              "centerPoint": sp["center"], "axis": [round(k, 4), 0, 0]}]})
    if kind == "crawler":
        for side in ("l", "r"):
            anim.append({"objectName": f"$track_{side}", "animations": [
                {"animationType": "translation", "variable": f"hna_phase{side}", "axis": [0, 0, L["track_step"]]}]})
            anim.append({"objectName": f"$lower_{side}", "animations": [
                {"animationType": "translation", "variable": f"hna_phase{side}", "axis": [0, 0, -L["track_step"]]}]})

    hls = L["headlights"]
    lights = []
    for h in hls:
        lights += headlights(((h[0], h[1]),), h[2], h[3], beam=12.0 if kind == "motorcycle" else 15.0)
    spec_groups = {g["name"] for g in spec["groups"]}
    tails = [s for s in ("l", "r", "c", "s") if f"&taillight_{s}" in spec_groups]
    brakes = [s for s in ("l", "r", "c") if f"&brakelight_{s}" in spec_groups]
    lights += taillights(tails) + brakelights(brakes)

    diesel = d.get("diesel", False) or L.get("diesel", False) or ALL_ENGINES[d["engine"]]["engine"]["fuelType"] == "diesel"
    ex = L["exhaust"]
    vel = (0.0, 0.25, 0.0) if L.get("exhaust_up") else (0.0, -0.05, -0.25)
    rendering = {"animatedObjects": anim, "lightObjects": lights,
                 "particles": exhaust_smoke(ex, vel, diesel=diesel, scale=0.28 if diesel else 0.22),
                 "sounds": vehicle_sounds("diesel" if diesel else "gas", d["horn"], d.get("siren"))}
    mts = {"motorized": mot, "parts": parts, "collisionGroups": [body(L["body"])], "rendering": rendering}
    if "hitch" in L and kind != "motorcycle":
        mts["connectionGroups"] = [hitch(L["hitch"])]

    size = SIZE.get(id_, tuple(L["size"]))
    seats_n = len(L["seats"])
    health = {"car": 90, "jeep": 100, "bus": 140, "truck": 140, "wheeled_tractor": 160, "crawler": 220,
              "motorcycle": 45}[kind]
    if d["sector"] == "MILITARY" and kind == "truck":
        health = 150
    v = {
        "id": id_, "kind": "vehicles", "name": d["name"], "historical_name": d["hist"], "desc": d["desc"],
        "introduced": d["intro"], "periods": d["periods"], "note": d["note"], "sector": d["sector"],
        "subtab": d["subtab"], "role": d["role"], "size": size, "seats": seats_n, "refs": d["refs"], "mts": mts,
        "health": health,
    }
    if d.get("imported"):
        v["imported"] = True
        v["origin_country"] = d["origin_country"]
    engines = {d["engine"]: ALL_ENGINES[d["engine"]]}
    wheels_ = {w: ALL_WHEELS[w] for w in wheel_ids}
    return v, engines, wheels_
