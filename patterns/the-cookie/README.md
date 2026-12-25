<div align="center">

# The cookie: what a site remembers

*A small cookie in the corner of every page that says, exactly and in plain words, what the site keeps on your device.*

![Pattern](https://img.shields.io/badge/Pattern-the_cookie-800020?style=flat-square)
![Changed](https://img.shields.io/badge/Changed-2026--12--24-5c1a2b?style=flat-square)
![For](https://img.shields.io/badge/For-Anyone_who_keeps_a_website-64748b?style=flat-square)

<img src="../../assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › [`my-template`](../../README.md) › `patterns/the-cookie/` · public · `main` is the working branch

</div>

## <img src="../../assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. **A drawing, not a cookie.** Bottom left of every page sits a small chocolate-chip cookie with a bite missing. It is
   a button. The site sets no cookies.
2. **It opens one card:** every item the site keeps on this device, by its real name in the browser's storage, what it
   is for and what is there now; **what is fetched from elsewhere** ("Nothing", or each address); one button, **Ask
   this site not to remember**; and, where the site has a welcome, **Welcome**, which opens it again.
3. **"No" means nothing.** The button clears the list and keeps only the answer. A browser's Global Privacy Control
   signal counts as the same answer, and then not even the answer is kept.
4. **To fit it to a site:** copy `cookie.js` and `cookie.css` unchanged, write the site's own `remembers.js`, give the
   cookie the site's colours, and run `python3 -I check-remembers.py`.
5. **Version 1.1** (13 December 2026): the row "What is fetched from elsewhere" on every card, the card in the site's
   second language, and the Welcome button. **Version 1.2** (24 December 2026): two round buttons inside the card, up
   to its top and down to its foot. A copy older than 1.2.0 fails the check.

A person who has never heard of any of this: [What a site remembers](../../walkthroughs/WHAT-A-SITE-REMEMBERS.md).

## What a visitor meets

At the bottom left of every page there is a small cookie, drawn in the site's own colours. It never moves. Pressing it
(or reaching it with Tab and pressing Enter) opens a card titled in the site's own voice, *What this site remembers*.

- **The list.** Each item the site keeps, under its real name, with one plain line saying what it is for, and "On this
  device now:" followed by what is kept, or "nothing".
- **What is fetched from elsewhere.** A row on every card, under that title. It says **Nothing.** when every file a page
  needs comes from the site's own address; otherwise it lists each other address and what comes from it (from the
  list's `loadsFrom`). Under it, the site's own plain line (`sent`): that nothing is sent anywhere, or what is still
  true when files do come from elsewhere.
- **Welcome.** Where the site has a welcome, a line and a **Welcome** button at the foot of the card open it again,
  without a private window. A site that wears the arrival kit gets this by itself; another site names its welcome in
  the list (`welcome`). The site's own foot carries a **Welcome** control too (rule 8).
- **One button.** *Ask this site not to remember.* Afterwards it reads *Let this site remember again*, which is the way
  back.
- **A site that keeps nothing** says so in one sentence, and shows no button.
- **Up and down** (from 1.2). When the card is taller than its window, two round buttons stay at its lower right: *To
  the top of this card* and *To the foot of this card*. A card that fits shows neither.

## The ten rules

Every copy of the cookie keeps all ten.

1. **The cookie** is a real button, bottom left, drawn for that site (its own colours, its own line weight), with an
   accessible name. It never moves.
2. **The card** is the browser's own dialog: Escape closes it, and the keyboard goes back to the cookie. It lists every
   item the device keeps, by its real storage name, each with one plain line saying what it is for and what is there
   now. The list comes from **one list file per site**, and a check proves the list matches what the code stores.
3. **"Nothing is sent anywhere"** is said only when it is true for that site: the built pages make no outside request.
   Where a page does load something from elsewhere, the card names it.
4. **One button,** *Ask this site not to remember*: it clears the listed items and from then on keeps only that one
   answer. Afterwards the button reads *Let this site remember again*.
5. **A browser's Global Privacy Control signal** (`navigator.globalPrivacyControl`) counts as the same answer, and then
   nothing at all is stored.
6. **The welcome still shows on a first visit to each site by itself.** Where a site and its record of changes share an
   address, one having been seen never hides the other's welcome. With the answer or the signal, a welcome that opens
   by itself is offered again on the first page of each visit, and never forced twice in one visit.
7. **For everyone:** with less motion asked for, nothing animates (nothing does anyway); it works by keyboard alone; and
   it follows both colour schemes where a site has two.
8. **A way back to the welcome** (from 1.1). Wherever a site has a welcome, a visible **Welcome** control in its foot,
   and the Welcome button in the card, open it again at any time, by keyboard too. The site's own welcome or
   onboarding guide says, in two sentences, where that control is. When the way a welcome is remembered changes,
   every visitor meets it **once more**, then it is remembered as before (the kit's `ROUND`; the example's kept word).
9. **Both languages** where a site has two: the card's words, every item and every address, in each (the list's
   `i18n`). The pattern carries its own words in Spanish, Portuguese, French and German for anything a site leaves out.
10. **A way up and down a long card** (from 1.2). Two real buttons, 44 px, last in the card's Tab order. The one with
    nowhere to go is dimmed with `aria-disabled`, not `disabled`, so the keyboard keeps its place. With less motion
    asked for, the card jumps; otherwise it glides. The card always opens at its top. They cover no word: the card's
    text keeps clear of them while they show. A site whose cookie is a component of its own (Next, Astro) does the same.

## What is in this folder

| File | What it is | Copy it |
| --- | --- | --- |
| [`cookie.js`](cookie.js) | the cookie, its card and the one button; `window.Remember` for the site's own scripts | unchanged |
| [`cookie.css`](cookie.css) | how the cookie and card are laid out; every colour is a variable the site sets | unchanged |
| [`remembers.js`](remembers.js) | **the list file**: every name, every word on the card, the files allowed to touch storage, the addresses a page loads from | rewrite it for the site |
| [`check-remembers.py`](check-remembers.py) | the check: the list against the code, and the pages against `loadsFrom` | unchanged |
| [`example.html`](example.html) | a tiny page that keeps two things through `Remember`, with a welcome that follows rule 6 | read it, open it |

The list may also say `welcome` (true, a function, or false: see "A site with a welcome of its own"), `languages`,
`base` and `i18n` (see "A site in two languages").

The list file is a `.js` file on purpose: it is loaded by the page as it is, and this fleet's ignore file drops `.json`
files outside package files.

## The words

These are the card's words when a site says nothing of its own. A site rewrites any of them in its own voice, in
`words` in its list file: "this house", "this shop", "this site". Keep the shape and the plainness.

| Where | Words |
| --- | --- |
| the cookie's name, for a screen reader and under the pointer, and the card's title | **What this site remembers** |
| under the title | Everything this site keeps is kept on this device, in this browser's own storage, under the names below. There is nothing else. |
| a site that keeps nothing | This site keeps nothing on this device: nothing in the browser's storage, and no cookies. |
| each item | its name, what it is for, and "On this device now:" with what is kept, or "nothing" |
| when it is true | Nothing is sent anywhere. Every file a page needs comes from this address: there are no trackers, no forms and no cookies. The cookie in the corner is a drawing. |
| when it is not | name each address and what comes from it, then what is still true: "Pages here load their fonts from Google Fonts (fonts.googleapis.com and fonts.gstatic.com). Your browser asks those addresses for the files, as it would for any page, so they see that a page asked. Nothing else is sent: there are no trackers, no forms and no cookies." |
| the button | **Ask this site not to remember** |
| after it | Done. This site has cleared everything above, and from now on it keeps only your answer. |
| the way back | **Let this site remember again** |
| the row's title | **What is fetched from elsewhere** |
| when nothing is | **Nothing.** |
| the two round buttons | **To the top of this card** and **To the foot of this card** (`up`, `down`) |
| the welcome's line | The welcome you met on your first visit opens again from here, and from Welcome at the foot of every page. |
| its button | **Welcome** |
| with the signal, in place of the button | This browser sends the Global Privacy Control signal. This site takes that as the same answer: it has cleared everything above and keeps nothing, not even the answer. |
| storage blocked | This browser does not let this site keep anything, so nothing is kept. |

The site's footer, or its privacy line if it has one, must stay true beside the card.

## How to fit it to a site

1. **Find everything the site keeps.** Search the source for `localStorage`, `sessionStorage`, `document.cookie`,
   `indexedDB` and `caches`. Every name you find goes on the list. If there are none, the list stays empty.
2. **Copy** `cookie.js` and `cookie.css` into the site (a `cookie/` folder is a good home) without changing them.
3. **Write `remembers.js`** from the one here: the site's `prefix` (every name it keeps starts with it), each item
   (`key`, `name`, `text`, and `shown: true` when the kept word is short enough to show), the `answer`
   (`<prefix>remember` is a good name), `writers` (the files that touch storage directly), `loadsFrom` (each other
   address a page loads a file from), `address` (the site's own host, so links to itself are not counted as outside)
   and the `words` in the site's voice.
4. **Load them** on every page: the stylesheet in the head, then `remembers.js` and `cookie.js` at the end of the body.
   The cookie mounts itself bottom left. To place it in a footer instead, put an element with `data-cookie` where it
   should go.
5. **Give it the site's look.** In the site's own stylesheet set `--cookie-dough`, `--cookie-edge`, `--cookie-chip`,
   `--cookie-line`, and the card's `--cookie-bg`, `--cookie-ink`, `--cookie-muted`, `--cookie-rule`, `--cookie-accent`,
   `--cookie-on-accent`, once for each colour scheme. The whole list is at the top of `cookie.css`. Draw from the site's
   own colours ([`TONES.md`](../../proposals-template/TONES.md) has each home's); copy nothing of another site's look.
6. **Make keeping obey the answer.** Anything the site keeps goes through `Remember.set(name, value)`, which keeps
   nothing after "no" or with the signal, and refuses a name that is not on the list. A script that must read before
   the first paint (a colour scheme, say) checks the answer and the signal itself first, as `example.html` does.
7. **Run the check** from the top of the site: `python3 -I cookie/check-remembers.py .` (or wherever it was copied).
   It must print `ok`.
8. **Look at it,** in both schemes, by keyboard alone (Tab to the cookie, Enter, Escape), with the card open, after the
   button, and with the signal on. In a short window, try the two round buttons, by keyboard too. Open the browser's network list and see that no request leaves the site, or that
   every one that does is named on the card.

### A site with a welcome of its own

Keep "seen" per site, under the site's own name (`<prefix>welcome`), never one flag shared by two sites at the same
address. With nothing kept, offer the welcome only on the first page of a visit:

```js
var seen = Remember.get("example-welcome") === "seen";
if (!seen && (Remember.keeps() || Remember.firstPageOfVisit())) openWelcome();
// when it closes:
Remember.set("example-welcome", "seen");
```

`Remember.firstPageOfVisit()` is true when the page was reached from another address or typed in, and false after a
reload or a move between pages at this address. It needs no storage.

**The way back.** Put a **Welcome** control in the site's foot that opens the welcome, and tell the card how: in the
list, `welcome: true` (the card sends a `remember:welcome` event on `window`, and the page answers it, as
`example.html` does) or `welcome: function () { ... }`. `Remember.welcome()` opens it from any script. Keep the kept
word a round (`"seen-2"`), so that raising it shows the welcome once more to everyone.

### A site in two languages

Give the list `languages: ["en", "es"]` (the arrival kit's are read from `org.js` by themselves), `base: "en"` (the
language its words are written in), and `i18n.es`: the card's `words`, the `name` and `text` of every item and of the
answer under `items`, what each address gives under `loadsFrom`, and `beside` when there is one. The card follows the
visitor's language as the kit (or `<html lang>`) says it, and the cookie's name changes with it. Any generic word left
out comes from the pattern's own translation. The check fails while a language has no words, item or address.

### A site that wears the welcome kit

The arrival kit ([`changelog-template/arrival`](../../changelog-template/arrival/)) keeps the visitor's light, motion
and welcome under one name, and the visits under another. From kit 1.6 it reads the cookie's answer and the browser's
signal, clears what it kept, keeps nothing more, and keeps each site's welcome apart. On such a site:

- the list names `<storage.key>` (the choices and which welcomes were seen), `<storage.key>:visits` (what was new since
  the last visit), where the site has more than one language `<storage.key>:langnote:*` in the session's storage
  (`store: "session"`), and every name in `storage.legacy` (an earlier version's names, which the kit still reads once);
- the answer is `<storage.key>:remember`, unless `org.js` names another in `storage.answer`;
- from kit 1.7 the card's **Welcome** opens the kit's "Choose how you arrive", and the kit puts **Welcome** in the
  footer, the More dropdown, the Menu, the drawer and the welcome guide's first step by itself; a site's own dock or
  foot strip adds `<a href="#arrive" data-arrival-open="splash">Welcome</a>`;
- `writers` names `arrival/arrival.js`, and any other file that touches storage (an `org.js` that keeps a name of its
  own says which, as `{ what, keys: [...] }`).

The check reads the kit's key from `org.js` and fails if any of these is missing, or if the kit is older than 1.7.0.

### An address shared with other sites

A GitHub Pages address can serve several sites: `name.github.io/` and every `name.github.io/<project>/`. They all
share one storage in the browser. List what the other sites keep in `beside`, in groups, so the card is whole, and say
plainly what is not yet known or not yet honoured. The button clears everything listed and everything under the prefix.

## The check, in short

`check-remembers.py` reads the list, then every page and script git knows about, and fails when:

- a file touches the browser's storage and the list does not name it among the `writers`;
- a name is kept or read (directly, or through `Remember`) that is not on the list;
- anything touches cookies, or keeps something in `indexedDB` or `caches`;
- the list keeps items but names no answer;
- the welcome kit is older than 1.7.0, or keeps a name the list leaves out;
- a copy of the cookie is older than 1.2.0;
- the site speaks a second language and the list has no words for the card, an item or an address in it;
- a page loads a file from an address the list does not name under `loadsFrom` (tags that load, a stylesheet's
  `url()` and `@import`, a script's `fetch`, `import` and `.src`).

It uses only Python's standard library and never goes online. A script can build an address the check cannot see, so
the browser's network list is still the last word.

## The page's own way up and down

The buttons in the card belong to the card. The page has its own pair, with a line that fills as the page is read and a
small "More below": [`patterns/up-and-down/`](../up-and-down/README.md). It takes its colours from the cookie's.

## Why it is drawn and not set

Most sites ask about cookies to get permission to follow you. This one is the opposite: it shows what is kept so you
can see it is small, and gives you one way to make it nothing. The drawing is a small joke at the expense of the
banners: the only cookie here is the one you can see.

---

<sub>First built on 11 December 2026 for one of the homes this fleet keeps, and written down here on 12 December so
every site can copy it. Version 1.1 on 13 December: the fetched row, both languages and the way back to the welcome,
on Christopher's word of 12 December. Version 1.2 on 24 December: the two buttons in the card, first built for a
lawn-care site. The four translations are not yet reviewed by a person who speaks them. Icons: Phosphor duotone (MIT).</sub>
