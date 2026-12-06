#!/bin/sh
# render-pdfs.sh — the fleet's proposal renderer, runnable locally (the pdf.yml workflow does the same on push).
#   sh proposals/scripts/render-pdfs.sh      # NNN-*/README.md → pdf/NNN-*.pdf ; <child>/NNN-*/README.md → pdf/<child>/NNN-*.pdf
# GitHub callouts become bold labels; <details> open; ```mermaid blocks become SVG pictures (scripts/mermaid-prerender.sh,
# @mermaid-js/mermaid-cli, pinned; MMDC=<an installed mmdc> when the registry stalls); md-to-pdf@5 (Puppeteer/Chromium) renders A4.
# Tone: set per organisation; see TONES.md (my-template/proposals-template/TONES.md): four shades (deep H1/H2, mid H3 and summaries, primary rules,
# a tint behind quotes and table heads) and an accent for links and quote bars that a lab repo borrows from the organisation
# a proposal serves. A child folder named david-amaringo renders in the rainbow. Override per run with TONE_* variables.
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
TONE="${TONE:-amber}"
TONE_PRIMARY="${TONE_PRIMARY:-d97706}"; TONE_DEEP="${TONE_DEEP:-6b4f1d}"; TONE_MID="${TONE_MID:-b45309}"; TONE_TINT="${TONE_TINT:-fef3c7}"
TONE_ACCENT="${TONE_ACCENT:-$TONE_PRIMARY}"
css_for () { # $1 = tone key
  if [ "$1" = "rainbow" ]; then
    echo "h1{background:linear-gradient(90deg,#dc2626,#ea580c,#ca8a04,#16a34a,#2563eb,#7c3aed);-webkit-background-clip:text;background-clip:text;color:transparent} h2{border-bottom:2px solid;padding-bottom:4px} h2:nth-of-type(6n+1){color:#dc2626} h2:nth-of-type(6n+2){color:#ea580c} h2:nth-of-type(6n+3){color:#ca8a04} h2:nth-of-type(6n+4){color:#16a34a} h2:nth-of-type(6n+5){color:#2563eb} h2:nth-of-type(6n+6){color:#7c3aed} h3,h4{color:#4338ca} a{color:#2563eb} blockquote{border-left:4px solid;border-image:linear-gradient(#dc2626,#7c3aed) 1;background:#fafafa;padding:6px 14px;margin-left:0} th{background:#f5f3ff;color:#3b1f6e} details>summary{font-weight:600;color:#4338ca} hr{border:0;height:2px;background:linear-gradient(90deg,#dc2626,#ea580c,#ca8a04,#16a34a,#2563eb,#7c3aed)} h1:has(img[src*='assets/rainbow/']){background:none} img[src*='rainbow/banner'],img[src*='rainbow/divider']{display:block !important;max-width:100% !important;height:auto !important;margin:0 auto !important}"
  else
    echo "h1{color:#$TONE_DEEP} h2{color:#$TONE_DEEP;border-bottom:2px solid #$TONE_PRIMARY;padding-bottom:4px} h3,h4{color:#$TONE_MID} a{color:#$TONE_ACCENT} blockquote{border-left:4px solid #$TONE_ACCENT;background:#$TONE_TINT;padding:6px 14px;margin-left:0} th{background:#$TONE_TINT;color:#$TONE_DEEP} details>summary{font-weight:600;color:#$TONE_MID} hr{border:0;border-top:1px solid #$TONE_PRIMARY;opacity:.45} sub{color:#$TONE_MID}"
  fi
}
cd "$(dirname "$0")/.."
PDF_OPTIONS="$(footer_pdf_options A4 18mm 16mm)"
render () { # $1 = dir (NNN-name or child/NNN-name), $2 = tone key
  name="$1"; out="pdf/$name.pdf"; mkdir -p "$(dirname "$out")"
  sed -e 's/<details>/<details open>/g' \
      -e 's/^> \[!TIP\]/> **Tip.**/' -e 's/^> \[!NOTE\]/> **Note.**/' -e 's/^> \[!IMPORTANT\]/> **Important.**/' -e 's/^> \[!WARNING\]/> **Warning.**/' \
      "$name/README.md" > "$name/_print.src.md"
  PUPPETEER_SKIP_DOWNLOAD=1 PUPPETEER_EXECUTABLE_PATH="${PUPPETEER_EXECUTABLE_PATH:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" \
    TONE_PRIMARY="$TONE_PRIMARY" TONE_DEEP="$TONE_DEEP" TONE_MID="$TONE_MID" TONE_TINT="$TONE_TINT" \
    sh scripts/mermaid-prerender.sh "$name/_print.src.md" "$name/_print.md"
  rm -f "$name/_print.src.md"
  PUPPETEER_SKIP_DOWNLOAD=1 PUPPETEER_EXECUTABLE_PATH="${PUPPETEER_EXECUTABLE_PATH:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}" run_md2pdf "$name/_print.md" --basedir . \
    --css "img{display:inline-block !important;vertical-align:-3px;margin:0 3px} h2 img{vertical-align:-5px} body{font-family:Helvetica,Arial,sans-serif} $(css_for "$2") img[src*=screenshots]{display:block !important;max-width:100% !important;height:auto !important;margin:6px 0 !important} img[src*=_print-]{display:block !important;max-width:100% !important;height:auto !important;margin:10px auto !important}" \
    --launch-options "$LAUNCH_OPTIONS" \
    --pdf-options "$PDF_OPTIONS"
  mv "$name/_print.pdf" "$out"; rm -f "$name/_print.md" "$name"/_print-*.svg; echo "$out"
}
for dir in [0-9][0-9][0-9]-*/; do [ -f "${dir%/}/README.md" ] && render "${dir%/}" "$TONE"; done
for dir in */[0-9][0-9][0-9]-*/; do
  [ -f "${dir%/}/README.md" ] || continue
  case "$dir" in pdf/*|assets/*|scripts/*|decks/*|drafts/*) continue;; david-amaringo/*) t=rainbow;; *) t="$TONE";; esac
  render "${dir%/}" "$t"
done
