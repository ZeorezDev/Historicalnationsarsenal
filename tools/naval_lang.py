"""English and Turkish strings for the naval engine. python -I tools/naval_lang.py (idempotent)."""
import json
from pathlib import Path
L = Path(__file__).resolve().parent.parent / 'src/main/resources/assets/historical_nations_arsenal/lang'
N = 'naval.historical_nations_arsenal.'
T = {
 'itemGroup.historical_nations_arsenal.naval': ('Arsenal: Naval', 'Cephanelik: Deniz'),
 'item.historical_nations_arsenal.vessel_kit': ('%s (launch kit)', '%s (denize indirme takımı)'),
 'entity.historical_nations_arsenal.naval_vessel': ('Vessel', 'Gemi'),
 'entity.historical_nations_arsenal.naval_shell': ('Naval shell', 'Deniz topu mermisi'),
 'vessel.historical_nations_arsenal.de_harbour_tug': ('Harbour tug (steam, 1930s)', 'Liman römorkörü (buharlı, 1930\'lar)'),
 'vessel.historical_nations_arsenal.de_z1_1934': ('Type 1934 destroyer (Z1 Leberecht Maass)', 'Tip 1934 muhrip (Z1 Leberecht Maass)'),
 N+'anchor_down': ('Anchor dropped', 'Demir atıldı'), N+'anchor_up': ('Anchor weighed', 'Demir alındı'),
 N+'not_authorized': ('You are not authorised to operate this vessel', 'Bu gemiyi kullanma yetkiniz yok'),
 N+'helm_taken': ('Someone is already at the helm', 'Dümende zaten biri var'),
 N+'helm_help': ('At the helm: W/S engine telegraph, A/D rudder, X anchor, H horn, sneak to leave.',
                 'Dümendesiniz: W/S makine telgrafı, A/D dümen, X demir, H düdük, ayrılmak için eğilin.'),
 N+'gun_taken': ('Someone is already manning this gun mount', 'Bu top mevkiinde zaten biri var'),
 N+'gun_help': ('At the gun mount: look to lay turret and elevation, attack (left-click) to fire, sneak to leave.',
                'Top mevkiindesiniz: tareti ve yükselişi yönlendirmek için bakın, ateşlemek için sol tıklayın, ayrılmak için eğilin.'),
 N+'cargo': ('%s: cargo hold', '%s: ambar'),
 N+'fuel_status': ('Bunkers %s%% full (coal, charcoal, coal blocks, blaze rods or lava)', 'Yakıt deposu %%%s dolu (kömür, odun kömürü, kömür bloğu, alaz çubuğu veya lav)'),
 N+'hull_status': ('Hull condition %s%% (repair with iron ingots while stopped)', 'Gövde durumu %%%s (dururken demir külçeyle onarın)'),
 N+'repair_moving': ('Stop the vessel before repairing', 'Onarmadan önce gemiyi durdurun'),
 N+'status': ('%s · owner %s · hull %s%% · fuel %s%% · %s kn · %s', '%s · sahibi %s · gövde %%%s · yakıt %%%s · %s knot · %s'),
 N+'launched': ('%s launched', '%s denize indirildi'),
 N+'launch.no_water': ('Aim at open water to launch', 'Denize indirmek için açık suya nişan alın'),
 N+'launch.unloaded': ('Part of the hull would be in an unloaded area', 'Gövdenin bir kısmı yüklenmemiş bir alanda kalıyor'),
 N+'launch.too_shallow': ('Too shallow for this hull', 'Bu gövde için su çok sığ'),
 N+'launch.obstructed': ('Something solid is in the way', 'Yolda katı bir engel var'),
 N+'launch.vessel': ('Another vessel is in the way', 'Yolda başka bir gemi var'),
 N+'launch.entity': ('Someone is standing where the hull would be', 'Gövdenin geleceği yerde biri duruyor'),
 N+'launch.need_shipyard': ('Vessels are launched from an authorised shipyard', 'Gemiler yetkili bir tersaneden denize indirilir'),
 N+'kit_size': ('Length %s · beam %s · draught %s blocks', 'Boy %s · en %s · su çekimi %s blok'),
 N+'kit_year': ('In service from %s', '%s yılından itibaren hizmette'),
 N+'kit_use': ('Creative: open water · Survival: sneak-use on yard barrel', 'Yaratıcı: açık su · Hayatta kalma: eğilerek tersane variline tıklayın'),
 N+'category.civilian': ('Civilian vessel', 'Sivil gemi'), N+'category.military': ('Naval vessel', 'Savaş gemisi'),
 N+'category.submarine': ('Submarine', 'Denizaltı'),
 N+'station.helm': ('%s: take the helm', '%s: dümene geç'), N+'station.ladder': ('%s: climb', '%s: tırman'),
 N+'station.cargo': ('%s: open cargo hold', '%s: ambarı aç'), N+'station.fuel': ('%s: bunker fuel', '%s: yakıt ikmali'),
 N+'station.anchor': ('%s: anchor windlass', '%s: demir ırgatı'), N+'station.repair': ('%s: engine room repairs', '%s: makine dairesi onarımı'),
 N+'station.info': ('%s: vessel information', '%s: gemi bilgisi'), N+'station.seat': ('%s: take position', '%s: göreve geç'),
 N+'station.gun': ('%s: man gun mount', '%s: top mevkiine geç'),
 N+'gun.heavy': ('Heavy battery', 'Ağır batarya'), N+'gun.medium': ('Medium battery', 'Orta batarya'),
 N+'gun.secondary': ('Naval gun', 'Deniz topu'), N+'gun.light': ('Light AA mount', 'Hafif uçaksavar'),
 N+'hud.gun_mount': ('Mount #%s (%s×) · %s', 'Taret #%s (%s×) · %s'),
 N+'hud.gun_bearing': ('Brg %s', 'Kerteriz %s'), N+'hud.gun_elev': ('Elev %s', 'Yükseliş %s'),
 N+'hud.gun_ready': ('READY TO FIRE', 'ATEŞE HAZIR'), N+'hud.gun_reload': ('Reloading %s s', 'Dolduruluyor %s sn'),
 N+'hud.gun_keys': ('Mouse lay mount · Left-click fire · Sneak leave', 'Fare nişan · Sol tık ateş · Eğil ayrıl'),
 N+'hud.speed': ('Speed %s kn', 'Hız %s knot'), N+'hud.rudder': ('Rudder', 'Dümen'), N+'hud.fuel': ('Fuel %s%%', 'Yakıt %%%s'),
 N+'hud.hull': ('Hull %s%%', 'Gövde %%%s'), N+'hud.sinking': ('SINKING', 'BATIYOR'), N+'hud.aground': ('Aground', 'Karaya oturdu'),
 N+'hud.anchored': ('At anchor', 'Demirli'), N+'hud.docked': ('Alongside', 'Rıhtımda'), N+'hud.underway': ('Under way', 'Seyirde'),
 N+'hud.depth': ('Depth %s / %s', 'Derinlik %s / %s'), N+'hud.oxygen': ('Air %s%%', 'Hava %%%s'), N+'hud.crew': ('Stations manned: %s', 'Dolu mevki: %s'),
 N+'hud.passenger': ('Passenger · sneak to leave', 'Yolcu · ayrılmak için eğilin'),
 N+'hud.manifest': ('Hold %s/%s · passengers %s/%s', 'Ambar %s/%s · yolcu %s/%s'),
 N+'hud.keys': ('W/S telegraph · A/D rudder · X anchor · H horn', 'W/S telgraf · A/D dümen · X demir · H düdük'),
 N+'telegraph.full_astern': ('Full astern', 'Tam yol geri'), N+'telegraph.half_astern': ('Half astern', 'Yarım yol geri'),
 N+'telegraph.stop': ('Stop', 'Stop'), N+'telegraph.slow': ('Slow ahead', 'Ağır yol ileri'), N+'telegraph.half': ('Half ahead', 'Yarım yol ileri'),
 N+'telegraph.full': ('Full ahead', 'Tam yol ileri'), N+'telegraph.flank': ('Flank speed', 'Azami yol'),
 N+'cmd.refuelled': ('Vessel refuelled', 'Gemiye yakıt verildi'), N+'cmd.repaired': ('Vessel repaired', 'Gemi onarıldı'),
 N+'cmd.removed': ('Vessel removed; cargo dropped at the surface', 'Gemi kaldırıldı; yük su yüzeyine bırakıldı'),
 N+'cmd.occupied': ('Someone is still aboard at a station', 'Bir mevkide hâlâ biri var'),
 N+'cmd.none': ('No vessel nearby', 'Yakında gemi yok'), N+'cmd.list': ('%s vessels loaded in this dimension', 'Bu boyutta yüklü %s gemi'),
 'key.historical_nations_arsenal.naval_anchor': ('Vessel: anchor', 'Gemi: demir'),
 'key.historical_nations_arsenal.naval_horn': ('Vessel: horn', 'Gemi: düdük'),
 'key.historical_nations_arsenal.naval_dive': ('Submarine: dive', 'Denizaltı: dal'),
 'key.historical_nations_arsenal.naval_surface': ('Submarine: rise', 'Denizaltı: yüksel'),
}
for key,values in {
 'barrel': ('Sneak-use the kit on a registered shipyard barrel','Eğilerek takımı kayıtlı tersane varilinde kullanın'),
 'permission': ('Check factory rights, sector, licence, date, dock orientation and powered deployer', 'Fabrika yetkisi, sektör, lisans, dönem, rıhtım yönü ve çalışan konuşlandırıcıyı kontrol edin'),
 'crane': ('Build a nine-block quay and a crane with a hanging chain','Dokuz blokluk rıhtım ve zincirli vinç inşa edin'),
 'size': ('Slipway needs %s blocks across and %s along both sides','Kızak %s blok genişliğinde, iki yanda %s blok uzunluğunda olmalı'),
 'registered': ('Port registered to this factory','Liman bu fabrikaya kaydedildi'),
 'stock': ('Warehouse needs %s iron blocks and %s oak logs','Depoya %s demir bloğu ve %s meşe kütüğü koyun'),
 'progress': ('Shipbuilding %s%% · use again in %s s','Gemi inşası %%%s · %s sn sonra tekrar kullanın'),
 'moved': ('Port handled %s items','Limanda %s eşya işlendi'),
 'docked': ('Moor a vessel alongside the quay','Gemiyi rıhtıma yanaştırıp durdurun'),
 'full': ('No vacant passenger seat','Boş yolcu koltuğu yok'),
 'manifest': (' · Hold %s/%s · passengers %s/%s · stations %s',' · Ambar %s/%s · yolcu %s/%s · dolu mevki %s')
}.items(): T[N+'yard.'+key]=values
T['block.historical_nations_arsenal.harbour_crane_kit']=('Harbour portal crane','Liman portal vinci')
SUB = {'engine': ('Ship engine', 'Gemi makinesi'), 'engine_start': ('Ship engine starts', 'Gemi makinesi çalışıyor'),
       'water': ('Water rushes along the hull', 'Su gövde boyunca akıyor'), 'horn': ('Ship horn', 'Gemi düdüğü'),
       'anchor': ('Anchor chain rattles', 'Demir zinciri takırdıyor'), 'telegraph': ('Engine telegraph rings', 'Makine telgrafı çalıyor'),
       'cannon': ('Naval gun fires', 'Deniz topu ateşlendi'), 'cannon_distant': ('Distant gunfire', 'Uzaktan top sesi'),
       'splash': ('Shell splash', 'Mermi suya düştü'), 'impact': ('Shell impact', 'Mermi isabeti'),
       'turret': ('Turret traverses', 'Taret dönüyor'), 'underwater': ('Underwater pressure', 'Su altı basıncı'), 'creak': ('Hull creaks', 'Gövde gıcırdıyor')}
for k, v in SUB.items(): T[f'subtitles.historical_nations_arsenal.naval.{k}'] = v
import sys
sys.path.insert(0, str(Path(__file__).parent))
hulls = json.loads((L.parent.parent.parent / 'hna/naval/hulls.json').read_text(encoding='utf8'))['hulls']
from naval_catalog import names
for h in hulls:
    en,tr=names[h['id'][3:]]
    T.setdefault(f'vessel.historical_nations_arsenal.{h["id"]}', (en,tr))
    prefix=f'item.historical_nations_arsenal.{h["id"]}_kit'
    T[prefix]=(en+' launch kit', tr+' denize indirme takımı')
    T[prefix+'.desc']=(f'Shipyard assembly · {h["length"]:g} blocks', f'Tersanede inşa · {h["length"]:g} blok')
for i, code in enumerate(('en_us', 'tr_tr')):
    p = L / f'{code}.json'
    d = json.loads(p.read_text(encoding='utf8'))
    for k, v in T.items(): d[k] = v[i]
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
print(len(T), 'naval keys per language')
