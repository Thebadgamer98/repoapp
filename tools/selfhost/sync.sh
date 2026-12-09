#!/bin/sh
# Copies the published map tiles to a local folder (run again any time to pick up new ones).
# Usage: ./sync.sh [folder]   (default ./maps)    Needs curl; no GitHub login required.
set -e
DIR="${1:-./maps}"; mkdir -p "$DIR"
BASE=https://github.com/Thebadgamer98/repoapp/releases/download/mapdata
curl -fsSL "$BASE/index.json" -o "$DIR/index.json.new"
for t in $(tr ',' '\n' < "$DIR/index.json.new" | grep -o 't_[-0-9]*_[-0-9]*'); do
  [ -s "$DIR/$t.bin" ] || { echo "downloading $t"; curl -fsSL "$BASE/$t.bin" -o "$DIR/$t.bin.part" && mv "$DIR/$t.bin.part" "$DIR/$t.bin"; }
done
mv "$DIR/index.json.new" "$DIR/index.json"
echo "done: $(ls "$DIR"/t_*.bin | wc -l) tiles"
