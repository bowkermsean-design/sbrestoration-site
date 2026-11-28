#!/usr/bin/env bash
# Make the sewing-machine favicons from the logo (run after build.py).
set -euo pipefail
cd "$(dirname "$0")"
SRC=docs/images/sb-restoration-logo.png
OUT=docs
TMP=$(mktemp -d)

# Sewing machine only (the text starts around y=620), trimmed, on a white square with padding.
magick "$SRC" -crop 1100x600+0+0 +repage -trim +repage \
  -background white -alpha remove -alpha off \
  -gravity center -extent "%[fx:max(w,h)*1.16]x%[fx:max(w,h)*1.16]" \
  "$TMP/square.png"

# Large sizes: plain resize.  Small sizes: bolder lines first so they stay visible.
magick "$TMP/square.png" -resize 192x192 "$OUT/favicon-192.png"
magick "$TMP/square.png" -resize 180x180 "$OUT/apple-touch-icon.png"
magick "$TMP/square.png" -resize 96x96   "$OUT/favicon-96.png"
magick "$TMP/square.png" -morphology Erode Disk:11 -level 0%,85% "$TMP/bold.png"
magick "$TMP/bold.png" -resize 48x48 "$OUT/favicon-48.png"
magick "$TMP/bold.png" -resize 32x32 "$TMP/32.png"
magick "$TMP/bold.png" -resize 16x16 "$TMP/16.png"
magick "$TMP/16.png" "$TMP/32.png" "$OUT/favicon-48.png" "$OUT/favicon.ico"
rm -rf "$TMP"
echo "icons written to $OUT"
