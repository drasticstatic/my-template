#!/bin/sh
# pdf-footer.sh FORMAT TOP_BOTTOM SIDE: prints md-to-pdf's --pdf-options (JSON) with the fleet's footer on every page.
#   --pdf-options "$(sh scripts/pdf-footer.sh Letter 18mm 16mm)"
# The footer (my-template/proposals-template/TONES.md, "The footer on every printed page"):
#   left    the owner's main favicon, about 10 px, and "<owner> · <repository>"
#   centre  "page N of M"
#   right   "printed YYYY-MM-DD HH:MM ET", then the home's swatch, about 10 px, where the repository keeps one
# Owner and repository are read from the origin address of the repository this is run in, so a working copy in a folder
# of any name prints the right words. With no origin they are the clone's folder and the folder above it (an
# organisation's clones live in ~/<organisation>/). The owner is the GitHub organisation as GitHub shows it;
# drasticstatic's own repositories print "drasticstatic Labs".
# The favicon is assets/<owner>-favicon.svg (or .png) in the repository: a copy of the one on the owner's main site, kept
# here so a render needs nothing from anywhere else and GitHub's own runner can print it too. Where there is none the
# footer carries no picture; nobody draws one. FOOT_ICON names a file to use when the repository keeps no copy.
# The swatch is assets/<owner>-swatch.svg (or .png): a small colour sample of the home's tone, so a page carries the
# mark on the left and the tone on the right. A repository that keeps none prints the right corner as it always did.
# The colour is the tone's deep shade: TONE_DEEP (bare hex) when set, else slate. drasticstatic's own print in maroon
# 5c1a2b, because that family's deep is navy and reads as black. FOOT_COLOR, FOOT_OWNER and FOOT_REPO override.
# The same file in every printing repository: keep each equal to my-template/sop-template/repo/scripts/pdf-footer.sh.
set -eu
root="$(git rev-parse --show-toplevel 2>/dev/null || pwd)"
common="$(git rev-parse --git-common-dir 2>/dev/null || true)"   # the clone's own .git, also when this is a worktree
clone=""; [ -n "$common" ] && clone="$(dirname "$(cd "$common" && pwd)")"
FOOT_ROOT="$root" FOOT_CLONE="$clone" FOOT_URL="$(git remote get-url origin 2>/dev/null || true)" \
FOOT_STAMP="printed $(TZ=America/New_York date '+%Y-%m-%d %H:%M') ET" \
python3 -I - "${1:-Letter}" "${2:-18mm}" "${3:-16mm}" <<'PY'
import base64, html, json, os, re, sys
fmt, tb, side = sys.argv[1:4]
env = os.environ
owner = repo = ""
parts = [p for p in re.split(r"[/:]", re.sub(r"(\.git)?/*$", "", env["FOOT_URL"].strip())) if p]
if len(parts) >= 2:
    owner, repo = parts[-2], parts[-1]
elif env["FOOT_CLONE"]:  # no origin: the clone's folder, and the folder above it
    repo = os.path.basename(env["FOOT_CLONE"])
    owner = os.path.basename(os.path.dirname(env["FOOT_CLONE"]))
else:  # not a repository at all: the folder's name
    repo = os.path.basename(env["FOOT_ROOT"])
owner = env.get("FOOT_OWNER") or owner
repo = env.get("FOOT_REPO") or repo
own = owner.lower() == "drasticstatic"
words = " &middot; ".join(html.escape(w) for w in ("drasticstatic Labs" if own else owner, repo) if w)
assets = os.path.join(env["FOOT_ROOT"], "assets")
kept = {n.lower(): n for n in os.listdir(assets)} if owner and os.path.isdir(assets) else {}


def keeps(what):
    """assets/<owner>-<what>.svg, else .png, where the repository keeps one; else nothing."""
    for ext in (".svg", ".png"):
        name = kept.get((owner + "-" + what + ext).lower())
        if name:
            return os.path.join(assets, name)
    return ""


def picture(path):
    kind = "image/png" if path.lower().endswith(".png") else "image/svg+xml"
    return "<img src='data:%s;base64,%s' style='width:10px;height:10px'>" % (kind, base64.b64encode(open(path, "rb").read()).decode())


icon = keeps("favicon")
if not icon and os.path.isfile(env.get("FOOT_ICON", "")):
    icon = env["FOOT_ICON"]
img = picture(icon) if icon else ""
swatch = keeps("swatch")
shade = env.get("FOOT_COLOR") or ("5c1a2b" if own else env.get("TONE_DEEP")) or "334155"
if not re.fullmatch(r"[0-9a-fA-F]{3,8}", shade):
    shade = "334155"
stamp = html.escape(env["FOOT_STAMP"])
right = "<span style='text-align:right;white-space:nowrap'>%s</span>" % stamp
if swatch:  # the time, then the swatch, both against the right edge
    right = ("<span style='display:flex;align-items:center;justify-content:flex-end;gap:5px;white-space:nowrap'>"
             "<span>%s</span>%s</span>") % (stamp, picture(swatch))
foot = ("<div style='width:100%%;box-sizing:border-box;font-size:7px;color:#%s;font-family:Helvetica,Arial,sans-serif;padding:0 %s;"
        "display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);align-items:center'>"
        "<span style='display:flex;align-items:center;gap:5px;white-space:nowrap'>%s<span>%s</span></span>"
        "<span style='text-align:center;padding:0 8px'>page <span class='pageNumber'></span> of <span class='totalPages'></span></span>"
        "%s</div>") % (shade, side, img, words, right)
print(json.dumps({"format": fmt, "printBackground": True, "displayHeaderFooter": True, "headerTemplate": "<span></span>",
                  "footerTemplate": foot, "margin": {"top": tb, "bottom": tb, "left": side, "right": side}}))
PY
