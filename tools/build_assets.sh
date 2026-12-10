#!/bin/bash
# Rebuild the site's logo SVGs, favicons and social card. macOS: needs Google Chrome, fontTools, Pillow.
set -euo pipefail
TOOLS="$(cd "$(dirname "$0")" && pwd)"; SITE="$(dirname "$TOOLS")"
BRAND_SRC="${BRAND_SRC:-$HOME/runix/tensamo-brand/source}"
python3 "$TOOLS/make_assets.py" "$SITE" "$BRAND_SRC"
CH="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PROFILE="$(mktemp -d)"; trap 'rm -rf "$PROFILE" "$TOOLS/_html" "$TOOLS/_scratch"' EXIT
shot() { "$CH" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=1 \
  --default-background-color=00000000 --user-data-dir="$PROFILE" --window-size="$1" --screenshot="$2" "file://$3" >/dev/null 2>&1; }
H="$TOOLS/_html"; A="$SITE/assets"
for px in 16 32 48; do shot $px,$px "$H/icon-$px.png" "$H/icon-$px.html"; done
shot 180,180 "$SITE/apple-touch-icon.png" "$H/apple-touch-icon.html"
shot 1200,630 "$A/og.png" "$H/og.html"
python3 - "$H" "$SITE" <<'PY'
import sys
from PIL import Image
h, site = sys.argv[1], sys.argv[2]
ims = [Image.open(f"{h}/icon-{p}.png").convert("RGBA") for p in (16, 32, 48)]
ims[2].save(f"{site}/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=ims[:2])
Image.open(f"{site}/assets/og.png").convert("RGB").save(f"{site}/assets/og.png", optimize=True)
print("favicon.ico + og.png written")
PY
