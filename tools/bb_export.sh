#!/bin/sh
# Save the open Blockbench project and export geometry + texture for one clothing item.
# Usage: tools/bb_export.sh <id> <texture-name>
set -e
ID=$1; TEX=${2:-$1}; ROOT=D:/Historicalnationsarsenal; A=src/main/resources/assets/historical_nations_arsenal
node tools/bbmcp.mjs save_project "{\"path\":\"$ROOT/art/blockbench/clothing/$ID.bbmodel\"}" | grep -q '"saved": true'
node tools/bbmcp.mjs export_project "{\"path\":\"$ROOT/$A/geo/armor/$ID.geo.json\"}" | grep -q '"exported": true'
node tools/bbmcp.mjs get_texture "{\"texture\":\"$TEX\"}" > /dev/null
cp "$(ls -t build/bbmcp/get_texture-*.png | head -1)" "$A/textures/models/armor/$ID.png"
echo "exported $ID"
