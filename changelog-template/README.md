# 🌌 AstroLog and the arrival kit

**TL;DR:** two things that work together for any community or foundation on GitHub:
- **AstroLog:** a public-safe changelog site. Write a markdown entry, and a calm, searchable page appears;
  private source never leaves the private repo.
- **The arrival kit:** one stylesheet and one script per organisation, which welcomes every visitor the
  same gentle way across all of its sites: their light, their motion, a welcome guide, search, who made
  what, and a way to give.

**In use by:**
- Psychedelics in Recovery
- The Holy Earth Foundation
- Octagon Religious Research Group
- Psanctuary and Psanctuary Church

**Kit version:** 1.8.0.

---

## ✨ A 60-second tour

| | What a visitor finds | Where it comes from |
|---|---|---|
| 🌗 | **"Choose how you arrive":** a first-visit welcome to pick light, motion and contrast. It respects the OS's own reduced-motion and contrast wishes | `arrival/arrival.js` |
| 🗣️ | **"Your language · Tu idioma":** with two or more languages, the welcome opens with a door per language, each in its own words. The kit speaks Spanish, Portuguese, French and German out of the box, and says honestly which words aren't translated yet | `arrival/i18n/` |
| 🧭 | **A welcome guide:** what the site is, how to search, who made the changes, where the community talks | `arrival/arrival.js` |
| 🔎 | **Press `/` to search** everything, across the portal and its AstroLog | `search.json` from each site |
| 🧑‍🤝‍🧑 | **Real faces:** contributor avatars, and personal emails are never hashed into a page | `<arrival-avatar>` |
| 📖 | **Reading mode**, **what's new since your last visit**, and **the ledger**: a calm record of public commits, labelled by priority and by which AI helped | `arrival/ledger/` |
| 🌠 | **A star chart** of every site in the family, and designed **social cards** for each entry | `arrival/astro/`, `arrival/og/` |
| 💛 | **Give, gently:** crypto giving through Reown with a QR for phones, receipts and tax notes, and a pledge of support. Nothing appears until an org has real addresses | `arrival/give/`, `arrival/pledge/` |
| 🦶 | **One footer everywhere**, with Donate and the welcome guide always present. From 1.8, Donate opens the donate page's words as a window | `arrival/arrival.css` |
| 🍪 | **What the site remembers:** the small cookie at the bottom left of every page of your site opens a card that lists everything the site keeps on a visitor's device, and one button that asks it to keep nothing. With a browser's Global Privacy Control switched on, a site built this way stores nothing. From kit 1.6 the kit obeys that answer, and each site's welcome opens on its own first visit. From 1.7, **Welcome** in every footer, Menu and welcome guide opens "Choose how you arrive" again | [`patterns/the-cookie/`](../patterns/the-cookie/README.md), `arrival/arrival.js` |

## 🚀 Adopt it in five steps

1. **Copy a working site, not the parts.** Start from an existing AstroLog (for example
   `theholyearthfoundation/changelog-astro`) rather than assembling the template by hand.
2. **Write entries** with the frontmatter in [docs/REFERENCE.md](docs/REFERENCE.md) (title, date, priority,
   TL;DR). The commit-priority emoji (🚨 🔥 ⚡ 🍃) shows up as a badge in the ledger.
3. **Describe your org once** in [`arrival/org.example.js`](arrival/org.example.js): name, colours, the
   steps of the welcome guide, contact, giving. Copy `arrival.js` and `arrival.css` to
   `<org>.github.io/arrival/` **unchanged**; every customisation is configuration.
4. **Publish safely** with the private→public sync
   ([`../workflow-templates/sync-public-allowlist.yml`](../workflow-templates/sync-public-allowlist.yml)):
   the site builds, the source is stripped, and only the finished HTML reaches the public repo.
5. **Verify** with the `arrival/verify*.example.mjs` scripts (keyboard, contrast, storage blocked,
   reduced motion) before you announce it.

| Folder | What's inside |
|---|---|
| [`arrival/`](arrival/) | The kit: `arrival.js`, `arrival.css`, `org.example.*`, giving, pledge, ledger, social cards, portal pages, verify scripts |
| [`arrival/astro/`](arrival/astro/) | Astro pieces for an AstroLog: base layout, search and feeds, the map, the ledger page |
| [`arrival/docs/`](arrival/docs/) | Roadmap and sustainability page templates |
| `content.config.ts`, `index.astro`, `[slug].astro` | The content-collection pattern: markdown in, pages out |

## 🗣️ Languages (kit 1.5)

**Turn it on** with two keys in `org.js`. Without them the kit is exactly 1.4: English only, no new step.

```js
languages: { list: [{ id: "en", name: "English" }, { id: "es", name: "Español" }], start: "en" },
i18n: { es: { reviewed: false, text: { "Get involved": "Participa" }, words: { enter: "Entrar" } } },
```

- **Which language comes first.** `start: "en"` (or any listed id) opens every visitor in that
  language, with the others one tap away in the welcome's first row. `start: "browser"` follows the
  visitor's browser instead. The family's sites are English first (`start: "en"`); a site whose people
  mostly speak another language starts in it.
- **The kit's own words** (the welcome, drawer, guide, search, giving and pledge) come from a pack
  in `arrival/i18n/`: Spanish (`es.js`), Portuguese (`pt.js`), French (`fr.js`) and German (`de.js`).
  A pack loads only for a visitor who chooses its language. Any other id works too: add
  `i18n/<id>.js`, and `node arrival/verify-i18n.mjs` checks that every pack carries every word. All
  four ship with `reviewed: false`, until someone who speaks the language as their own has read it.
- **An org's own words** go in `i18n.<lang>`: `text` swaps any string from `org.js` by exact match;
  `modes` and `motions` rename by id; `config` merges over `org.js`. That includes the org's own
  `words` overrides (its "Enter ORG", its search tip): a translated one wins over the kit's generic
  pack word.
- **Static page markup stays as written.** A footer bar or hero written straight into the HTML isn't
  in `org.js`, so the honest content note covers it.
- **Three honest tiers for page content:**
  1. A site with real translated pages gives `languages.route`. The kit takes visitors to the twin
     page and adds `hreflang`.
  2. Otherwise the page keeps its words. One quiet line says so ("Menús en español; las palabras de
     esta página siguen en inglés por ahora") in the welcome and the drawer, once per visit as a note,
     and wherever a page puts `<arrival-langnote>`. No machine-translation widget.
  3. Names and marks carry `translate="no"`.
- **Reviewed, not assumed.** A pack ships with `reviewed: false`, and the kit shows a small "Traducción en
  revisión" until the org's own people read it and set `reviewed: true`.
- **An open invitation.** Under that mark, in any language but English, one quiet line asks for help:
  "Spot a better way to say something? If you can help with translation, please *reach out*…" The link
  opens the org's contact window (`contact`), or else follows `org.home`. The words are `helpTranslate`
  (with a `{reachOut}` slot) and `helpReachOut`: each pack carries its own, and an org re-voices them in
  `i18n.<lang>.words`.
- `<html lang>` keeps describing the page's own words. The kit's menus and dialogs carry their own
  `lang`, so a screen reader voices each part in its own language. `data-lang` on `<html>` holds the
  choice.

## 🧪 The practice wallet (kit 1.5.1)

**TL;DR:** visitors without a wallet can still feel how the pledge works. Beside "Connect a wallet" sits
**"Try it with a practice wallet"**: a throwaway key made in their tab, just for signing practice.
Nothing is sent, and nothing is saved.

- **Ephemeral:** the key is made with the same pinned @noble code that checks signatures, held in
  memory only, and wiped on "End practice", reload or close. There's no storage of any kind.
- **Signs, and nothing else:** it signs the pledge exactly as `personal_sign` does, and the normal
  check verifies it. It never loads the wallet layer, so there's no AppKit and no RPC, and it can't
  send a transaction.
- **Clearly practice:** "(practice)" on the sign button, its own "✓ Signed. This is exactly what a
  real wallet does" panel, and no "Copy my signed pledge". Its address and signature are never shown.
- **A real wallet wins:** connecting one ends the practice.
- **On by default** wherever the pledge is. `pledge: { practice: false }` hides it. Its words are in
  every language pack.

## 🎁 The practice gift (kit 1.5.2)

**TL;DR:** giving sends real money, so its practice is a simulation, never a send. Beside "Connect a
wallet" sits **"Try a practice gift"**. It walks through the real steps, and nothing in it is real.

1. **Choose an amount:** quick picks or any amount, and the network if the org lists more than one.
2. **What your wallet would show:** a wallet-shaped card with a dashed edge and a PRACTICE stamp. It
   shows the amount, the network, and the fee's honest note (the network sets it when you send). The
   recipient is **the org's name only**: no address is ever shown or invented. If the org hasn't
   published one yet, the card says so.
3. **Approve or decline (practice):** approving ends with *"✓ This is what a real gift looks like.
   Nothing was sent"* and a receipt stamped PRACTICE (transaction: none). Declining ends with *"You
   declined. Nothing was sent"*, which is exactly what a real wallet does.

- **Nothing real:** no wallet, no key, no provider, no RPC and no storage. The amount lives in the
  dialog only, and closing it forgets everything. The real give path is untouched.
- **On by default** wherever the give section is. `give: { practice: false }` hides it. Its words
  are in every language pack.

## 🍪 What the site remembers (kit 1.6)

**TL;DR:** the small cookie at the bottom left of every page of your site opens a card that lists
everything the site keeps on a visitor's device, and one button that asks it to keep nothing. With a
browser's Global Privacy Control switched on, a site built this way stores nothing. The cookie is its
own small pattern ([`patterns/the-cookie/`](../patterns/the-cookie/README.md)); from 1.6 the kit obeys it.

1. **The answer.** The cookie keeps the one word "no" under `<storage.key>:remember` (or
   `storage.answer` in `org.js`). While it stands, or while the browser sends Global Privacy Control
   (`navigator.globalPrivacyControl`), the kit clears what it kept (its key, `:visits`, `:langnote:*`),
   keeps nothing more, reads no legacy key, and every visit starts from the org's defaults. The
   splash's fine print then says *"For this visit only"*. `Arrival.keeps()` says which it is.
2. **A welcome per site.** The splash opens on the first visit to **each** site that wears the kit
   (`data-arrival-site`), so having seen the portal never hides the AstroLog's welcome, or the other way
   round. The choices stay shared. Someone who chose before 1.6 counts as having seen every welcome.
3. **Once a visit, with nothing kept.** With the answer or the signal, the splash is offered on the first
   page of a visit (reached from another address, not a reload) and never forced twice in one visit.

- **Nothing new to configure.** A 1.5 `org.js` keeps working; copy `arrival.js` and the four
  `i18n/*.js` packs (one new word, `notSaved`) to the portal unchanged. Every page that loads the kit
  from the portal by full URL (an AstroLog, a desk) gets 1.6 the moment the portal does.
- **The site's own list** names the kit's items: `<storage.key>`, `<storage.key>:visits`, and
  `<storage.key>:langnote:*` where there is more than one language. `check-remembers.py` reads the key
  from `org.js` and fails if one is missing or the kit is older than 1.6.0.

## 🚪 Welcome, always (kit 1.7)

**TL;DR:** "Choose how you arrive" opens again at any time, without a private window: **Welcome** in the footer, the
More dropdown and the Menu, a link in the drawer, a button in the welcome guide's first step, and the Welcome button in
the cookie's card. And every visitor meets each welcome once more, once, after 1.7 goes live.

1. **Once more for all.** The kit keeps a round beside the welcomes seen (`ROUND` in `arrival.js`, now 2). A visitor
   from an older round has seen no welcome yet, so each site's welcome opens once more, then is remembered as before.
   Their light, motion and language stay as they chose them. Raise `ROUND` to do it again.
2. **Welcome, everywhere the kit draws a footer or a menu:** an essential beside Donate and the welcome guide
   (`ARRIVAL.essentials.welcome`, `false` opts out; `splash: false` leaves it out too). A site's own dock or foot strip
   adds one link: `<a href="#arrive" data-arrival-open="splash">Welcome</a>`. `#arrive` in an address opens it too.
3. **The guide leads back.** The welcome guide's first step ends with a *Choose how you arrive* button and one line
   saying where Welcome is; from 1.7.1 its last step does too, so a reader who finishes the tour meets it again.
4. **The fine print is true after "no".** The drawer's and the splash's fine print say *For this visit only* while the
   site keeps nothing, and change the moment the cookie's answer changes.

- **Nothing new to configure.** Copy `arrival.js`, `arrival.css` and the four `i18n/*.js` packs (four new words each)
  unchanged. Every page that loads the kit from the portal by full URL gets 1.7 the moment the portal does.
- `check-remembers.py` fails a site whose kit is older than 1.7.0.

## 💛 A page and a window for giving (kit 1.8)

**TL;DR:** an organisation that has a donate page has a donate window too. Donate, in the foot of every page, opens the
page's own words over whatever a visitor is reading. Both come from one block, `ARRIVAL.donate` in `org.js`.

**The rule, first.** A way to give is written only if its owner publishes it on a public page of their own, and a person
has read that page and noted it with the day. No helper supplies, invents or guesses a wallet address, a payment handle,
a payment link or a code. Where the owner publishes none, the place is kept and says so, and never reads as an ask.

1. **They cannot differ.** One function draws the page (`<arrival-donate>`) and the window, from the same block.
2. **The link stays a link.** Without JavaScript, or in a new tab, Donate opens the page. On the donate page it stays there.
3. **The window** is the kit's own dialog: Tab stays inside, Escape and Close shut it, and the keyboard goes back to the
   link. It keeps nothing.
4. **A wallet** is opened on the page: *Connect a wallet*, pressed in the window, goes there first.
5. **Nothing new to configure.** Copy `arrival.js` unchanged. `donate: { window: false }` leaves only the page. Any
   element with `data-arrival-open="donate"` opens the window.
6. **A home that has a window file of its own** (`give-window/give-window.js`, with its words in `donate.window`) keeps
   it: the kit sees those words and stands back, so one press never opens two windows. To move to the kit's, take out
   `donate.window` and the script tags together.

**A home without the kit** (a business, or one person's site) gets the same pair from
[`patterns/give-page-and-window/`](../patterns/give-page-and-window/README.md).

## 🐇 Down the rabbit hole

Curious how all of this came to be? Every wave, every gotcha, every porting checklist and every decision is
kept word for word in **[docs/JOURNEY.md](docs/JOURNEY.md)**: from the first two AstroLogs (2026-09-23) to
the splash, the giving pages and the languages that grew from them.

Sites built with the kit can point their developers here with a quiet **"How this site was made"** link,
as I Am One Self does in its footer Navigator.

## 📚 More

- [docs/REFERENCE.md](docs/REFERENCE.md): the convention, the frontmatter schema, commit priority, where an
  org's public repo lives, and full setup.
- [docs/JOURNEY.md](docs/JOURNEY.md): the build log, wave by wave.
- [../walkthroughs/](../walkthroughs/): joining an organisation and connecting your AI tools.
