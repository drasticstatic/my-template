#!/bin/sh
# homes.sh: read the list of organisation homes (scripts/homes.txt, plus this machine's own list if there is one).
#
#     sh scripts/homes.sh folders    the folder names, one per line
#     sh scripts/homes.sh owners     the GitHub organisations, one per line
#     sh scripts/homes.sh roots      the home folders under $HOME that hold at least one repository, as full paths;
#                                    each listed home that does not is named in one line on stderr and left out
#
# This machine's own list: ~/.config/my-template/homes.local.txt (or the file FLEET_HOMES_LOCAL names), same shape.
# Read-only. Exit: 0 fine · 2 usage, or homes.txt is missing (a caller must not carry on with a silently shorter list).
set -u
here=$(cd "$(dirname "$0")" && pwd)
list="$here/homes.txt"
mine="${FLEET_HOMES_LOCAL:-$HOME/.config/my-template/homes.local.txt}"
[ -f "$list" ] || { echo "homes.sh: the list of homes is missing: $list" >&2; exit 2; }

rows() { # "folder organisation", comments and blank lines dropped, the first line for a folder wins
  { cat "$list"; if [ -f "$mine" ]; then printf '\n'; cat "$mine"; fi; } |
    awk '{ sub(/#.*/, ""); sub(/\r$/, "") } NF && !seen[$1]++ { print $1, (NF > 1 ? $2 : $1) }'
}

case "${1:-}" in
  folders) rows | awk '{ print $1 }' ;;
  owners) rows | awk '{ print $2 }' ;;
  roots)
    rows | while read -r folder owner; do
      d="$HOME/$folder"
      if [ ! -d "$d" ]; then echo "homes: $folder skipped, no such folder" >&2
      elif [ -z "$(find "$d" -maxdepth 4 -name node_modules -prune -o -name .git -print 2>/dev/null | head -n 1)" ]; then
        echo "homes: $folder skipped, no repositories yet" >&2
      else printf '%s\n' "$d"; fi
    done ;;
  *) echo "usage: sh scripts/homes.sh folders|owners|roots" >&2; exit 2 ;;
esac
