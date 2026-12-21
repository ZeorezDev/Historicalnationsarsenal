#!/bin/sh
# Range (aim, rack, reload, recoil) and HNC war-window tests for one tank: tools/tank_range.sh <tank id>
# Logs: build/range-<id>.log and build/war-<id>.log. Test worlds are throwaway copies under build/.
set -e
ID=$1; ROOT=D:/Historicalnationsarsenal; cd "$ROOT"
export JAVA_HOME="/c/Program Files/Java/jdk-17" GRADLE_USER_HOME="$ROOT/.gradle/localHome"
G=/c/Users/cilgi/.gradle/wrapper/dists/gradle-8.8-bin/dl7vupf4psengwqhwktix4v1/gradle-8.8/bin/gradle
timeout 590 $G --offline runClient -PhnaArmorTest -PhnaMts "-PhnaVehicleTest=hna_de.$ID@0,8,0" > build/gradle-range.log 2>&1 || true
cp build/armor-test/logs/latest.log build/range-$ID.log
rm -rf build/armor-core/saves/hna_render_test && cp -r build/armor-test/saves/hna_render_test build/armor-core/saves/
rm -rf build/armor-core/saves/hna_render_test/data/historical_nations* build/armor-core/saves/hna_render_test/data/hna_vehicles.dat
timeout 590 $G --offline runClient -PhnaArmorTest -PhnaMts -PhnaCorePreview "-PhnaVehicleTest=hna_de.$ID@0,8,0;hna_de.$ID@0,-23,0" > build/gradle-war.log 2>&1 || true
cp build/armor-core/logs/latest.log build/war-$ID.log
for k in range war; do
  echo "$k $ID: $(grep -a '\[range\] PASS' build/$k-$ID.log | sed 's/.*\[range\] //' | sort -u | wc -l) pass, $(grep -a '\[range\] FAIL' build/$k-$ID.log | wc -l) fail"
  grep -a '\[range\] FAIL\|rear penetration' build/$k-$ID.log | sed 's/.*\[range\] /  /' || true
done
