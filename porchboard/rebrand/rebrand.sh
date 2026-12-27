#!/bin/sh
# rebrand.sh <HyCanvas source>
#
# Turns the patched source into Porchboard. HyCanvas' trademark policy asks a
# modified version to use its own name and logo. This is a script and not a patch
# because the name is in hundreds of places, most of them translations, and
# such a patch would fail with every release.
#
# Kept: LICENSE, NOTICE and the statements that this is based on HyCanvas, and
# everything other programs or stored data rely on: file format, database,
# variables, the hycanvas command.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
cd "$1"

fail() { echo "rebrand: $*" >&2; exit 1; }

# Source and texts of the app. Not the .js files in backend: they are built
# from packages/, and the name in there is the one of the file format.
sources() {
    find frontend/src frontend/public backend packages/*/src -type f \
        \( -name '*.ts' -o -name '*.tsx' -o -name '*.mjs' -o -name '*.json' -o -name '*.go' \
        -o -name '*.html' -o -name '*.svg' -o -name '*.webmanifest' -o -path frontend/public/sw.js \) \
        ! -path 'packages/schema/*'
}

# Every picture upstream ships has to have a replacement, a new one too.
for picture in $(cd frontend/public && find . -type f \
        \( -name '*.png' -o -name '*.svg' -o -name '*.ico' -o -name '*.jpg' -o -name '*.webp' \) \
        ! -path './brand/visitor-*'); do
    [ -f "$here/files/frontend/public/$picture" ] || fail "no replacement for frontend/public/$picture"
done
for picture in backend/internal/brand/starter/*.png; do
    [ -f "$here/files/$picture" ] || fail "no replacement for $picture"
done
rm -r frontend/public/brand backend/internal/brand/starter/src
cp -R "$here/files/." .

# The copyright line on the sign-in page stays, the claim to be a HyScaler
# product goes. German needs a genitive s where HyCanvas had an apostrophe.
sed -i "s/HyCanvas' /Porchboards /g" frontend/public/locales/de.json
sources | xargs grep -lE 'HyCanvas|github\.com/hyscaler/hycanvas' | xargs sed -i -E '
    /"settings\.immich_modified_version"/b
    s/("auth\.2026_hyscaler_hycanvas_is_a_hyscaler_product": )"[^"]*"/\1"HyCanvas © 2026 HyScaler"/
    t
    s/HyCanvasClient/@client@/g
    s/HyCanvas/Porchboard/g
    s/@client@/HyCanvasClient/g
    s#github\.com/hyscaler/hycanvas#github.com/sebgad/podman-images#g'
sed -i 's#/brand/visitor-loader\.svg#/brand/porchboard-loader.svg#g' frontend/src/components/ui/BrandLoader.tsx
# The preview of a shared link showed a HyCanvas banner from upstream's server.
sed -i -e '/property="og:image/d' -e '/name="twitter:image"/d' -e 's/summary_large_image/summary/' \
    frontend/src/pages/_document.tsx
# The brand kit for new workspaces has other colours now.
sed -i -E '/Role != |g\.Palette/{s/"#9b2c72"/"#0369a1"/;s/"#d6409a"/"#5661db"/;}' \
    backend/internal/brand/starter_test.go backend/internal/httpapi/brandgrounding_test.go

left=$(sources | xargs grep -nE 'HyCanvas|HyScaler|brand\.hycanvas\.com|visitor-(loader|mark|tile|avatar)' \
    | grep -vE 'HyCanvasClient|"settings\.immich_modified_version"|"HyCanvas © 2026 HyScaler"' | cut -c1-200) || true
[ -z "$left" ] || fail "upstream's name or logo is still in:
$left"
echo "Renamed to Porchboard"
