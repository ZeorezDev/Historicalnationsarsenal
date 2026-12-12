#!/bin/sh
# Repack box UV, repaint with a saved rule file and re-export one clothing item.
# Usage: tools/bb_refinish.sh <id> <rules.json>
set -e
node tools/bbmcp.mjs fix_z_fighting '{}' | tr -s ' \n' ' ' | cut -c1-160; echo
node tools/bbmcp.mjs pack_uv '{"mode":"box","padding":0}' | grep -A3 texture_size | tr -d ' \n'; echo
node tools/bbmcp.mjs screenshot '{"view":"front"}' > /dev/null
node tools/bbmcp.mjs detail_cubes @"$2" > build/paint.out; if grep -q Error build/paint.out; then cat build/paint.out; exit 1; fi; grep '"pixels"' build/paint.out
sh tools/bb_export.sh "$1"
