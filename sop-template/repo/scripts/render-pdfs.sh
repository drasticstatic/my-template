#!/bin/sh
# render-pdfs.sh — the SOP renderer, runnable locally (.github/workflows/pdf.yml does the same on push to main).
#   sh scripts/render-pdfs.sh            # every <DEPT>/SOP-*.md → pdf/<DEPT>/SOP-*.pdf
#   sh scripts/render-pdfs.sh OPS        # one department only
# GitHub callouts become bold labels; <details> open; ```mermaid blocks become SVG pictures (scripts/mermaid-prerender.sh,
# @mermaid-js/mermaid-cli, pinned); md-to-pdf@5 (Puppeteer, your installed Chrome) renders Letter.
# Tone: the four shades from my-template/proposals-template/TONES.md. The template ships brass on slate (the lab);
# set the defaults below to your organisation's shades (keep them equal to pdf.yml), or override per run:
#   TONE_PRIMARY=d97706 TONE_DEEP=6b4f1d TONE_MID=b45309 TONE_TINT=fef3c7 sh scripts/render-pdfs.sh   # THEF amber
# This script already prefers ~/.local/share/md-to-pdf (md-to-pdf 5.2.5) over npx. To point MD2PDF at another installed copy:
#   MD2PDF=~/.npm/_npx/<hash>/node_modules/.bin/md-to-pdf sh scripts/render-pdfs.sh
# and MMDC at an installed mermaid-cli the same way (MMDC=~/.npm/_npx/<hash>/node_modules/.bin/mmdc); see scripts/mermaid-prerender.sh.
set -eu
# ---- the fleet's render basics (the same block in every render script; keep them in step) -----------------------
# 1. md-to-pdf: the pinned local copy when present (~/.local/share/md-to-pdf, 5.2.5), else npx. npx asks the npm registry on every
#    run, and when the network stalls it waits at 0% CPU (fetch-timeout 300 s, two retries); the local copy never asks.
# 2. The footer, one for every page: left the drasticstatic favicon and "<repo> · drasticstatic Labs", centre "page N of M",
#    right the time printed, in ET. The favicon is read from assets/drasticstatic-favicon.svg in the repository, else the Mac's copy.
# 3. --force-prefers-reduced-motion: the animated SVG banners print finished, not at frame 0 (a half-drawn banner, Dec 5, 2026).
# 4. One render gets 150 seconds; a stalled one is stopped and run once more.
if [ -z "${MD2PDF:-}" ]; then
  if [ -x "$HOME/.local/share/md-to-pdf/node_modules/.bin/md-to-pdf" ]; then MD2PDF="$HOME/.local/share/md-to-pdf/node_modules/.bin/md-to-pdf"
  else MD2PDF="npx -y md-to-pdf@5"; fi
fi
LAUNCH_OPTIONS='{"args":["--no-sandbox","--force-prefers-reduced-motion"]}'
footer_pdf_options () { # $1 paper format, $2 top/bottom margin, $3 side margin (CSS lengths): prints the --pdf-options JSON
  root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"; icon=""
  for c in "${LABS_FAVICON:-}" "$root/assets/drasticstatic-favicon.svg" "$HOME/code/drasticstatic.github.io/favicon.svg"; do
    [ -n "$c" ] && [ -f "$c" ] && { icon="$c"; break; }
  done
  FOOT_REPO="$(basename "$root")" FOOT_ICON="$icon" FOOT_STAMP="printed $(TZ=America/New_York date '+%Y-%m-%d %H:%M') ET" python3 -I -c '
import base64, json, os, sys
fmt, tb, side = sys.argv[1:4]
icon = os.environ["FOOT_ICON"]
img = ""
if icon:
    img = "<img src=\x27data:image/svg+xml;base64,%s\x27 style=\x27width:10px;height:10px\x27>" % base64.b64encode(open(icon, "rb").read()).decode()
foot = ("<div style=\x27width:100%%;box-sizing:border-box;font-size:7px;color:#5c1a2b;font-family:Helvetica,Arial,sans-serif;padding:0 %s;display:flex;align-items:center\x27>"
        "<span style=\x27flex:1;display:flex;align-items:center;gap:5px\x27>%s<span>%s &middot; drasticstatic Labs</span></span>"
        "<span style=\x27flex:1;text-align:center\x27>page <span class=\x27pageNumber\x27></span> of <span class=\x27totalPages\x27></span></span>"
        "<span style=\x27flex:1;text-align:right\x27>%s</span></div>") % (side, img, os.environ["FOOT_REPO"], os.environ["FOOT_STAMP"])
print(json.dumps({"format": fmt, "printBackground": True, "displayHeaderFooter": True, "headerTemplate": "<span></span>",
                  "footerTemplate": foot, "margin": {"top": tb, "bottom": tb, "left": side, "right": side}}))
' "$1" "$2" "$3"
}
run_md2pdf () { # md-to-pdf's own arguments; stops a render that sits idle for 150 s and runs it once more
  perl -e 'alarm 150; exec @ARGV' $MD2PDF "$@" || { echo "render stalled or failed; trying once more" >&2; perl -e 'alarm 150; exec @ARGV' $MD2PDF "$@"; }
}
# ---- end of the fleet's render basics ---------------------------------------------------------------------------
TONE_PRIMARY="${TONE_PRIMARY:-d9a441}"; TONE_DEEP="${TONE_DEEP:-334155}"; TONE_MID="${TONE_MID:-8a6a2a}"; TONE_TINT="${TONE_TINT:-f1f5f9}"
TONE_ACCENT="${TONE_ACCENT:-$TONE_PRIMARY}"
CSS="body{font-family:Helvetica,Arial,sans-serif} img{display:inline-block !important;vertical-align:-3px;margin:0 3px} h1{color:#$TONE_DEEP} h2{color:#$TONE_DEEP;border-bottom:2px solid #$TONE_PRIMARY;padding-bottom:4px} h3,h4{color:#$TONE_MID} a{color:#$TONE_ACCENT} blockquote{border-left:4px solid #$TONE_ACCENT;background:#$TONE_TINT;padding:6px 14px;margin-left:0} th{background:#$TONE_TINT;color:#$TONE_DEEP} details>summary{font-weight:600;color:#$TONE_MID} hr{border:0;border-top:1px solid #$TONE_PRIMARY;opacity:.45} pre{background:#f8fafc;border:1px solid #e2e8f0;padding:8px 10px;white-space:pre-wrap} code{font-size:.92em} img[src*=_print-]{display:block !important;max-width:100% !important;height:auto !important;margin:10px auto !important}"
cd "$(dirname "$0")/.."
PDF_OPTIONS="$(footer_pdf_options Letter 18mm 16mm)"
render () { # $1 = DEPT/SOP-…md
  dept="$(dirname "$1")"; base="$(basename "$1" .md)"; out="pdf/$dept/$base.pdf"; mkdir -p "pdf/$dept"
  sed -e 's/<details>/<details open>/g' \
      -e 's/^> \[!TIP\]/> **Tip.**/' -e 's/^> \[!NOTE\]/> **Note.**/' -e 's/^> \[!IMPORTANT\]/> **Important.**/' -e 's/^> \[!WARNING\]/> **Warning.**/' \
      "$1" > "$dept/_print.src.md"
  PUPPETEER_SKIP_DOWNLOAD=1 PUPPETEER_EXECUTABLE_PATH="${PUPPETEER_EXECUTABLE_PATH:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" \
    TONE_PRIMARY="$TONE_PRIMARY" TONE_DEEP="$TONE_DEEP" TONE_MID="$TONE_MID" TONE_TINT="$TONE_TINT" \
    sh scripts/mermaid-prerender.sh "$dept/_print.src.md" "$dept/_print.md"
  rm -f "$dept/_print.src.md"
  PUPPETEER_SKIP_DOWNLOAD=1 PUPPETEER_EXECUTABLE_PATH="${PUPPETEER_EXECUTABLE_PATH:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" run_md2pdf "$dept/_print.md" --basedir . \
    --css "$CSS" \
    --launch-options "$LAUNCH_OPTIONS" \
    --pdf-options "$PDF_OPTIONS"
  mv "$dept/_print.pdf" "$out"; rm -f "$dept/_print.md" "$dept"/_print-*.svg; echo "$out"
}
for f in ${1:-*}/SOP-*.md; do
  [ -f "$f" ] || continue
  case "$f" in _template/*|pdf/*) continue;; esac
  render "$f"
done
