<div align="center">

# A give page and a window

*One data file, shown twice: as a page, and as a window from the foot of every page.*

![Pattern](https://img.shields.io/badge/Pattern-a_give_page_and_a_window-800020?style=flat-square)
![Changed](https://img.shields.io/badge/Changed-2026--12--24-5c1a2b?style=flat-square)
![For](https://img.shields.io/badge/For-Anyone_who_keeps_a_website-64748b?style=flat-square)

<img src="../../assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › [`my-template`](../../README.md) › `patterns/give-page-and-window/` · public · `main` is the working branch

</div>

## <img src="../../assets/icons-phosphor/shield-check.svg" width="24" height="24" alt=""> The rule, before anything else

> **A way to give or to support appears only if its owner publishes it on a public page of their own, and a person has
> read that page.** The page and the day are written beside it. **No helper supplies, invents or guesses** a wallet
> address, a payment handle, a link to a payment page or a code. The site takes no payment and holds nothing, and says
> so. **Where the owner publishes nothing, the place is kept:** one honest line, and never an ask.

It holds for a person, a community, a church and a business alike. For a business the honest shape is *how to hire us*, on
the terms the business itself publishes, and beside it a kept place for someone who simply wants to give. Show no price,
review or promise the business has not published.

## <img src="../../assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. **One data file** holds every word, every link, and where and when each was read.
2. **A page,** `/give/` (or `/support/`), written from it.
3. **A window** with the same words, from a link in the foot of every page. Without JavaScript that link opens the page.
4. **Which road?** The site wears the [arrival kit](../../changelog-template/README.md): it has this already, from kit
   1.8. Plain HTML: use the files here. Next.js or another framework: copy the shape below.

## <img src="../../assets/icons-phosphor/wrench.svg" width="24" height="24" alt=""> A site of plain HTML

| File | What it is |
| --- | --- |
| `give.json` | **The words.** Write the site's own; the one here is an example |
| `index.html` | The page. Use the site's own page, with the two `give:` marks in its `<main>` |
| `write-give.py` | Writes the words into the page. `--check` proves nothing is out of step |
| `give.js`, `give.css` | The window and the look. Copied unchanged |
| `example.html` | Any other page, to see the window open |

1. Put the files in the site's `give/` folder. `example.html` stays behind.
2. In the foot of every page: `<a href="/give/" data-give-open>Give</a>`. In every head: `/give/give.css`. At the end of
   every body: `<script src="/give/give.js"></script>`.
3. Set the `--give-*` colours in the site's own stylesheet (the list is at the top of `give.css`).
4. Read the owner's pages. Fill in `give.json`; list the owner's addresses under `owner_pages`.
5. If the site's `.gitignore` leaves out `*.json`, add `!give/give.json` to it. The check says so if it is missing.
6. `python3 -I give/write-give.py`, then `python3 -I give/write-give.py --check`.

The script refuses a way with no page and day beside it, a page that is not the owner's, anything shaped like a wallet
address unless `address_given_by` says who gave it and when, and a page whose foot does not lead here.

The window reads its words from the page at the same address, when it is first opened. Nothing is asked of any other
address, and nothing is kept on the device, so [the cookie's list](../the-cookie/README.md) does not change.

## <img src="../../assets/icons-phosphor/list-checks.svg" width="24" height="24" alt=""> A site made with a framework

Keep the same three parts:

- **One data module** (`src/data/give.ts`), with the rule as its opening comment and a `read: { label, href, day }` on
  every way.
- **One component that draws the words** (`GiveWords`), told only how deep its headings sit: under an `h1` on the page,
  under an `h2` in the window. The page renders it, and the window holds it.
- **One link with a window** (`GiveWindow`): a plain `<a href="/give/">` whose ordinary press is caught to open a
  `<dialog>` with `showModal()`. Leave presses with Ctrl, Cmd, Shift or Alt alone, and leave the link alone on the page itself.

## <img src="../../assets/icons-phosphor/circle-check.svg" width="24" height="24" alt=""> What to check, on every site

- The keyboard opens and closes it; Tab goes round inside; Escape closes it; the focus goes back to the link.
- A screen reader hears the window's name (`aria-labelledby`).
- With JavaScript off, the link opens the page, and the page holds every word.
- Both colour schemes, at 1280 and at 500 pixels wide: no sideways scroll.
- No form, no tracker, and no request to another address.
- Read it once as the owner would. Does any line ask for something? Take it out.
