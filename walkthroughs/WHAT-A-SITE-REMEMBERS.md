<div align="center">

<img src="../assets/icons-phosphor/eye.svg" width="56" height="56" alt="">

# What a site remembers: the cookie in the corner

*For anyone who has a site with us, and anyone who visits one: what the little cookie is, and what it promises.*

![Kind](https://img.shields.io/badge/Kind-Pattern-800020?style=flat-square)
![Changed](https://img.shields.io/badge/Changed-2026--12--13-800020?style=flat-square)
![For](https://img.shields.io/badge/For-Site_owners_and_their_visitors-64748b?style=flat-square)

<img src="../assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › [`my-template`](../README.md) › [`walkthroughs`](README.md) › `WHAT-A-SITE-REMEMBERS.md` · public · `main` is the working branch

</div>

## <img src="../assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. <img src="../assets/icons-phosphor/eye.svg" width="16" height="16" alt=""> **The cookie is a drawing.** At the bottom left of every page of a site we keep sits a small chocolate-chip
   cookie with a bite missing. It is a button, not a cookie: the site sets none.
2. <img src="../assets/icons-phosphor/list-checks.svg" width="16" height="16" alt=""> **It opens a card** that lists everything the site keeps on your device, by name, with what each is for
   and what is there right now. Its row *What is fetched from elsewhere* says "Nothing", or names each other address.
3. <img src="../assets/icons-phosphor/hand-heart.svg" width="16" height="16" alt=""> **One button** asks the site not to remember. It clears the list and keeps only your answer.
4. <img src="../assets/icons-phosphor/shield-check.svg" width="16" height="16" alt=""> **With a browser's Global Privacy Control switched on, a site built this way stores nothing.** No button
   needed.
5. <img src="../assets/icons-phosphor/door-open.svg" width="16" height="16" alt=""> **Welcome, at the foot of every page and in the cookie's card, opens a site's welcome again,** so nobody
   needs a private window to see it twice.

## <img src="../assets/icons-phosphor/hand-helping.svg" width="24" height="24" alt=""> To pass on

Two sentences for a site's owner to share with anyone who asks (the second is Christopher's own):

> The small cookie at the bottom left of every page of your site opens a card that lists everything the site keeps on
> a visitor's device, and one button that asks it to keep nothing. With a browser's Global Privacy Control switched on,
> a site built this way stores nothing.

## <img src="../assets/icons-phosphor/eye.svg" width="24" height="24" alt=""> What "keeps on your device" means

When you choose something on a website (dark pages instead of light, say), the site can ask your browser to remember
it, so the next page opens the same way. Your browser keeps that small note on your own computer or phone, under a
name. Nothing goes back to the site; the site's pages read the note the next time you open one.

Most sites use the same place to keep much more: who you are, where you came from, what you looked at, for advertisers.
The sites we keep do not. What they keep is small, and the card shows all of it.

## <img src="../assets/icons-phosphor/list-checks.svg" width="24" height="24" alt=""> What the card shows

| On the card | What it means |
| --- | --- |
| **The title**, in the site's own voice | *What this site remembers* (or *this house*, *this shop*) |
| **Each item** | its real name in your browser's storage, one plain line saying what it is for, and "On this device now:" with what is there, or "nothing" |
| **What is fetched from elsewhere** | a row on every card: "Nothing", only when that is true; otherwise each other address a page asks for a file (fonts, icons), and what comes from it. Under it, a plain line on what is sent: nothing, beyond the browser asking for those files |
| **Welcome** | where the site has a welcome, a button that opens it again |
| **One button** | *Ask this site not to remember*. Afterwards it reads *Let this site remember again* |
| **A site that keeps nothing** | says so in one sentence, and shows no button |

## <img src="../assets/icons-phosphor/hand-heart.svg" width="24" height="24" alt=""> What happens after "not to remember"

- Everything on the list is cleared at once.
- From then on the site keeps one thing only: your answer, the word "no", so it knows not to keep anything else.
- Every visit starts in the site's own look. A choice you make still works for the page you are on, and is not kept.
- A welcome that opens by itself is offered once a visit, on the first page you open, and never twice in one visit.
- The same button is the way back.

## <img src="../assets/icons-phosphor/shield-check.svg" width="24" height="24" alt=""> Global Privacy Control

Global Privacy Control is a setting in some browsers (and browser add-ons) that tells every site you visit that you do
not want your information shared or sold. Some browsers send it by default. **A site built this way treats it as the
same answer as the button, and goes further: it keeps nothing at all, not even the answer.** The card says so in place
of the button.

## <img src="../assets/icons-phosphor/door-open.svg" width="24" height="24" alt=""> Each site's own welcome

Some sites open a welcome the first time you arrive. Where a site and its record of changes share an address, seeing
one welcome never hides the other: each opens on your first visit to that site.

**To see a welcome again**, press **Welcome** at the foot of any page, or **Welcome** in the cookie's card. There is no
need to open a private window. On a site with the arrival kit it opens *Choose how you arrive*, and its welcome guide
has the same button. On 13 December 2026 every visitor met each welcome once more, because the way a welcome is
remembered had changed; after that, it is remembered as before.

## <img src="../assets/icons-phosphor/languages.svg" width="24" height="24" alt=""> In two languages

On a site that speaks two languages, the card speaks both: its words, every item and every address, in the language
the visitor chose.

## <img src="../assets/icons-phosphor/globe.svg" width="24" height="24" alt=""> For whoever builds the site

The pattern, the nine rules, the files to copy and the check: [`patterns/the-cookie/`](../patterns/the-cookie/README.md).
Each site has one list file, and a check that fails if the site keeps anything the list leaves out.

---

<sub>Icons: Phosphor duotone (MIT).</sub>
