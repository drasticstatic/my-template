<img src="assets/banner.svg" width="100%" alt="Organization onboarding kit: a sun held by an open circle, waves drawing in beneath it, maroon on dark navy.">

# 🌱 Organization onboarding kit

**TL;DR:** the same welcome for every GitHub organization we look after, so every newcomer (and every
newcomer's AI helper) lands on solid, friendly ground.

| File | Where it goes | What it does |
|---|---|---|
| [`ONBOARDING.template.md`](ONBOARDING.template.md) | the org's `.github` repo as `ONBOARDING.md`, linked from the profile and from `CONTRIBUTING.md` | Welcomes members: invitation, two-factor login, connecting a helper, house rules, credit, who to ask |
| [`community-files/`](community-files/README.md) | the org's `.github` repo | The masters for `CONTRIBUTING.md`, `SECURITY.md`, `TRADEMARKS.md` and the plain-words licence note |
| [`AGENTS.template.md`](AGENTS.template.md) | each repository's root as `AGENTS.md` | The rulebook every AI helper reads |
| [`githooks/commit-msg.advisory`](githooks/commit-msg.advisory) | each repository as `.githooks/commit-msg` | Suggests the credit line and **never blocks**, so nobody needs `--no-verify` |
| [`githooks/pre-commit`](githooks/pre-commit) | each repository as `.githooks/pre-commit` | Runs the secret scan (ggshield), the one check that does stop a commit |

## Why it's shaped this way

- **Structure without friction.** The credit line keeps the history legible for anyone looking back, but a
  person or helper should never be stopped by it. Only real secrets stop a commit.
- **One rulebook, read by every tool.** Codex reads `AGENTS.md` natively, and Claude Code's `CLAUDE.md`
  points to it. Cursor and Cosmos are told to.
- **Honest in chat, careful in public.** People can think out loud with their helpers. The never-publish
  rule and the safety checks decide what reaches GitHub.

## The hook-in note

The members' page (`.github-private/profile/members-section.md`) opens with one purple
`> [!IMPORTANT]` box: **how to bring your AI helper in, in three steps**. It's the first thing a member
sees when signed in, so nobody has to hunt for it.

1. **Connect it to GitHub:** a link to [JOIN-AN-ORGANIZATION.md](../walkthroughs/JOIN-AN-ORGANIZATION.md),
   plus the one ChatGPT line (connect **GitHub** from the apps list).
2. **A first message to paste:** read the org's `ONBOARDING.md`, then the working repo's `AGENTS.md`, and
   say what it will do before changing anything.
3. **Ask in your own words:** every change goes to a pull request a person reviews.

Below it, a one-line `<sub>` note: an owner may need to approve the helper and choose its repositories,
plus the org's own public-safety line. Keep the green `[!TIP]` box for "What's happening" (proposals), so
the two colours always mean the same thing.

**When a person needs more:** write a `WELCOME-FOR-YOUR-HELPER.md` in `.github-private`, beside the
members' page, and name it first in step 2's prompt. THEF's (for Kenney's ChatGPT) is the model: TL;DR,
a word about names when two helpers share one, what to read in order, the house rules short, how to hand
answers back, which repositories the connector reaches and how an owner adds one, ready prompts, and a
plain-words table. Keep it in `.github-private`, not a site repo, so every helper finds it in one place;
leave a short "this has moved" page at any old address. The connector must reach `.github-private`
for the helper to read it.

## Every home's site: a give page and a window

Every home's front site gets both, from one data file, and the same rule before anything else: a way to give is shown
only if its owner publishes it on a public page of their own; where none is published, the place is kept and never reads
as an ask. A site with the arrival kit has both from [kit 1.8](../changelog-template/README.md); any other site takes them
from [`patterns/give-page-and-window/`](../patterns/give-page-and-window/README.md).

## Every new repository: merge commits only

GitHub starts every new repository with squash and rebase merging allowed, and has no organisation-wide default
to change that. Both erase the record of who made each commit (SOP-OPS-002). Right after creating a repository:

```sh
sh scripts/set-merge-methods.sh --fix <owner>/<repo>    # run from a clone of my-template
```

Check a whole organisation at any time with `--audit <owner>` (read-only). Exceptions, with their reasons, live in
`scripts/merge-methods-exceptions.txt`. Christopher's current table across every organisation is kept in the private
`mystarch_chief-of-staff` repository (`specs/MERGE-METHODS-LEGEND.md`).

## Rolled out

| Organization | `ONBOARDING.md` | Hook-in note | Notes |
|---|---|---|---|
| The Holy Earth Foundation | ✅ 2026-10-25 | ✅ 2026-10-29, for Kenney | Site repos carry `AGENTS.md` and the advisory hook at Genesis. `WELCOME-FOR-YOUR-HELPER.md` in `.github-private` |
| Psychedelics in Recovery | ✅ 2026-10-25 | ✅ 2026-10-29 | Anonymity first in its welcome |
| Psanctuary | ✅ 2026-10-25 | ✅ 2026-10-29 | |
| Psanctuary Church | ✅ 2026-10-25 | ✅ 2026-10-29 | |
| Octagon Religious Research Group | ✅ 2026-10-25 | ✅ 2026-10-29 | |
| Taylor'd Wraps | ✅ 2026-11-01 | not yet | |
| Wilson's Lawn Maintenance | ✅ 2026-11-04 | not yet | |
| TMade Alex | ✅ 2026-11-23 | ✅ 2026-12-03 | |
| RhebekahStar | ✅ 2026-11-23 | ✅ 2026-12-03 | |
| MarketAthlete | ✅ 2026-12-02 | ✅ 2026-12-03 | |
| FindYourFeathers | ✅ 2026-12-03 | ✅ 2026-12-03 | |
| Entheo Community | ✅ 2026-12-15 | ✅ 2026-12-17 | |
| The Entheos Project | ✅ 2026-12-22 | ✅ 2026-12-22 | |

Dates are each file's first commit on that organisation's `main`; "not yet" means no `WELCOME-FOR-YOUR-HELPER.md` was
found there on 2026-12-23. The folders these homes are cloned into are listed in
[`scripts/homes.txt`](../scripts/homes.txt).

## The repositories a home gets

The common set, as the homes held it on 2026-12-23. A home adds its own desks beside these.

| Repository | What it is |
|---|---|
| `.github` | the organisation's public face, and `ONBOARDING.md` |
| `.github-private` | the members' page and the helper's welcome, where one is written |
| `<org>.github.io` | the site |
| `brand-assets` | marks, colours, pictures |
| `calendar` | dates |
| `changelog-astro` and `changelog-astro-public` | the changelog's source and its public twin |
| `legal` | [private](LEGAL-REPO.md) |
| `ops-standard-operating-procedures` and `-public` | procedures and their public twin |
| `proposals` | proposals |
| `reading-room` and `reading-room-public` | documents to read, and what may be read by anyone |

See also: [walkthroughs/](../walkthroughs/) · [BUILD_YOUR_OWN_FLEET.md](../BUILD_YOUR_OWN_FLEET.md)

## The `legal` repository

Every organisation also gets one private repository named `legal` (entity, tax, filings, counsel, policies): the convention is in [LEGAL-REPO.md](LEGAL-REPO.md). Proposals ask; `legal` keeps.

**Access, tokens and membership.** Who reads what, what a personal access token is and is not, deploy keys against tokens, and the member-side steps for a team such as a board: [`ACCESS-AND-PATS.md`](./ACCESS-AND-PATS.md). Link it from an organisation's ONBOARDING page; a reader needs no token to read in a browser.
