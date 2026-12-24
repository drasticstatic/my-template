#!/bin/sh
# setup-lane-keys.sh — create the deploy key that lets this private repository sync its public twin.
#
#   <org>/ops-standard-operating-procedures (private) → <org>/ops-standard-operating-procedures-public   (SOP_PUBLIC_DEPLOY_KEY)
#
# The fleet's lane-key pattern, one lane per repository: generate an ed25519 keypair, add the PUBLIC half to the public
# twin as a write-enabled deploy key, store the PRIVATE half as an Actions secret on this private repository, then delete
# both halves locally. Least privilege: the key can push to exactly one repository. No PAT is created. Needs `gh` signed
# in as an owner of the organisation, and both repositories already created on GitHub. Idempotent: re-running adds a
# fresh key and overwrites the secret; old keys can be pruned in the twin's Settings → Deploy keys. Until this has run,
# .github/workflows/sync-public.yml is inert (green, touches nothing).
#
# It changes GitHub, so a person with the role runs it:
#
#   sh scripts/setup-lane-keys.sh <org>
set -eu
[ $# -eq 1 ] || { echo "usage: sh scripts/setup-lane-keys.sh <org>" >&2; exit 2; }
ORG="$1"
PRIVATE_REPO="$ORG/ops-standard-operating-procedures"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT INT TERM
chmod 700 "$TMP"
STAMP="$(date +%F)"

one() {
  lane="$1"; repo="$2"; secret="$3"
  ssh-keygen -q -t ed25519 -N "" -C "$PRIVATE_REPO -> ${lane} lane sync (${STAMP})" -f "$TMP/$lane" </dev/null
  gh repo deploy-key add "$TMP/$lane.pub" -R "$repo" --allow-write --title "sync from $PRIVATE_REPO (${STAMP})"
  gh secret set "$secret" -R "$PRIVATE_REPO" < "$TMP/$lane"
  echo "✓ ${lane}: deploy key on ${repo}, secret ${secret} on ${PRIVATE_REPO}"
}

one sop-public "$ORG/ops-standard-operating-procedures-public" SOP_PUBLIC_DEPLOY_KEY

echo
echo "Deploy keys now on the public twin:"
gh repo deploy-key list -R "$ORG/ops-standard-operating-procedures-public"
echo
echo "Secrets on ${PRIVATE_REPO}:"
gh secret list -R "$PRIVATE_REPO"
echo
echo "Done. The next push to main that touches an allowlisted path will sync. To sync now:"
echo "  gh workflow run sync-public.yml -R ${PRIVATE_REPO}"
