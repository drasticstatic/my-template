<!-- readme-standard: 2026-11-02 -->
<div align="center">

<img src="assets/banner-readme-standard.svg" width="100%" alt="README standard: an arch of stones lights from both sides inward until its keystone is reached.">

# README standard: a front door for every repository

*Where you are, what this is, what to do first, and how to make it better. A living standard: copy it, improve it, send back what you learn.*

![Standard](https://img.shields.io/badge/Standard-README-800020?style=flat-square)
![Status](https://img.shields.io/badge/Status-living-5c1a2b?style=flat-square)
![Updated](https://img.shields.io/badge/Updated-2026--11--12-1a1a2e?style=flat-square)
[![Licence: MIT](https://img.shields.io/badge/Licence-MIT-1a1a2e?style=flat-square)](./LICENSE)
![For](https://img.shields.io/badge/For-Anyone_who_keeps_a_repository-64748b?style=flat-square)

<img src="assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › [`my-template`](./README.md) › `README-STANDARD.md` · public · `main` is the working branch

</div>

## <img src="assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. <img src="assets/icons-phosphor/door-open.svg" width="16" height="16" alt=""> **A README is a front door.** A stranger, or their AI helper, should know within ten seconds where they are, what this is, and what to do first.
2. <img src="assets/icons-phosphor/shapes.svg" width="16" height="16" alt=""> **Every front door is its own.** A banner that could only belong to this repository, with motion that stops for anyone who asked for less.
3. <img src="assets/icons-phosphor/list-checks.svg" width="16" height="16" alt=""> **Six parts, then whatever the repository needs:** banner, *You are here*, badges, TL;DR, icons, *Suggest a change*.
4. <img src="assets/icons-phosphor/wrench.svg" width="16" height="16" alt=""> **Two commands do the dull part:** `scripts/make-banner.py` draws the banner and checks the page. [Copy the boilerplate](#-the-boilerplate), fill it in, run the check.
5. <img src="assets/icons-phosphor/gift.svg" width="16" height="16" alt=""> **It is yours.** Take it for any repository, ours or not, with no need to ask. If you find a better way, [tell us](#-suggest-a-change) and the standard changes.

## <img src="assets/icons-phosphor/gift.svg" width="24" height="24" alt=""> Take it, and make it better

This page is not finished and is not meant to be. It is what the repositories here have learned so far about welcoming someone at the door, written so that you can use it tomorrow. Copy the boilerplate, copy the script, change the colours, throw away the parts that do not fit you. The words and the script are MIT; the icons are [Lucide](https://lucide.dev) (ISC). You do not need to credit us, though we would like to see what you made.

## <img src="assets/icons-phosphor/workflow.svg" width="24" height="24" alt=""> How a front door gets made

```mermaid
flowchart LR
  M[What does this<br/>repository mean?] --> B[make-banner.py<br/>or draw your own]
  B --> W[Fill in the<br/>boilerplate]
  W --> I[Copy the icons<br/>the page names]
  I --> C{"--check-readme"}
  C -->|a line says FAIL| W
  C -->|all ok| R[A person opens<br/>the page]
  R --> P[Commit on the<br/>working branch]
  P --> T[A public twin?<br/>Banner and icons travel too]
```

## <img src="assets/icons-phosphor/shapes.svg" width="24" height="24" alt=""> The six parts

### <img src="assets/icons-phosphor/sparkles.svg" width="20" height="20" alt=""> 1. A banner of its own

**Test: cover the title. Could this picture belong to another repository in the same house?** If so, it is not done. Choose the picture for what the repository *means*: a road for a method, a network for people who feed each other, an arch for a threshold. Colour says whose it is ([`TONES.md`](./proposals-template/TONES.md) has one family per organisation, or bring your own four shades). The shape says which one.

The rules, each learned by getting it wrong:

| Rule | Why |
|---|---|
| **Motion only inside** `@media (prefers-reduced-motion: no-preference)` | Outside that block every element sits in its finished state, so someone who asked for less motion, or a viewer that ignores CSS, sees the whole picture at once |
| **CSS animation, never `<animate>`** | SMIL ignores the reader's setting |
| **An opaque ground** | One file reads the same on GitHub's light and dark themes |
| **The words hold still** | A title that breathes is a title that is hard to read |
| **An intro that finishes, then at most two quiet loops** | An SVG in an `<img>` repaints on the main thread; a banner should not warm anyone's laptop. Blur and filters are the worst of it, so use none, and `steps()` keeps a loop near 12 frames a second |
| **System fonts, no links, no images, no script** | An SVG in an `<img>` cannot load anything anyway, and this is what lets it pass a public-lane tripwire |
| **Real `alt` text on the banner** | A screen reader cannot see inside an `<img>`, so say the name and the picture |

```sh
python3 scripts/make-banner.py --list    # the colour families and the pictures
python3 scripts/make-banner.py --title my-repo --subtitle "What it is, in one breath." \
        --kicker "Whose it is" --family teal --motif constellation --out assets/banner.svg
python3 scripts/make-banner.py --check assets/banner.svg
```

The same words always draw the same picture, and different words draw a different one (`--seed` gives you another roll). A banner drawn by hand is welcome, and often better: this repository's own [`assets/banner.svg`](./assets/banner.svg) is one. Hold it to `--check` all the same.

**Two house styles.** When the picture should say *the lab made this* before it says anything else, `--style` picks a whole look instead of a motif: **`waves` for a front door** (a sun held by an open circle, waves drawing in beneath it: a repository that is open and running) and **`seed` for a beginning** (thin threads leave one point and find each other: a repository that is an idea with somewhere to live, first drawn by hand in November 2026 for a seed that was not yet a spec). A style wears the lab's brass on slate unless `--family` or `--palette` says otherwise, so an organisation can begin in its own colours. **Maroon is drasticstatic's own** (`--family maroon`, or `ds`): a repository that belongs only to him wears it, on a ground of dark navy, with two-tone Phosphor icons; [`TONES.md`](./proposals-template/TONES.md) has the rule for which look goes on which repository. **`--motif proposal`** is the picture for a proposals repository: numbered pages settle on a desk, a thread climbs over them and a seal is pressed on the front page; `--labels` puts the real numbers on the pages, `--glyph` says whose seal it is, and on a lab desk `--accent` gives the seal the served organisation's hue. **`--motif chain`** draws linked blocks, for a blockchain repository; like `candles`, the shapes are illustration and never a real chain's data. **`--motif unbound`** draws a chain whose middle link has opened, its two ends lifting apart and light coming through the gap: for a repository about getting free. **`--subtitle ""`** lets a banner say only its name, when the picture already says the rest. `python3 scripts/make-banner.py --style seed --title my-repo --subtitle "What it will be, in one breath." --out assets/banner.svg`.

**Scenes.** When a recolour is not enough to say whose home this is, a scene gives the banner a small place of its own, with its own motion, and `--count` is still one mark for each thing counted. **`--motif house`**: a floor plan drawn in chalk, a room and a door for each, the doors swinging open, three fires lit in turn, a pilot light at the front door. **`--motif sheet`**: a photographer's contact sheet, a frame for each, exposed one by one, candles running across them (illustration, never data) and a grease-pencil ring round the last. **`--motif road`**: a road at night, a lamp for each (up to twelve) coming on from near to far, the faint stars coming out along the Milky Way, then first light. **`--motif prism`**: one beam enters a prism and leaves as a feather for each, every one its own colour. **`--motif lawn`**: a working day on a lawn: the sun comes up over a hedge, and a mower cuts a stripe for each, back and forth so they lie light and dark in turn, then parks where it finished. **`--motif rosette`**: a drafting compass draws one circle, then a circle for each around it, and where they meet a rosette appears; a light then walks the ring, one circle at a time. **`--light`** gives a scene its one small light of another colour (the pilot in `house`, the lamps in `road`). A scene is only ever asked for by name, so no banner drawn before the scenes changes. One home, one scene: a scene chosen for one organisation is not reused for another. `python3 scripts/make-banner.py --motif road --count 7 --family teal --light fef3c7 --title my-home --subtitle "Whose it is, in one breath." --out assets/banner.svg`.

**Playing again.** A README allows no script and no button, so a banner cannot be restarted by a click. **`--again 180`** makes its opening play again by itself every three minutes (60 to 900 seconds), by CSS alone: each mark plays, holds through a long still rest, and winds back just before its next turn, in the opening's own order. It lives inside the reduced-motion block, so a reader who asked for less sees the finished picture and nothing repeats. **`--again 180 --from banner.svg --out banner.svg`** does the same to a banner the script already drew, byte for byte as if it had been drawn with `--again`. A banner whose motion only loops (every hand-drawn one in the fleet) has no opening to play again and is left alone. For a real button, link the banner to a page on the home's own site (`replay/`, written by `scripts/make-replay.py`).

Where the home has that page, one centred caption line sits under the banner:

```html
<p align="center"><sub><a href="https://<org>.github.io/replay/">Play it again</a> · it also plays again by itself every three minutes</sub></p>
```

Keep the second half only when the banner was drawn with `--again 180`.

### <img src="assets/icons-phosphor/map-pin.svg" width="20" height="20" alt=""> 2. *You are here*

One line under the name. People arrive from a search result, a link in a chat, or a fork, with no idea what house they have walked into:

> **You are here:** The organisation › `repository` · private or public · the working branch · its twin, if it has one

If a private repository syncs to a public twin, write the line so it is true on both: *source `x` (private) → twin `x-public-preview` (public)*. A repository's name may be public; what is inside it may not ([`NAMES-POLICY.md`](./NAMES-POLICY.md)).

### <img src="assets/icons-phosphor/badge-check.svg" width="20" height="20" alt=""> 3. Badges that say something true

Two to six: what it is, its status, its licence, a link to the live thing. Static badges (`img.shields.io/badge/...`) work everywhere; a badge that reads a private repository through an API shows an error to everyone, so use static ones there. Use the family's colours, and the shared slate `64748b` for "For". A badge nobody would miss should go.

### <img src="assets/icons-phosphor/compass.svg" width="20" height="20" alt=""> 4. TL;DR

The first heading. Three to five lines: what this is, who it is for, and the one thing to do first. Lead with the answer; the detail can fold away in `<details>` further down ([`LUCID.md`](./LUCID.md)).

### <img src="assets/icons-phosphor/sparkles.svg" width="20" height="20" alt=""> 5. Icons, from the repository itself

One beside each idea: 24 on a heading, 16 inline, always `alt=""` because the words beside it already say it. They live in the repository's own `assets/icons/`, so they render on GitHub, in a PDF and on a public twin; never hot-link one. An organisation's repository wears Lucide in its own tone; a repository that belongs only to drasticstatic wears two-tone Phosphor in maroon ([`LUCID.md`](./LUCID.md)).

```sh
python3 scripts/make-banner.py --icons README.md --family teal     # copies each icon the page names, in the family's colour
python3 scripts/make-banner.py --icons README.md --family maroon   # the same, from the Phosphor set
python3 scripts/to-phosphor.py assets/icons                        # a folder already full of Lucide: same filenames, two-tone Phosphor
```

### <img src="assets/icons-phosphor/git-pull-request.svg" width="20" height="20" alt=""> 6. *Suggest a change*

Near the end. How someone who noticed something can tell you: an issue, a pull request against the working branch, and who decides. Say what to do if they are not on GitHub. A person who has found a mistake and cannot see where to put it will leave.

Everything after the TL;DR that the repository needs (setup, a table of what is in the box, how it deploys) is yours to arrange. **Improving a README you already have? Keep every true thing it says.** Put the front door on it; do not rewrite the house.

## <img src="assets/icons-phosphor/file-text.svg" width="24" height="24" alt=""> The boilerplate

Copy this to the top of `README.md`. Replace each `<ANGLE>`, delete what does not apply. Keep the first line: it is how a sweep finds what is already done.

````markdown
<!-- readme-standard: 2026-11-02 -->
<div align="center">

<img src="assets/banner.svg" width="100%" alt="<NAME>: <ONE SENTENCE SAYING WHAT THE PICTURE SHOWS>">

# <NAME>

*<WHAT IT IS, IN ONE BREATH>*

![Status](https://img.shields.io/badge/Status-<STATUS>-<PRIMARY>?style=flat-square)
[![Licence](https://img.shields.io/badge/Licence-<LICENCE>-<DEEP>?style=flat-square)](./LICENSE)
[![Live](https://img.shields.io/badge/Live-<SITE>-<MID>?style=flat-square)](<LIVE URL>)
![For](https://img.shields.io/badge/For-<WHO>-64748b?style=flat-square)

<img src="assets/icons/map-pin.svg" width="16" height="16" alt=""> **You are here:** <ORGANISATION> › `<REPOSITORY>` · <PRIVATE OR PUBLIC> · `<BRANCH>` is the working branch

</div>

## <img src="assets/icons/compass.svg" width="24" height="24" alt=""> TL;DR

1. <img src="assets/icons/sprout.svg" width="16" height="16" alt=""> **What this is.** <ONE LINE>
2. <img src="assets/icons/users-round.svg" width="16" height="16" alt=""> **Who it is for.** <ONE LINE>
3. <img src="assets/icons/footprints.svg" width="16" height="16" alt=""> **Do this first.** <ONE COMMAND OR ONE LINK>

<!-- whatever the repository needs goes here: start here, what is inside, how it deploys -->

## <img src="assets/icons/git-pull-request.svg" width="24" height="24" alt=""> Suggest a change

Noticed something? Open an [issue](../../issues) or a pull request against `<BRANCH>`; <WHO> reads them and a person with the role merges. Not on GitHub? <HOW ELSE TO REACH US>.

<sub>The front door follows the living [README standard](https://github.com/drasticstatic/my-template/blob/main/README-STANDARD.md). Copy it, improve it. <LICENCE LINE></sub>
````

## <img src="assets/icons-phosphor/globe.svg" width="24" height="24" alt=""> A public twin

A private repository whose README syncs to a public twin carries its pictures with it. `assets/banner.svg` and `assets/icons` must be on the twin's list, or the public page shows broken images. In an organisation's repository that list is an officer's to change ([`NAMES-POLICY.md`](./NAMES-POLICY.md), SOP-OPS-003), so ask rather than add. The tripwire [`scripts/scan-public-lane.sh`](./scripts/scan-public-lane.sh) reads a banner like any other file, and banners from `make-banner.py` pass it.

## <img src="assets/icons-phosphor/eye.svg" width="24" height="24" alt=""> A repository that is a website

When the repository is a site (the `Live` badge above links to it), the site itself carries **the cookie**: a small
drawing at the bottom left of every page that opens a card listing everything the site keeps on a visitor's device,
with one button that asks it to keep nothing, and that keeps nothing at all for a browser that sends Global Privacy
Control. The card says what is fetched from elsewhere ("Nothing", or each address), and where the site has a welcome,
a **Welcome** control in its foot and in the card opens it again. The files to copy, the ten rules and the check:
[`patterns/the-cookie/`](./patterns/the-cookie/README.md). The page's own way up and down, and how far it has been read:
[`patterns/up-and-down/`](./patterns/up-and-down/README.md).
For the site's owner, in plain words: [What a site remembers](./walkthroughs/WHAT-A-SITE-REMEMBERS.md).

## <img src="assets/icons-phosphor/scan-search.svg" width="24" height="24" alt=""> Images

**Images.** A banner or screenshot goes in at the size it is seen, not the size it was made: run `sh scripts/shrink-images.sh --check assets` before `git add`, and `sh scripts/shrink-images.sh <files>` when anything is over 2 MB (it resizes to 2500 px on the longer side, then quantises PNG with pngquant and re-saves JPEG at quality 80; `--no-quantise` for a photograph that must keep its colours). Nothing over 15 MB is ever committed or uploaded: that is the public-lane scanner's limit, so [`.githooks/pre-commit`](./.githooks/pre-commit) refuses it at commit time, the organisation template's [`image-size-check.yml`](./sop-template/repo/.github/workflows/image-size-check.yml) fails the pull request, and both print the pngquant line over 2 MB. The procedure an AI helper follows is the skill [`.claude/skills/compress-images.md`](./.claude/skills/compress-images.md). An SVG banner from `make-banner.py` is a few kilobytes and never meets either line.

<img src="assets/icons-phosphor/shield-check.svg" width="16" height="16" alt=""> **A `SECURITY.md` beside the README** says in one page why a clone is safe to fetch (nothing runs on clone or install, hooks only by hand, every public page read before it left), where to report a concern, and the honest limit of branch protection on a private repository: [`SECURITY.md`](./SECURITY.md) here, [`sop-template/repo/SECURITY.md`](./sop-template/repo/SECURITY.md) for an organisation's repository.

## <img src="assets/icons-phosphor/tags.svg" width="24" height="24" alt=""> The sign above the door: description and topics

The line under a repository's name on GitHub, and its topic tags, are what a search result and a profile show before
anyone opens the README. **Every repository gets both, set when it is created and checked whenever its README
changes:**

- **A one-line description** with a few fitting emojis, saying what the README's TL;DR says, in fewer words.
- **Its topics filled in.** GitHub allows up to 20 per repository: lowercase letters, numbers and hyphens, 50
  characters or fewer each.

```sh
gh repo edit <OWNER>/<REPOSITORY> --description "🧭 <WHAT IT IS, IN ONE LINE> 🌱"
gh repo edit <OWNER>/<REPOSITORY> --add-topic <topic-one>,<topic-two>,<topic-three>
```

For a public repository the description is public too, so it follows [*What a front door never says*](#-what-a-front-door-never-says) below.

## <img src="assets/icons-phosphor/shield-alert.svg" width="24" height="24" alt=""> What a front door never says

Secrets of any kind. Personal data, or anything about someone's family, health or legal matters. Filings. A person's account-security status. The contents of a private repository, when the page is public. A repository that publishes in costume keeps its costume in the banner and the alt text too. A picture of markets is illustration, never data.

## <img src="assets/icons-phosphor/list-checks.svg" width="24" height="24" alt=""> Before you call it done

```sh
python3 scripts/make-banner.py --check-readme README.md
```

- [ ] `--check-readme` prints no `FAIL`. It reads what a machine can; the rest of this list is for a person.
- [ ] Cover the title: the banner could only be this repository's.
- [ ] Opened on GitHub, in the light theme and the dark, with reduced motion on and off. (macOS: System Settings › Accessibility › Display › Reduce Motion.)
- [ ] A stranger knows within ten seconds where they are and what to do first.
- [ ] Every link and path opened, every command run, or marked untested.
- [ ] Everything true the old README said is still there.
- [ ] The repository's description and topics still match the page ([above](#-the-sign-above-the-door-description-and-topics)).

## <img src="assets/icons-phosphor/git-pull-request.svg" width="24" height="24" alt=""> Suggest a change

This is the part we most want used. Found a rule that is wrong, a better picture, a check the script should make, a banner of yours we should learn from?

1. <img src="assets/icons-phosphor/message-circle-question.svg" width="16" height="16" alt=""> **Open an [issue](https://github.com/drasticstatic/my-template/issues)** to talk it over, or
2. <img src="assets/icons-phosphor/pencil-line.svg" width="16" height="16" alt=""> **Send a pull request** against `main`, changing this page. A new picture goes in `MOTIFS` in `scripts/make-banner.py`, and `sh scripts/test-make-banner.sh` should still pass. A person with the role reads it and merges with a merge commit, so your name stays on it.
3. <img src="assets/icons-phosphor/bot.svg" width="16" height="16" alt=""> **An AI helper may do all of that up to the merge**, signed as [the attribution spec](https://github.com/drasticstatic/my-template/blob/main/AGENT-SYNC/README.md) says.

Not on GitHub? Tell any steward you know, or your helper, in your own words. A change lands in the table below with its date, and existing READMEs catch up the next time someone is in the room; nobody has to redo a front door for a small improvement.

| Date | What changed |
|---|---|
| 2026-11-02 | First version, drawn from the banners and READMEs the fleet made by hand |
| 2026-11-04 | *Images*: the 2 MB warning and 15 MB refusal (the scanner's limit), `scripts/shrink-images.sh`, the `pre-commit` image guard, `image-size-check.yml`, the `/compress-images` skill |
| 2026-11-04 | *Two house styles*: `--style waves` for a front door and `--style seed` for a beginning (the seed picture, first drawn by hand, is now a motif of its own) |
| 2026-11-05 | `--motif proposal` for every proposals repository, with `--labels`, `--glyph` and `--accent` |
| 2026-11-05 | *The unbound motif*: a chain whose middle link has opened; and `--subtitle ""`, a banner that says only its name |
| 2026-11-12 | *The sign above the door*: a one-line description with a few emojis and topics filled in (up to 20), set at creation and checked whenever the README changes |
| 2026-12-07 | *Scenes*: four motifs that are small places and not diagrams (`house`, `sheet`, `road`, `prism`), `--light` for a scene's one small light, and `--check` now warns when motion starts outside the reduced-motion block |
| 2026-12-08 | A constellation may hold up to 60 stars, so a home with more than thirty repositories still gets one star for each; thirty or fewer draw exactly as before |
| 2026-12-08 | Two more scenes, to choose from: `lawn` (stripes mown back and forth) and `rosette` (a compass, a circle, and a circle for each around it) |
| 2026-12-23 | *Playing again*: the caption line under a banner that has a `replay/` page |
| 2026-12-13 | *Playing again*: `--again SECONDS` (and `--from` for a banner already drawn) repeats an opening every few minutes, never under reduced motion; the lawn becomes a working day with a mower; the road's lamps stop at twelve; `make-replay.py` writes a home's `replay/` page |
| 2026-12-24 | *A repository that is a website*: up and down, in the cookie's card and on the page ([`patterns/up-and-down/`](./patterns/up-and-down/README.md)) |
| 2026-12-12 | *A repository that is a website*: the site carries the cookie ([`patterns/the-cookie/`](./patterns/the-cookie/README.md)) |

<sub>Related: [`LUCID.md`](./LUCID.md) (how a page reads), [`ENTITIES.md`](./ENTITIES.md) (whom we name, and how), [`NAMES-POLICY.md`](./NAMES-POLICY.md) (what may be public), [`proposals-template/TONES.md`](./proposals-template/TONES.md) (colours), [`GITMOJI.md`](./GITMOJI.md) (commit subjects). Icons: Phosphor duotone (MIT). Diagrams: Mermaid (MIT). Words and script: MIT.</sub>
