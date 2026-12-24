<!-- readme-standard: 2026-11-02 -->
<div align="center">

<img src="assets/banner.svg" width="100%" alt="my-template: a line climbs through eight numbered stops, maroon on dark navy, drasticstatic's own colours.">

<img src="assets/demo.svg" width="100%" alt="How a change travels: a draft, a rendered preview, a Promote that a person merges, then main; a tripwire between main and the public twin lights up, lets the change through and holds back one file.">

# my-template

**The path a new repository walks, laid out once.** Hooks, coordination lanes, private-to-public sync, proposals in every organisation's colour, onboarding kits and plain-language walkthroughs, for a fleet that people and AI helpers run together.

[![Use this template](https://img.shields.io/badge/Use_this_template-2ea44f?style=flat-square)](https://github.com/drasticstatic/my-template/generate)
[![License: MIT](https://img.shields.io/badge/License-MIT-1a1a2e?style=flat-square)](https://github.com/drasticstatic/.github)
![Updated](https://img.shields.io/badge/Updated-2026--11--18-1a1a2e?style=flat-square)
[![Lucid](https://img.shields.io/badge/Standard-Lucid-5c1a2b?style=flat-square)](./LUCID.md)
[![README standard](https://img.shields.io/badge/Standard-README-5c1a2b?style=flat-square)](./README-STANDARD.md)
[![Walkthrough deck](https://img.shields.io/badge/Walkthrough-deck-800020?style=flat-square)](./decks/my-template-walkthrough.marp.pdf)

**The families** (one colour per organisation, four shades each; [`TONES.md`](./proposals-template/TONES.md)):

![THEF](https://img.shields.io/badge/The_Holy_Earth_Foundation-amber-d97706?style=flat-square)
![PIR](https://img.shields.io/badge/Psychedelics_in_Recovery-purple-5b2bb5?style=flat-square)
![Psanctuary](https://img.shields.io/badge/Psanctuary_·_Ethereal_Offering-teal-0d9488?style=flat-square)
![Church](https://img.shields.io/badge/Psanctuary_Church-blue-2563eb?style=flat-square)
![ORG](https://img.shields.io/badge/O--R--G-emerald-059669?style=flat-square)
![Taylor'd](https://img.shields.io/badge/Taylor'd_Wraps-magenta-ec4899?style=flat-square)
![David](https://img.shields.io/badge/david--amaringo-rainbow-dc2626?style=flat-square)
![Lab desks](https://img.shields.io/badge/Lab_desks_serving_an_organisation-brass_on_slate-d9a441?style=flat-square)
![drasticstatic](https://img.shields.io/badge/drasticstatic's_own-maroon_on_navy-800020?style=flat-square)
![For](https://img.shields.io/badge/For-everyone%2C_the_same_slate-64748b?style=flat-square)

<img src="assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › `my-template` · public, a GitHub template · `main` is the working branch · its clean fork: [`my-template-clean`](https://github.com/drasticstatic/my-template-clean)

</div>

---

## <img src="assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. <img src="assets/icons-phosphor/route.svg" width="16" height="16" alt=""> **What this is.** Everything a new repository needs to begin well: hooks that sign every commit, coordination lanes, private-to-public sync, proposals, procedures, walkthroughs.
2. <img src="assets/icons-phosphor/users-round.svg" width="16" height="16" alt=""> **Who it is for.** Anyone starting a repository, on their own or with an AI helper. Press **Use this template**, or copy only the parts you want.
3. <img src="assets/icons-phosphor/door-open.svg" width="16" height="16" alt=""> **New to GitHub, the terminal or Claude Code?** Start at [**`START-HERE.md`**](./START-HERE.md): the road from a chat connector to your own computer, the rules for day one, and a first evening in ten steps, on Windows or macOS.
4. <img src="assets/icons-phosphor/footprints.svg" width="16" height="16" alt=""> **Do this first.** In a fresh clone, `sh scripts/install-hooks.sh` and then `sh scripts/scaffold-agent-sync.sh`. Then [walk the path](#-the-path), one stop at a time.
5. <img src="assets/icons-phosphor/pencil-line.svg" width="16" height="16" alt=""> **Writing a README?** [`README-STANDARD.md`](./README-STANDARD.md) is the living standard: a boilerplate to copy, a banner generator, a check.

---

## <img src="assets/icons-phosphor/route.svg" width="24" height="24" alt=""> The path

Follow it top to bottom the first time. After that, jump to the stop you need.

> **Rather see it on slides?** [`decks/my-template-walkthrough.marp.pdf`](./decks/my-template-walkthrough.marp.pdf) walks the same eight stops, then hooks and trailers, the AGENT-SYNC lanes, private → public sync, proposals and procedures in every organisation's colour, Gitmoji, and how a change travels: one deck for a new person and their helper ([source](./decks/my-template-walkthrough.marp.md), [html](./decks/my-template-walkthrough.marp.html)).

### <img src="assets/icons-phosphor/footprints.svg" width="20" height="20" alt=""> Stop 1 · Two commands, every clone

```sh
sh scripts/install-hooks.sh        # activate the commit-attribution hook
sh scripts/scaffold-agent-sync.sh  # create the right coordination lanes for this repo's visibility
```

Git refuses to version-control hooks on purpose, so a committed hook is inert until a human points the clone at it. And at the **start of every session**, before reading deeply or editing:

```sh
git pull --rebase --autostash
```

Several agents and a human push to these repos, including unattended ones. A stale clone fails at push time, after the work is done, when the tempting fix is a force-push that discards someone else's commit. `--autostash` makes this safe on a dirty tree. For every clone on the machine at once: `sh scripts/sync-local.sh` (it never pushes; [`scripts/README.md`](./scripts/README.md#sync-localsh--every-clone-on-this-machine-at-once)).

### <img src="assets/icons-phosphor/lock.svg" width="20" height="20" alt=""> Stop 2 · Decide visibility before the first commit

`AGENT-SYNC/` and `logs/` must never exist in a public repo, and un-publishing is not something deletion can do ([`AGENT-SYNC_PUBLIC/README.md`](./AGENT-SYNC_PUBLIC/README.md)). Private source with a public twin? Name the twin `<repo>-public-preview` and wire the sync at Stop 5.

### <img src="assets/icons-phosphor/scroll-text.svg" width="20" height="20" alt=""> Stop 3 · License, security, contributors, topics

Follow [`how-to-establish-cross_repo_CONTRIBUTORS_SECURITY_LICENSING.md`](https://github.com/drasticstatic/drasticstatic/blob/main/how-to-establish-cross_repo_CONTRIBUTORS_SECURITY_LICENSING.md) end to end: a real `LICENSE` in every public repo (the global `.github` fallback covers `SECURITY.md` and `CONTRIBUTING.md`, never `LICENSE`), a README license section that stays true on both halves of a private/public pair, and a description and topics via `gh repo edit`. A repository made from this template starts with this template's own [`LICENSE`](./LICENSE), which names drasticstatic: replace it with yours (the fill-in form is [`LICENSE.template`](./org-onboarding/community-files/LICENSE.template)). Then `CLAUDE.md` and `.github/dependabot.yml` for the stack, and a front door: [`README-STANDARD.md`](./README-STANDARD.md) has the boilerplate and the banner generator.

### <img src="assets/icons-phosphor/map.svg" width="20" height="20" alt=""> Stop 4 · Let the helpers read the map

Run `./scripts/init-graphify.sh` from the repo root (keyless; [`workflow-templates/GRAPHIFY_SETUP.md`](./workflow-templates/GRAPHIFY_SETUP.md)). Write `AGENTS.md` from [`org-onboarding/AGENTS.template.md`](./org-onboarding/AGENTS.template.md). Every commit then carries the footer in [`AGENT-SYNC/README.md`](./AGENT-SYNC/README.md).

### <img src="assets/icons-phosphor/globe.svg" width="20" height="20" alt=""> Stop 5 · Publish the safe half

Pick a sync model below (allowlist when most is private, exclude list when most is public) and copy it to `.github/workflows/`. Any new root-level path is classified in the same commit that introduces it.

### <img src="assets/icons-phosphor/pencil-line.svg" width="20" height="20" alt=""> Stop 6 · Proposals, in your colour

Copy [`proposals-template/repo/`](./proposals-template/repo/) into a private `proposals` repo. It opens with **000 Start here** (how a proposal reads, how to answer, how to bring your helper), renders a PDF on every push, keeps one child folder per site repo, and wears the organisation's family from [`TONES.md`](./proposals-template/TONES.md). [Why the markdown travels with the PDF.](./walkthroughs/MARKDOWN-BESIDE-PDF.md)

### <img src="assets/icons-phosphor/users-round.svg" width="20" height="20" alt=""> Stop 7 · People, and their helpers

[`walkthroughs/`](./walkthroughs/): joining an organisation, connecting Littlebird, Firecrawl, Google Drive, Wix and WordPress, security settings, secret scans, ultra runs, and [working with the fleet](./walkthroughs/WORKING-WITH-THE-FLEET.md) for a helper from outside it. [`org-onboarding/`](./org-onboarding/): the kit every organisation's `.github` carries, the **hook-in note** on the members' page, and the **`legal` repository** every organisation gets ([`LEGAL-REPO.md`](./org-onboarding/LEGAL-REPO.md)).

### <img src="assets/icons-phosphor/folder-lock.svg" width="20" height="20" alt=""> Stop 8 · A folder of repos

[`NESTED-REPOS-GUIDE.md`](./NESTED-REPOS-GUIDE.md): a lightweight git-tracked parent with git-ignored children, no submodules; how `pir`, `psanctuary`, `the-holy-earth-foundation` and `dappu` are laid out.

---

## <img src="assets/icons-phosphor/layers.svg" width="24" height="24" alt=""> What's in the box

| File / folder | What it does |
|---|---|
| `START-HERE.md` | The front door for a newcomer: the road from a chat connector to Claude Code in the terminal, the day-one safety rules, and the first evening in ten steps |
| `.githooks/commit-msg` | Enforces the commit-attribution footer; inert until `scripts/install-hooks.sh` runs |
| `.githooks/gitmoji-check.sh` | Warn-only hint for the commit subject (`:sparkles: feat(scope): subject`), called by `commit-msg`; the convention is [`GITMOJI.md`](./GITMOJI.md) |
| `AGENT-SYNC/` | Cross-agent coordination lanes — **private repos only** |
| `AGENT-SYNC_PUBLIC/` | Coordination safe to publish — the only lane a public repo gets |
| `logs/` | Chronological session timeline — **private repos only**, no public counterpart exists |
| `scripts/install-hooks.sh` | Points this clone at `.githooks/` (one-time, per clone) |
| `scripts/scaffold-agent-sync.sh` | Detects repo visibility and creates the correct lanes |
| `scripts/test-gitmoji.sh` | Tests for the gitmoji hint, and that the attribution check still rejects and passes exactly as before |
| `scripts/lay-pending-archive.sh` | Fleet sweep: lays an empty `pending-tasks_archive.md` beside each pending-tasks file, plus one pointer line (dry run by default) |
| `scripts/sync-claude-section.sh` | Fleet sweep: puts the marked "Pull requests and Promotes" block into CLAUDE.md files (dry run by default) |
| `scripts/make-banner.py` | Draws a repository's banner from a title, a subtitle and a colour family, unique and honouring reduced motion; also `--check` for a banner, `--check-readme` for a page, `--icons` to copy the icons a page names (Lucide, or Phosphor for maroon) |
| `scripts/sync-local.sh` | Pulls (`--rebase --autostash`) every local clone under `~/code`, `~/drasticstaticLabs`, `~/dappu`, `~/theholyearthfoundation` that is behind GitHub, and reports ahead/behind/dirty; never pushes |
| `scripts/to-phosphor.py` · `scripts/phosphor-map.tsv` · `assets/icons-phosphor/` | Two-tone Phosphor icons for a repository that is drasticstatic's own: the master set in maroon, the map from each Lucide name, and the script that turns a folder over without changing a filename |
| `README-STANDARD.md` | The living standard for a repository's front door: banner, *You are here*, badges, TL;DR, icons, *Suggest a change*, and a boilerplate to copy. Take it, improve it, tell us |
| `NUMBERING.md` | One scheme for every procedure and proposal: permanent IDs, reserved ranges so a template number can never collide, per-desk proposal numbers, front matter for a library; `catalog-docs.py --check` enforces it |
| `AGENT-ONBOARDING.md` | How other people's AI helpers meet our procedures: what files can only advise, what gates enforce, what each GitHub plan allows; the kit is in `sop-template/repo/` |
| `LUCID.md` | The fleet's clarity standard: plain words, an icon beside each idea, Mermaid where a picture explains the mechanism, and Mermaid drawn in every PDF |
| `ENTITIES.md` | How we speak of the divine (per house), of people (stewards), of organisations and of helpers ("we are all Alfred"); a draft we refine as we go |
| `NAMES-POLICY.md` | Names may be public, contents stay private; what never goes public on any list |
| `.github/dependabot.yml` | Grouped Dependabot version updates — npm + GitHub Actions |
| `workflow-templates/sync-public-allowlist.yml` | Sync private → public via **allowlist** (strict — everything private by default) — copy to `.github/workflows/` in your repo |
| `workflow-templates/sync-public-excludelist.yml` | Sync private → public via **exclude list** (open — everything public except named paths) — copy to `.github/workflows/` in your repo |
| `gitexporter.config.json` | **Deprecated** — kept as a documentation manifest of what is public. Do not run it; the sync workflows own this now |
| `scripts/deployTest.sh` | Deploy a dated static snapshot of a Vite app to a new GitHub Pages repo |
| `scripts/syncDocs.sh` | Selectively rsync documentation from a private repo to a public docs repo |
| `scripts/init-graphify.sh` | Deploy `.graphifyignore` + install the Claude Code hook (keyless graphify setup) |
| `branch-protection/ruleset.json` | GitHub branch protection ruleset — prevents force-push and deletion on `main` |
| `changelog-template/` | Astro content-collection scaffold for a public, browsable changelog site — private source, `dist/`-only public pair via the standard sync workflow |
| `proposals/` | my-template's own proposals, in the template's shape: `000-start-here` says what this repository is and how to suggest a change |
| `proposals-template/` | A ready-to-copy private `proposals` repo: plain-language proposals (TL;DR, itinerary, questions, decisions log) rendered to PDF on every push |
| `walkthroughs/` | Plain-language guides for people and their AI helpers: joining an org, connecting tools, keeping an org healthy |
| `walkthroughs-template/` | The shape every walkthrough follows: a skeleton guide, an index, the Lucide icons they name, and why `workflow-templates/` keeps GitHub's own folder name |
| `tutorials/` | Learn by doing: one task start to finish, with what you should see at each step; and the four shelves (SOP, proposal, walkthrough, tutorial) in one table |
| `tutorials-template/` | The shape every tutorial follows: a skeleton, an index and its icons |
| `scripts/lay-tutorials-shelf.sh` | Fleet sweep: lays a `tutorials/README.md` shelf beside each SOP location and reading room (dry run by default; `test-lay-tutorials-shelf.sh` is its self-test) |
| `startup/` | Start-up procedures you will forget: starting a Claude session in the right folder (the `claude` guard, `--here`, `/cd`), and Alfred-NIM through the local free-claude-code proxy |
| `sop-template/` | Procedures beside proposals: a ready-to-copy `ops-standard-operating-procedures` repository (`SOP-[Department]-[ID]-[name].md`, approved versions as tags) with the universal OPS and IT procedures |
| `org-onboarding/` | The onboarding kit every organization's `.github` carries: ONBOARDING.md, an AGENTS.md template, the advisory credit hook |
| `decks/` | The template walked through on slides (Marp source, html, pdf), brass on slate |
| `decks-template/` | A newcomer's welcome deck for any organisation: placeholders for its name, its four tone shades and its addresses, one `sed` to fill, two commands to render |

---

## <img src="assets/icons-phosphor/map.svg" width="24" height="24" alt=""> Find your way

| You are… | Start at |
|---|---|
| **brand new to GitHub, a terminal or Claude Code**, or the steward sitting beside someone who is | [`START-HERE.md`](./START-HERE.md), then [`walkthroughs/SET-UP-YOUR-COMPUTER.md`](./walkthroughs/SET-UP-YOUR-COMPUTER.md) (Windows and macOS, every command sourced) |
| **starting a new repo** | the two commands above, then the checklist |
| **a person joining an organisation we serve**, or their AI helper | [`walkthroughs/`](./walkthroughs/) (joining, connecting tools, keeping an org healthy) and [`org-onboarding/`](./org-onboarding/) (the kit every org's `.github` carries, the hook-in note, the `legal` repo) |
| **writing a proposal** | [`proposals-template/`](./proposals-template/): the shape, the 000 Start-here page, [`TONES.md`](./proposals-template/TONES.md) (one colour family per organisation, four shades each), and [why the markdown travels with the PDF](./walkthroughs/MARKDOWN-BESIDE-PDF.md) |
| **setting up a nested parent repo** (a folder of independent repos) | [`NESTED-REPOS-GUIDE.md`](./NESTED-REPOS-GUIDE.md) |
| **publishing a private repo's safe half** | the sync workflows below and [`AGENT-SYNC_PUBLIC/`](./AGENT-SYNC_PUBLIC/) |
| **welcoming someone to an organisation** | [`decks-template/`](./decks-template/): the welcome deck, filled in that organisation's colour |
| **starting Claude, or Alfred-NIM, and cannot remember how** | [`startup/`](./startup/README.md): a copy-paste block at the top of each page |
| **an AI helper reading this fleet** | [`AGENTS.md`](./AGENTS.md), then [`AGENT-SYNC/README.md`](./AGENT-SYNC/README.md) for the commit footer; from outside the fleet, [`walkthroughs/WORKING-WITH-THE-FLEET.md`](./walkthroughs/WORKING-WITH-THE-FLEET.md) |
| **writing a README** | [`README-STANDARD.md`](./README-STANDARD.md): the boilerplate, `scripts/make-banner.py`, and how to suggest a better way |
| **numbering a procedure or proposal** | [`NUMBERING.md`](./NUMBERING.md): who may issue which numbers, how to cite them, and what never changes |
| **letting someone else's AI helper in** | [`AGENT-ONBOARDING.md`](./AGENT-ONBOARDING.md): the honest answer, the layers, and the kit to copy |
| **learning a tool by doing**, or choosing which shelf a page belongs on | [`tutorials/`](./tutorials/README.md): the tutorials, and the four shelves (SOP, proposal, walkthrough, tutorial) |
| **bringing someone else's code in** (a tool, a proxy, a package) | [SOP-IT-900](./sop-template/repo/IT/SOP-IT-900-bringing-in-outside-code.md) (review, pin, scan, private copy), [SOP-IT-901](./sop-template/repo/IT/SOP-IT-901-antivirus-screening-of-outside-code.md) (the antivirus receipt) and the fork's front door, [`FORK-FRONT-DOOR.md`](./workflow-templates/FORK-FRONT-DOOR.md) |
| **keeping a second brain** | [`walkthroughs/THE-SECOND-BRAIN.md`](./walkthroughs/THE-SECOND-BRAIN.md): a private vault that is also a git repository, and how to start one; a transcript already gone: [SOP-IT-902](./sop-template/repo/IT/SOP-IT-902-salvaging-a-session-whose-transcript-is-gone.md) |
| **writing any page** | [`LUCID.md`](./LUCID.md) (how), [`ENTITIES.md`](./ENTITIES.md) (whom we name, and how), [`NAMES-POLICY.md`](./NAMES-POLICY.md) (what may be public) |

---

## <img src="assets/icons-phosphor/workflow.svg" width="24" height="24" alt=""> Workflow Patterns

### Sync to public repo — which model to use?

| Model | Use when | File |
|-------|----------|------|
| **Allowlist** | Most content is private; a small set is safe to publish | `sync-public-allowlist.yml` |
| **Exclude list** | Most content is public; a named set must stay private | `sync-public-excludelist.yml` |

Both use `git filter-repo --invert-paths` under the hood. The allowlist model adds a validation step that fails CI if an unclassified root-level path appears — forces an explicit privacy decision on every new file.

Whichever model a repo uses, **any new root-level entry must be classified in `sync-public.yml` in
the same commit that introduces it.** Under the allowlist model CI enforces this; under the exclude
list nothing will stop you, which is precisely why the habit has to be the same in both.

### gitexporter is deprecated

`gitexporter` was the original local path to a public preview. It is no longer used anywhere in this
fleet — **do not run `npx gitexporter`.** The GitHub Actions workflows own the pipeline end to end,
and a manual local export competing with them produces divergent history on the mirror.

`gitexporter.config.json` is retained deliberately, as a readable manifest of which paths are
intended to be public. Treat it as documentation, not as a tool.

### 🕰️ Public-facing changelogs & libraries

**[`changelog-template/README.md`](./changelog-template/README.md) is the single source of
truth** for this convention — same role `AGENT-SYNC/README.md` plays for attribution. 📋 It covers:

- The frontmatter schema (`title`, `date`, `priority`, `repo`, optional `org`) and the
  "confirmed-done + public-safe → straight to changelog" rule for
  `pending-tasks.md`/`PENDING-TASKS.md` files — no more internal holding sections once a project has
  a real changelog to land in.
- 🏢 **The org-vs-personal push-target split**, worth stating here too: a community/multi-owner
  GitHub org project pushes its public changelog repo *into that org*
  (`psychedelicsinrecovery/changelog-astro-public`, `theholyearthfoundation/changelog-astro-public` —
  both live 🌐), while a personal project pushes under personal `drasticstatic`, same as every other
  `-public-preview` pair.
- 🔒 Raw markdown never leaves the private repo — only the compiled Astro build does, via the same
  `sync-public-allowlist.yml` pattern every other private→public pair here uses.
- 📚 A richer pattern once a project outgrows one flat list: a repo-picker `/changelog`, a
  `/library` collection for deep technical write-ups, the project's own `README.md` rendered as the
  site's homepage, priority filter + search, prev/next by date, and Phosphor icons (`ph ph-*`) that
  work directly inside plain `.md` — no MDX required. All proven out on PIR's and THEF's live sites.

---

## <img src="assets/icons-phosphor/gift.svg" width="24" height="24" alt=""> Making Your Own Repo a Template

Once you've customised this scaffolding for your own use, you can share it the same way — mark your repo as a GitHub Template Repository so others get the green **"Use this template"** button too.

**Via GitHub CLI (one command):**
```bash
gh api repos/YOUR_USERNAME/YOUR_REPO --method PATCH --field is_template=true
```

**Via UI:** Repo → Settings → General → check **Template repository**

Then add this badge to your README (swap in your own repo URL):
```markdown
[![Use this template](https://img.shields.io/badge/Use_this_template-2ea44f?style=flat)](https://github.com/YOUR_USERNAME/YOUR_REPO/generate)
```

The `/generate` path takes visitors directly to the "create repo from template" screen — useful to link from docs, READMEs, or share with peers.

---

## <img src="assets/icons-phosphor/bot.svg" width="24" height="24" alt=""> Agent coordination and commit attribution

Every commit in this fleet carries a footer naming the agent, the harness, who ran the weights, and
which model:

```
Co-Authored-By: <Agent> · <Engine> · <Provider> [<Model>]                  # direct
Co-Authored-By: <Agent> · <Engine> · <Gateway> · <Provider> [<Model>]      # proxied
<Platform>-Session: <full session URL>
```

The reason is narrow and practical: when a commit later turns out to be subtly wrong, the first
useful question is which model produced it, and a footer that flattens every route into `Anthropic`
destroys that signal *silently*, because the line still reads correctly.

**[`AGENT-SYNC/README.md`](./AGENT-SYNC/README.md) is the single source of truth** for the field
definitions, the engine roster, and the coordination-lane convention. It is deliberately the only
copy — an earlier second copy in `scripts/README.md` went stale and spent a release teaching the
wrong thing. If you need to state the convention somewhere, link it instead.

The **subject line** has its own single source, [`GITMOJI.md`](./GITMOJI.md): one gitmoji in its
colon-alias form, then a conventional type, `:sparkles: feat(scope): subject`. That check only warns.

---

## <img src="assets/icons-phosphor/book-open.svg" width="24" height="24" alt=""> Related How-To Guides

Full setup walkthroughs live in the [`drasticstatic` profile repo](https://github.com/drasticstatic/drasticstatic):

- [`how-to-setup-GITEXPORTER.md`](https://github.com/drasticstatic/drasticstatic/blob/main/how-to-setup-GITEXPORTER.md) — GitExporter + sync-public.yml full pipeline
- [`how-to-establish-a-github-PROFILE-README.md`](https://github.com/drasticstatic/drasticstatic/blob/main/how-to-establish-a-github-PROFILE-README.md) — Profile README setup
- [`how-to-establish-cross_repo_CONTRIBUTORS_SECURITY_LICENSING.md`](https://github.com/drasticstatic/drasticstatic/blob/main/how-to-establish-cross_repo_CONTRIBUTORS_SECURITY_LICENSING.md) — Community health files at scale
- [`how-to-publish-react-APPS-to-ghPAGES.md`](https://github.com/drasticstatic/drasticstatic/blob/main/how-to-publish-react-APPS-to-ghPAGES.md) — CRA and Vite apps to GitHub Pages
- [`how-to-setup-BRANCH-PROTECTION-and-TOPICS.md`](https://github.com/drasticstatic/drasticstatic/blob/main/how-to-setup-BRANCH-PROTECTION-and-TOPICS.md) — Branch protection rulesets and GitHub topics via `gh api`

---

## <img src="assets/icons-phosphor/git-pull-request.svg" width="24" height="24" alt=""> Suggest a change

Noticed something wrong, or know a better way? Open an [issue](https://github.com/drasticstatic/my-template/issues) or a pull request against `main`; the lab steward reads them, and a person with the role merges with a merge commit so your name stays on it. Not on GitHub? Tell any steward you know, or your helper, in your own words.

<sub>The front door follows the living [README standard](./README-STANDARD.md). Copy it, improve it. MIT ([`LICENSE`](./LICENSE)); icons Phosphor duotone (MIT).</sub>

---

*Maintained by [drasticstatic](https://github.com/drasticstatic)*
