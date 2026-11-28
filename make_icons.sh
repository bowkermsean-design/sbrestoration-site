#!/usr/bin/env bash
# Make the sewing-machine favicons from the logo (run after build.py).
# Icons have a clear (transparent) background. The PNG/ICO icons use the logo's
# dark gray lines (Google shows them on a white circle); favicon.svg switches to
# light lines when the browser is in dark mode, so it stays visible on dark
# tab strips and bookmark bars.
set -euo pipefail
cd "$(dirname "$0")"
SRC=docs/images/sb-restoration-logo.png
OUT=docs
DARK='#262A2D'   # the logo's own line color
LIGHT='#E8E8E8'
TMP=$(mktemp -d)

# Line mask of the sewing machine only (the text starts around y=620), trimmed,
# centered on a square with padding so Google's round crop doesn't clip it.
magick "$SRC" -crop 1100x600+0+0 +repage -trim +repage -alpha extract \
  -background black -gravity center -extent "%[fx:max(w,h)*1.16]x%[fx:max(w,h)*1.16]" \
  "$TMP/mask.png"
# Bolder lines for the small sizes so they don't fade out.
magick "$TMP/mask.png" -morphology Dilate Disk:6 "$TMP/mask-bold.png"
SIZE=$(magick identify -format '%w' "$TMP/mask.png")

# color <mask> <color> <out>: solid color, mask as transparency.
color() { magick -size "${SIZE}x${SIZE}" "xc:$2" "$1" -alpha off -compose CopyOpacity -composite "$3"; }
color "$TMP/mask.png" "$DARK" "$TMP/dark.png"
color "$TMP/mask-bold.png" "$DARK" "$TMP/dark-bold.png"
color "$TMP/mask-bold.png" "$LIGHT" "$TMP/light-bold.png"

magick "$TMP/dark.png" -resize 192x192 "$OUT/favicon-192.png"
magick "$TMP/dark.png" -resize 96x96 "$OUT/favicon-96.png"
magick "$TMP/dark-bold.png" -resize 48x48 "$OUT/favicon-48.png"
magick "$TMP/dark-bold.png" -resize 96x96 -define icon:auto-resize=48,32,16 "$OUT/favicon.ico"

# iPhone home-screen icons can't be transparent (iOS fills it black), so keep white there.
magick "$TMP/dark.png" -background white -alpha remove -alpha off -resize 180x180 "$OUT/apple-touch-icon.png"

# favicon.svg: both versions embedded, picked by the browser's light/dark mode.
magick "$TMP/dark-bold.png" -resize 96x96 "$TMP/d96.png"
magick "$TMP/light-bold.png" -resize 96x96 "$TMP/l96.png"
{
  echo '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 96 96">'
  echo '<style>.l{display:none}@media (prefers-color-scheme:dark){.d{display:none}.l{display:inline}}</style>'
  printf '<image class="d" width="96" height="96" xlink:href="data:image/png;base64,%s"/>\n' "$(base64 -w0 "$TMP/d96.png")"
  printf '<image class="l" width="96" height="96" xlink:href="data:image/png;base64,%s"/>\n' "$(base64 -w0 "$TMP/l96.png")"
  echo '</svg>'
} > "$OUT/favicon.svg"

rm -rf "$TMP"
echo "icons written to $OUT"
