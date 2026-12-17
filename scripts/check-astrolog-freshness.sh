#!/bin/sh
# check-astrolog-freshness.sh: is a home's public AstroLog older than its source?
#   sh scripts/check-astrolog-freshness.sh              check every home below
#   sh scripts/check-astrolog-freshness.sh OWNER ...    check only these organisations
#
# For each home, compares the entries on `main` of OWNER/changelog-astro (the source: changelog/*.md, not drafts/) with
# the entries the twin's live page lists (https://OWNER.github.io/changelog-astro-public/changelog and its group
# pages, read with curl). One line per home:
#   level                       every source entry is on the live page
#   behind by N (since DATE)    N source entries are missing live; DATE is the oldest missing entry's date
#   not public yet              no twin repository, or its page does not answer (not an error)
#   unreadable                  the source could not be read (gh failed): the only line that makes the exit code 1
# An entry that stays missing is usually one the build refused: from Dec 15, 2026 an entry without `time: "HH:MM"`
# stops the build (`python3 scripts/check-entry-times.py` in the changelog-astro finds it).
#
# Read-only. Uses `gh api` (whatever login gh already has; no token is read or written here), curl, and python3's
# standard library. Nothing is cloned, written or pushed.
# Exit: 0 every home level or not public yet, 3 at least one home is behind, 1 a source was unreadable.
#
# How the vault's daily check can call it (the vault's session decides; this script changes nothing there):
#   sh ~/code/my-template/scripts/check-astrolog-freshness.sh > "$OUT"; rc=$?
#   then put the lines that do not end in "level" or "not public yet" in the day's note, and treat rc 3 as "something is
#   behind" and rc 1 as "a check could not run". It takes about twenty seconds (one gh call and a few curl calls per home).
set -u
HOMES="MarketAthlete TMadeAlex RhebekahStar FindYourFeathers Octagon-Religious-Research-Group-ORG psychedelicsinrecovery psanctuary psanctuarychurch theholyearthfoundation taylordwraps WILSONSLAWNMAINTENANCE"
[ $# -gt 0 ] && HOMES="$*"
GH="${GH:-gh}"
rc=0

for o in $HOMES; do
  lc="$(printf '%s' "$o" | tr 'A-Z' 'a-z')"
  base="https://$lc.github.io/changelog-astro-public"
  src="$($GH api "repos/$o/changelog-astro/contents/changelog?ref=main" --jq '.[] | select(.type=="file") | .name' 2>/dev/null)" || src=""
  if [ -z "$src" ] && ! $GH api "repos/$o/changelog-astro" >/dev/null 2>&1; then
    printf '%-40s unreadable (source repository not read)\n' "$o"; rc=1; continue
  fi
  page="$(curl -sL --max-time 25 -w '\n%{http_code}' "$base/changelog" 2>/dev/null)"
  code="$(printf '%s' "$page" | tail -n 1)"
  if [ "$code" != "200" ]; then
    printf '%-40s not public yet\n' "$o"; continue
  fi
  body="$(printf '%s' "$page" | sed '$d')"
  live="$body"
  for g in $(printf '%s' "$body" | grep -oE 'href="/changelog-astro-public/changelog/[^"/]+"' | sed 's/.*changelog\///; s/"//' | sort -u); do
    live="$live
$(curl -sL --max-time 25 "$base/changelog/$g" 2>/dev/null)"
  done
  line="$(SRC="$src" LIVE="$live" python3 -I -c '
import os,re
src=[n[:-3] for n in os.environ["SRC"].split() if re.match(r"^\d{4}-\d\d-\d\d-.*\.md$",n)]
live=set(re.findall(r"\d{4}-\d\d-\d\d-[a-z0-9-]+",os.environ["LIVE"]))
miss=sorted(s for s in src if s not in live)
if not src: print("level (no entries yet)")
elif not miss: print("level (newest "+max(src)[:10]+", "+str(len(src))+" entries)")
else: print("behind by "+str(len(miss))+" (since "+miss[0][:10]+"; newest source "+max(src)[:10]+")")
')"
  printf '%-40s %s\n' "$o" "$line"
  case "$line" in behind*) [ "$rc" -eq 0 ] && rc=3 ;; esac
done
exit $rc
