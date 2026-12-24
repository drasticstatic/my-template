<img src="assets/banner.svg" width="100%" alt="SOP template: an eight-sided figure draws itself and its corners arrive one by one, maroon on dark navy.">

# 📋 SOP template — procedures beside proposals, the ISO/IEEE way

**TL;DR:** a ready-to-copy `ops-standard-operating-procedures` repository. A **proposal** asks for a decision; a
**standard operating procedure (SOP)** says how an approved thing is done, step by step, so a person or
their helper can do it without the author in the room. Every fleet organisation gets one SOP repository
beside its `proposals`; the lab keeps a drafting desk per organisation (`-<org>`), and a public twin
(`-<org>-public`) carries only allowlisted procedures.

| | What's in [`repo/`](repo/) | |
|---|---|---|
| 🏠 | [`README.md`](repo/README.md) | The index: the SOP table by department, how an SOP is shaped, how versions are approved |
| 🚪 | [`AGENTS.md`](repo/AGENTS.md) · [`CLAUDE.md`](repo/CLAUDE.md) · [`START-HERE.md`](repo/START-HERE.md) · [`.github/PULL_REQUEST_TEMPLATE.md`](repo/.github/PULL_REQUEST_TEMPLATE.md) · [`helper-ack-check.yml`](repo/.github/workflows/helper-ack-check.yml) | The read-first list for any helper, and the check that fails a pull request without the acknowledgement line. Why, and what it cannot do: [`AGENT-ONBOARDING.md`](../AGENT-ONBOARDING.md) |
| 🌱 | [`_template/SOP-DEPT-000-template.md`](repo/_template/SOP-DEPT-000-template.md) | The skeleton to copy for each new procedure |
| 🧭 | [`OPS/`](repo/OPS/) · [`IT/`](repo/IT/) · [`GOV/`](repo/GOV/) · [`COM/`](repo/COM/) | Departments, one folder each; the universal procedures ship with the template (OPS-001…003, IT-001…003, GOV-001…002, COM-001) |
| 🎨 | [`assets/icons/`](repo/assets/icons/) | 79 Lucide icons (ISC), violet so they read in both GitHub themes; one beside each idea ([`LUCID.md`](../LUCID.md)) |
| 📄 | [`.github/workflows/pdf.yml`](repo/.github/workflows/pdf.yml) · [`scripts/render-pdfs.sh`](repo/scripts/render-pdfs.sh) | Every `<DEPT>/SOP-*.md` → `pdf/<DEPT>/SOP-*.pdf` (Letter) on push to `main`, committed by the Actions bot; the script is the local twin. Tone shades at the top of each (ships brass on slate). ` ```mermaid ` blocks are drawn as SVG first by [`scripts/mermaid-prerender.sh`](repo/scripts/mermaid-prerender.sh) (provenance in [`LUCID.md`](../LUCID.md)) |
| 🗺️ | [`LEGEND.md`](repo/LEGEND.md) · [`scripts/legend.sh`](repo/scripts/legend.sh) | Which repositories are protected, have `preview`, allow which merges, serve Pages, are public twins. Read-only generator; `--public-only` for anything visitors see |
| 🛡️ | [`.github/workflows/sync-public.yml`](repo/.github/workflows/sync-public.yml) · [`scripts/sync-allowlist.sh`](repo/scripts/sync-allowlist.sh) · [`PUBLIC-ALLOWLIST.txt`](repo/PUBLIC-ALLOWLIST.txt) | The public twin's sync: only allowlisted paths travel, through a deploy key, inert until the key exists. [`scripts/setup-lane-keys.sh`](repo/scripts/setup-lane-keys.sh) `<org>` makes that key (a person with the role runs it) |
| 🔎 | [`scripts/scan-public-lane.sh`](repo/scripts/scan-public-lane.sh) · [`scan-public-lane.selftest.sh`](repo/scripts/scan-public-lane.selftest.sh) · [`PUBLIC-ALLOWLIST-ATTESTED.txt`](repo/PUBLIC-ALLOWLIST-ATTESTED.txt) | The public-lane tripwire: every staged file is read (PDF words, office text) or attested by a person who opened it, or refused; `entity/ tax/ filings/ counsel/` never travel. [`PUBLIC-LANE-MEDIA.txt`](repo/PUBLIC-LANE-MEDIA.txt) lists folders whose pictures and fonts the lane publishes on purpose. Copies of the master in [`../scripts/`](../scripts/); the rule is written up in [`OPS/_fragments/tripwire.md`](repo/OPS/_fragments/tripwire.md) for SOP-OPS-003. Every copy in the fleet, with its commit: [`TRIPWIRE-COPIES.md`](TRIPWIRE-COPIES.md) |

## Naming: `SOP-[Department]-[ID]-[name].md`

`SOP-OPS-001-how-a-change-travels.md`, `SOP-IT-001-vpn-dns-resolver-stalls.md`, `SOP-GOV-001-board-reading-room-membership.md`.
Department codes: **OPS** (how work moves: branches, pull requests, publishing), **IT** (machines, networks, credentials, helpers),
**GOV** (membership, roles, approvals), **FIN** (money, treasury, reconciliation), **COM** (communications, sites). Three-digit IDs
per department, never reused. The file lives in its department's folder.

**Who may issue which number: [`NUMBERING.md`](../NUMBERING.md).** 001 to 099 are universal and come only from this template; 100 to 899 are the organisation's own; 900 and up are experiments and parked pages. The slug may change, the ID may not. Finished numbers go in [`RETIRED-NUMBERS.txt`](RETIRED-NUMBERS.txt) (universal) or the organisation's own [`repo/RETIRED-NUMBERS.txt`](repo/RETIRED-NUMBERS.txt).

## Versioning: tags are approvals

A procedure's text changes by pull request like anything else (`preview` → Promote → `main` where the repository uses
`preview`). An **approved** version is marked with a git tag and a GitHub Release: `v1.0.0` is the first approved set,
`v1.1.0` adds or revises a procedure, `v2.0.0` changes how the repository itself works. Until a tag exists, every SOP is
a draft and says so in its header. Tagging is an officer's action; a helper prepares the release notes.

## The header: one badge row

```markdown
![SOP](https://img.shields.io/badge/SOP-OPS--001-PRIMARY?style=flat-square)
![Status](https://img.shields.io/badge/Status-draft-DEEP?style=flat-square)
![Changed](https://img.shields.io/badge/Changed-2026--10--31-MID?style=flat-square)
![For](https://img.shields.io/badge/For-Stewards-64748b?style=flat-square)
```

The same recipe as the proposals template: the organisation's PRIMARY, DEEP and MID shades from
[`TONES.md`](../proposals-template/TONES.md), and the **For** badge in the shared slate `64748b` everywhere.

## Shape of an SOP

Purpose · Scope · Roles · Prerequisites · Steps (numbered, one action each, what you should see after each) ·
Verification · Troubleshooting (a table that grows) · Related (proposals and other SOPs) · Change log.

## Adopt it in five steps

1. **Copy** `repo/` (including the hidden `.github/`) into a folder named `ops-standard-operating-procedures`, `git init`, keep the universal SOPs.
2. **Rename** the index for your organisation; delete departments you do not need yet; set your tone's four shades at the top of `.github/workflows/pdf.yml` and `scripts/render-pdfs.sh`; fill in the placeholders in SOP-GOV-001 and the reading-room table in SOP-IT-002.
3. **Create the private repository and push** (an owner's action): `gh repo create <org>/ops-standard-operating-procedures --private --source . --push`. If the Actions tab says workflows are not being run, click **Enable Actions on this repository**; the first push to `main` then renders `pdf/`.
4. **Write your first own procedure** by copying `_template/` into its department folder with the next free ID **from 100 up** (`NUMBERING.md`); add it to the index.
5. **Tag `v1.0.0`** when the officers approve the set; from then on, a changed procedure is a new minor tag.

Or ask your AI helper: *"Read my-template/sop-template/README.md and set up an SOP repository for our organisation."*
