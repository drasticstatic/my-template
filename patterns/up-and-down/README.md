<div align="center">

# Up and down

*How far down the page you are, and one press to either end.*

![Pattern](https://img.shields.io/badge/Pattern-up_and_down-800020?style=flat-square)
![Changed](https://img.shields.io/badge/Changed-2026--12--24-5c1a2b?style=flat-square)
![For](https://img.shields.io/badge/For-Anyone_who_keeps_a_website-64748b?style=flat-square)

<img src="../../assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › [`my-template`](../../README.md) › `patterns/up-and-down/` · public · `main` is the working branch

</div>

## <img src="../../assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. **Two round buttons** at the right end of the bar at the foot of the window: *Back to the top* and *To the foot of
   the page*. A ring round the first fills as the page is read.
2. **A thin line** under the header fills from left to right as the page is read.
3. **"More below"** shows at the bottom centre while a long page is still at its top.
4. **For a site with no bar at the foot,** a small one: `bar.css`. A site that has its own keeps its own.
5. **To fit it to a site:** copy `nav.js` and `nav.css` unchanged and add one line to each page. A site that has
   [the cookie](../the-cookie/README.md) already has the colours.

## How to fit it to a site

1. Copy both files into the site (a `nav/` folder is a good home).
2. In the head of every page: `<link rel="stylesheet" href="/nav/nav.css">`, before the site's own stylesheet.
3. At the end of the body, after the bar it belongs to:

   ```html
   <script src="/nav/nav.js" data-into=".dock" data-line=".topbar"></script>
   ```

   - `data-into` names the bar that is fixed at the foot of the window. Without it the pair floats at the lower right.
   - `data-line` names the header, which must stay in view (sticky or fixed). Where the header scrolls away, name
     the small bar instead (`.foot-bar`). Leave it out where the site already has a line of its own.
   - `data-cue="no"` leaves out "More below", for a page whose own controls stand at the bottom centre.
4. Give the bar room at its right end (about `6rem`), and set `--nav-foot` to the bar's height.
5. **Do not restyle the site for it,** and do not add a second bar at the foot to a site that has one.

### A site with no bar at the foot

Copy `bar.css` too, link it after `nav.css`, and put this before the scripts, in plain HTML, with links the site's own
footer already has. The cookie stands in it, and `data-into=".foot-bar"` puts the two buttons at its right end:

```html
<nav class="foot-bar" aria-label="Always at hand">
  <span class="foot-cookie" data-cookie></span>
  <div class="foot-links"><a href="/give/">Give</a></div>
</nav>
```

## The rules every copy keeps

- **Real buttons,** each with a name. At an end, `aria-disabled` and not `disabled`, so the keyboard keeps its place.
- **Less motion** asked for (by the browser, or by the welcome kit's own setting): the page jumps. Otherwise it glides.
- **A page that fits its window** shows none of it.
- **Nothing is kept and nothing is sent,** so the cookie's list does not change.
- **Nothing is covered:** the page keeps room at its foot for the bar, as it does for any fixed bar.
- **On paper** none of it prints.

A site built with Next can load the same files (`next/script`, after the page is interactive). One whose bar is a
component of its own writes the same behaviour there. The words are built in for
English, Spanish, Portuguese, French and German and follow `<html lang>`; **the last four are not yet reviewed by a
person who speaks them.**

---

<sub>First built on 24 December 2026 for a lawn-care site, where the line is a strip that is mown as you read, and
written down here the same evening so every site can copy it.</sub>
