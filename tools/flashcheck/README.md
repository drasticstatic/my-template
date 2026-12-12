# Flash check

A small tool that opens web pages in a hidden browser and tells you whether any of them flashes the wrong look while loading.

## What is a flash on load

Many visitors set their phone or computer to dark mode (or light mode). A page that follows that setting should look right from the very first moment. A flash is when it does not: the page first paints in one look, for example a white ground, then jumps to the other, for example a dark ground, a moment later.

## Why it matters

A white flash on a dark screen at night is unpleasant, and for some people it is painful. It also makes a site feel unfinished. The usual cause is a page that only decides its look after its scripts have run.

## How this checks for it

For each address, the tool does this twice, once with the system set to dark and once with it set to light, with nothing stored in the browser:

1. It opens the page in headless Chromium (no window appears).
2. For the first two seconds, over and over, it takes a thin screenshot strip down the left edge and works out whether that strip looks light or dark.
3. If the look changes from one side to the other while the page loads, it prints `FLASH`.

It reads real pixels, not the page's stylesheet. So it does not matter how the page paints its ground: a plain colour, `color-mix`, gradients or an image all count.

## How to run it

You need Node and Playwright (with its Chromium) already installed somewhere. This tool installs nothing. Tell Node where Playwright lives:

```sh
NODE_PATH=/path/to/a/node_modules/folder/that/has/playwright node flashcheck.cjs example-urls.txt
```

Or run it from a folder where `playwright` is already installed. Put your own list of addresses in a text file, one per line. Lines that start with `#` are ignored. `example-urls.txt` holds one address to start from.

## What it prints

| Word | Meaning |
| --- | --- |
| `ok` | enough samples were taken, and the look never changed while loading |
| `FLASH` | the look changed from light to dark, or dark to light, while loading |
| `could not read` | too few samples could be taken to judge (a very heavy page, or one that never painted) |

The line under each address shows what was seen, for example `light: light > dark (52 samples)`.

## The lesson: a check that cannot read must say so

An earlier version of this tool read the page's background colour from its styles. When a page made its ground in a way the tool could not read, it found nothing, and it then printed `ok`. A quiet `ok` from a check that saw nothing is worse than no check, because it says the page is fine. This version looks at real pixels, and when it cannot judge it prints `could not read`. Build every check the same way: if it could not look, it says so, and it never says "all clear".

## Limits

- It judges the left edge of the window, so a page whose left edge is a photo may read oddly.
- A page can pass here and still flash on a very slow connection. This runs on your own connection.
- Two seconds is the watch time. A flash later than that is not caught.
