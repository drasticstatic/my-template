#!/bin/sh
# render-walkthrough-pdfs.sh: every walkthroughs/*.md becomes walkthroughs/pdf/<NAME>.pdf, so a guide can be sent as a
# file while the markdown stays the source (walkthroughs/MARKDOWN-BESIDE-PDF.md says why both).
# .github/workflows/walkthroughs-pdf.yml runs this same script on a push to main and commits the result by the Actions bot.
#   sh scripts/render-walkthrough-pdfs.sh                            # every guide, then drops PDFs whose source is gone
#   sh scripts/render-walkthrough-pdfs.sh SECURE-TWO-FACTOR          # one guide (NAME or NAME.md)
#   sh scripts/render-walkthrough-pdfs.sh --list                     # say what would be rendered; draws nothing, installs nothing
# Modelled on trading-bot_arbitrage_DAPPUv3_hardhat_UNI-CAKE/scripts/render-ops-pdfs.sh, itself on
# sop-template/repo/scripts/render-pdfs.sh. GitHub callouts become bold labels; <details> open; ```mermaid blocks become
# SVG pictures (sop-template/repo/scripts/mermaid-prerender.sh, @mermaid-js/mermaid-cli, pinned); md-to-pdf@5 renders Letter.
# walkthroughs/README.md is the index of the guides, not a guide, so it is not rendered.
# Tone: maroon with navy links, drasticstatic's own shades (proposals-template/TONES.md), the same as the walkthroughs' badges. Override per run:
#   TONE_ACCENT=d97706 sh scripts/render-walkthrough-pdfs.sh         # links and quote bar in THEF amber, for a copy meant for Kenney
# The renderer runs from the repository root and md-to-pdf serves that folder, so the pages' ../assets/icons-phosphor/
# links resolve exactly as they do on GitHub. md-to-pdf is the copy installed on this computer when there is one; if npx
# stalls on the npm registry, point MMDC at an installed copy (~/.npm/_npx/<hash>/node_modules/.bin/mmdc). A Mac short of
# memory should prefer the workflow, or one guide at a time.
set -eu
# ---- the fleet's render basics (the same block in every render script; keep them in step) -----------------------
# 1. md-to-pdf: the pinned local copy when present (~/.local/share/md-to-pdf, 5.2.5), else npx. npx asks the npm registry on every
#    run, and when the network stalls it waits at 0% CPU (fetch-timeout 300 s, two retries); the local copy never asks.
# 2. The footer, one for every page: left the owner's main favicon and "<owner> · <repository>", centre "page N of M", right the
#    time printed, in ET. scripts/pdf-footer.sh writes it: the same file in every printing repository, and a pdf.yml that prints
#    asks it too. The convention is in my-template/proposals-template/TONES.md, "The footer on every printed page".
#    The same script, asked --watermark, prints the CSS for the home's watermark under every page, or nothing where the repository
#    keeps no assets/<owner>-watermark.svg ("The watermark on every printed page", same file).
# 3. --force-prefers-reduced-motion: the animated SVG banners print finished, not at frame 0 (a half-drawn banner, Dec 5, 2026).
# 4. One render gets 150 seconds; a stalled one is stopped and run once more.
# 5. Standard input is closed (</dev/null). md-to-pdf waits for its input to end whenever that is not a terminal, so a render
#    started by a helper or a script sat at 0% CPU until the 150 seconds ran out: the stall seen since Dec 4. Found Dec 7, 2026.
if [ -z "${MD2PDF:-}" ]; then
  if [ -x "$HOME/.local/share/md-to-pdf/node_modules/.bin/md-to-pdf" ]; then MD2PDF="$HOME/.local/share/md-to-pdf/node_modules/.bin/md-to-pdf"
  else MD2PDF="npx -y md-to-pdf@5"; fi
fi
LAUNCH_OPTIONS='{"args":["--no-sandbox","--force-prefers-reduced-motion"]}'
FOOTER_SH="$(cd "$(dirname "$0")" && pwd)/pdf-footer.sh"
footer_pdf_options () { # $1 paper format, $2 top/bottom margin, $3 side margin (CSS lengths): prints the --pdf-options JSON
  TONE_DEEP="${TONE_DEEP:-}" sh "$FOOTER_SH" "$@"
}
watermark_css () { sh "$FOOTER_SH" --watermark; } # goes at the end of --css, with no space before it
run_md2pdf () { # md-to-pdf's own arguments; stops a render that sits idle for 150 s and runs it once more
  perl -e 'alarm 150; exec @ARGV' $MD2PDF "$@" </dev/null || { echo "render stalled or failed; trying once more" >&2; perl -e 'alarm 150; exec @ARGV' $MD2PDF "$@" </dev/null; }
}
# ---- end of the fleet's render basics ---------------------------------------------------------------------------
TONE_PRIMARY="${TONE_PRIMARY:-800020}"; TONE_DEEP="${TONE_DEEP:-1a1a2e}"; TONE_MID="${TONE_MID:-5c1a2b}"; TONE_TINT="${TONE_TINT:-fbeef1}"
TONE_ACCENT="${TONE_ACCENT:-0f3460}"
export TONE_PRIMARY TONE_DEEP TONE_MID TONE_TINT
CSS="body{font-family:Helvetica,Arial,sans-serif} img{display:inline-block !important;vertical-align:-3px;margin:0 3px} h1{color:#$TONE_DEEP} h2{color:#$TONE_DEEP;border-bottom:2px solid #$TONE_PRIMARY;padding-bottom:4px} h3,h4{color:#$TONE_MID} a{color:#$TONE_ACCENT} blockquote{border-left:4px solid #$TONE_ACCENT;background:#$TONE_TINT;padding:6px 14px;margin-left:0} th{background:#$TONE_TINT;color:#$TONE_DEEP} details>summary{font-weight:600;color:#$TONE_MID} hr{border:0;border-top:1px solid #$TONE_PRIMARY;opacity:.45} pre{background:#f8fafc;border:1px solid #e2e8f0;padding:8px 10px;white-space:pre-wrap} code{font-size:.92em} img[src*=_print-]{display:block !important;max-width:100% !important;max-height:190mm !important;width:auto !important;height:auto !important;margin:10px auto !important;page-break-inside:avoid}"
# On a Mac use the installed Chrome. On the Actions runner the npx packages fetch their own.
if [ "$(uname)" = Darwin ]; then
  PUPPETEER_SKIP_DOWNLOAD=1; PUPPETEER_EXECUTABLE_PATH="${PUPPETEER_EXECUTABLE_PATH:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
  export PUPPETEER_SKIP_DOWNLOAD PUPPETEER_EXECUTABLE_PATH
fi
cd "$(dirname "$0")/.."   # the repository root: md-to-pdf serves it, so ../sop-template/... resolves from walkthroughs/
PDF_OPTIONS="$(footer_pdf_options Letter 18mm 16mm)"
WATERMARK="$(watermark_css)"
export MERMAID_GROUND="${WATERMARK:+transparent}"   # diagrams on a clear ground, so the watermark shows through
PRERENDER="sop-template/repo/scripts/mermaid-prerender.sh"
DIR="walkthroughs"

sources () { # every guide, as a bare NAME (no folder, no .md)
  find "$DIR" -maxdepth 1 -type f -name '*.md' -not -name README.md -not -name '_print*' | sed "s|^$DIR/||; s|\.md\$||" | sort
}
render () { # $1 = NAME, for example SECURE-TWO-FACTOR
  out="$DIR/pdf/$1.pdf"; mkdir -p "$DIR/pdf"
  sed -e 's/<details>/<details open>/g' \
      -e 's/^> \[!TIP\]/> **Tip.**/' -e 's/^> \[!NOTE\]/> **Note.**/' -e 's/^> \[!IMPORTANT\]/> **Important.**/' -e 's/^> \[!WARNING\]/> **Warning.**/' \
      "$DIR/$1.md" > "$DIR/_print.src.md"
  sh "$PRERENDER" "$DIR/_print.src.md" "$DIR/_print.md"
  rm -f "$DIR/_print.src.md"
  run_md2pdf "$DIR/_print.md" --basedir . --css "$CSS$WATERMARK" --launch-options "$LAUNCH_OPTIONS" --pdf-options "$PDF_OPTIONS"
  mv "$DIR/_print.pdf" "$out"; rm -f "$DIR/_print.md" "$DIR"/_print-*.svg; echo "$out"
}

case "${1:-}" in
  --list) sources; exit 0;;
  "") target="";;
  *) target="$(basename "$1" .md)"
     [ -f "$DIR/$target.md" ] || { echo "render-walkthrough-pdfs: no such guide: $DIR/$target.md" >&2; exit 2; };;
esac
if [ -n "$target" ]; then render "$target"; else for f in $(sources); do render "$f"; done; fi
# A full run also drops any PDF whose source was renamed or removed, so a stale copy can't be sent by mistake.
if [ -z "$target" ] && [ -d "$DIR/pdf" ]; then
  find "$DIR/pdf" -type f -name '*.pdf' | while read -r p; do
    base="$(basename "$p" .pdf)"; [ -f "$DIR/$base.md" ] || { rm -f "$p"; echo "removed stale $p"; }
  done
fi
