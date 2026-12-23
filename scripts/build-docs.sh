#!/usr/bin/env bash
# Renders every docs/<name>/*.html (one HTML file per folder) to <output>/<name>.pdf, then checks the wording.
# Usage: scripts/build-docs.sh [output folder]   (default: public)
# Needs the WeasyPrint version in WEASYPRINT_VERSION, and pdftotext (poppler).
set -euo pipefail
out="${1:-public}"
mkdir -p "$out"
out="$(cd "$out" && pwd)"
cd "$(dirname "$0")/.."

fail() {
  echo "error: $*" >&2
  exit 1
}

# Another WeasyPrint version can lay out pages differently, so every machine uses the same one.
want="$(tr -d '[:space:]' < WEASYPRINT_VERSION)"
# Digits only, read in base 10: inside [[ ]], -ge evaluates its operands as arithmetic expressions.
[[ "$want" =~ ^[0-9]+(\.[0-9]+)*$ && "10#${want%%.*}" -ge 70 ]] || fail "WEASYPRINT_VERSION is $want, but the documents need 70 or later"
command -v weasyprint >/dev/null || fail "weasyprint not found: brew install weasyprint, or pip install \"weasyprint==$want\""
command -v pdftotext >/dev/null || fail "pdftotext not found: brew install poppler, or apt-get install poppler-utils"
have="$(weasyprint --version | awk '{print $NF}')"
[[ "$have" == "$want" ]] || fail "WeasyPrint is $have, WEASYPRINT_VERSION says $want"

dashes=$'\xe2\x80\x93|\xe2\x80\x94|&[mn]dash;' # U+2013, U+2014 and their entities
pdfs=()
for dir in docs/*/; do
  name="$(basename "$dir")"
  sources=("$dir"*.html)
  [[ "${#sources[@]}" -eq 1 && -f "${sources[0]}" ]] || fail "$dir must hold exactly one .html file"
  # No em or en dashes in a source (commas, colons, hyphens or "to" instead).
  if grep -rnE --include='*.html' --include='*.css' "$dashes" "$dir"; then
    fail "em or en dash in $dir"
  fi
  weasyprint "${sources[0]}" "$out/$name.pdf"
  echo "wrote $out/$name.pdf"
  pdfs+=("$out/$name.pdf")
done

python3 scripts/check-wording.py --pdf-dir "$out" "${pdfs[@]}" public/index.html public/*/index.html public/*/*/index.html
