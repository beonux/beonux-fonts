#!/usr/bin/env bash
# Build every font that has a source outside this repository, laid out like fonts/.
# Usage: build-all.sh SOURCES OUTPUT. RUN names the Python that has fontTools and Brotli.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "${1:?missing sources directory}" "${2:?missing output directory}"
sources=$(cd "$1" && pwd)
output=$(cd "$2" && pwd)
read -ra python <<< "${RUN:-python3}"
inter=https://raw.githubusercontent.com/rsms/inter/e3a3d4c57d5ecc01453a575621882a384c1995a3/docs/font-files
source_serif=https://raw.githubusercontent.com/adobe-fonts/source-serif/2823e993c53fca27c5c8749f529b56a5a7c77b6b/VAR

languages() {
    [[ -d "$sources/noto" ]] || {
        "${python[@]}" "$root/scripts/build-script-fonts.py" fetch "$sources/noto.part"
        mv "$sources/noto.part" "$sources/noto"
    }
    "${python[@]}" "$root/scripts/build-script-fonts.py" build "$sources/noto" "$output/beonux-sans-languages"
}

brand() {
    mkdir -p "$sources/inter" "$output"/{beonux-sans,beonux-edition,web,print}
    # build-sans-font.py checks the digest of both files.
    for file in InterVariable InterVariable-Italic; do
        [[ -s "$sources/inter/$file.woff2" ]] ||
            curl -fsSL --retry 5 --retry-all-errors --retry-delay 3 -o "$sources/inter/$file.woff2" "$inter/$file.woff2"
    done
    "${python[@]}" "$root/scripts/build-sans-font.py" "$sources/inter" "$work"
    "${python[@]}" "$root/scripts/build-edition-font.py" "$work"
    mv "$work"/*.woff2 "$output/web/"
    mv "$work"/beonux-sans*.ttf "$output/beonux-sans/"
    mv "$work"/beonux-edition.ttf "$output/beonux-edition/"
    mv "$work"/*.ttf "$output/print/"
    "${python[@]}" "$root/scripts/build-display-font.py" "$output/beonux-sans" "$output/beonux-display" --web "$output/web"
    "${python[@]}" "$root/scripts/build-mono-font.py" "$output/beonux-sans" "$output/beonux-sans-mono"
}

serif() {
    mkdir -p "$sources/source-serif" "$output"/{beonux-serif,web}
    # build-serif-font.py checks the digest of both files.
    for file in SourceSerif4Variable-Roman SourceSerif4Variable-Italic; do
        [[ -s "$sources/source-serif/$file.ttf" ]] ||
            curl -fsSL --retry 5 --retry-all-errors --retry-delay 3 -o "$sources/source-serif/$file.ttf" "$source_serif/$file.ttf"
    done
    "${python[@]}" "$root/scripts/build-serif-font.py" "$sources/source-serif" "$output/beonux-serif" --web "$output/web"
}

work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
languages &
first=$!
serif &
second=$!
brand
wait "$first"
wait "$second"
