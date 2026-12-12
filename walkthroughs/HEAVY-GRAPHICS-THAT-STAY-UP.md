# Heavy graphics that stay up

*For anyone building a page with 3D, big canvases or lots of animation: how to keep it from quietly giving up.*

**You are here:** [`my-template`](../README.md) › [walkthroughs](README.md) › `HEAVY-GRAPHICS-THAT-STAY-UP.md`

## TL;DR

A heavy page often fails without a sound. The visitor just sees the plain fallback and never knows why. These are
the lessons from one site's 3D scene that fell back to a flat picture for some visitors.

1. **Rebuild after a lost context.** The browser can take the graphics away at any time. Build again.
2. **A guard that steps down must be able to step up.** Do not let one slow moment end the scene for good.
3. **The visitor chooses the level.** Offer a few levels of how much the page draws, and show the choice on the page.
4. **Honour reduced motion.** If the visitor asks for less movement, give less movement.
5. **Say plainly when a page is heavy.** Tell people before they load it, and tell them how to lighten it.

## 1 · Rebuild after a lost context

A page that draws with WebGL (or a canvas on the graphics chip) holds a "context". The browser may take it away
without asking: the graphics process restarts, the computer is short of memory, the machine wakes from sleep, or a
tab sits in the background for a long time. The page gets a `webglcontextlost` event.

The mistake: treating that event as the end. A page that sets "no graphics" for the rest of the visit has quietly
fallen back for good, even though the graphics usually come back a fraction of a second later.

What to do instead:

- Listen for `webglcontextlost` and call `preventDefault()`, so the browser is allowed to give the context back.
- At once, show the plain fallback (a still picture), so the visitor never sees an empty box.
- Build the scene again on a fresh canvas. Wait a little and try again if it fails: for example after 0.4, 1.5 and
  4 seconds, then stop.
- Let each build clean up after itself, and give its context back when it is thrown away.

You can test this on purpose: in the browser's console, `canvas.getContext("webgl2").getExtension("WEBGL_lose_context").loseContext()`
loses the context, and `.restoreContext()` returns it.

## 2 · A guard that steps down must be able to step up

Many pages watch how fast frames arrive and lower the quality when they are slow. That is good. The common fault is
that it only ever goes one way: one slow stretch, and the scene is switched off or lowered for good.

Slow stretches are often not the device's fault. A busy tab, a window being resized, a background download, or the
first moments after a page loads can all look slow for a while.

A guard that behaves:

- Ignores the first frames after a start, a resize or a return to the tab, and any single long gap.
- Measures the median frame time over a window (for example 45 frames), not one frame.
- Steps down one level at a time (for example fewer pixels, then no shadows), not straight to nothing.
- Steps back up after several good windows in a row.
- At the lowest level, says so once and keeps drawing. It does not give up.
- Puts a ceiling on work from the start: never draw more pixels than needed, however large the screen.

## 3 · The visitor chooses the level, and can see the choice

A guard guesses. The visitor knows. Offer a few plain levels, for example:

| Level | What it does |
| --- | --- |
| Full | everything the page can draw |
| Lighter | fewer effects, no shadows, no ambient extras |
| Still | pictures only, nothing that moves by itself |

Keep the choice like any other preference (stored in the visitor's own browser, set before the page paints). Then
make it visible: a line in the footer or menu that says which level is on and how to change it. When the guard has
to lower quality, tell the visitor and offer the choice ("Draw it lighter" or "Keep it as it is"). Do not decide in
silence.

## 4 · Honour reduced motion

Respect `prefers-reduced-motion: reduce`. Treat it as a request for the "Still" level at least: no auto-playing
motion, no parallax, no pulsing. Check it for real, not only in the stylesheet: a canvas loop does not stop because
a CSS rule says so. Where a page offers its own level setting, the visitor's setting and the system setting should
agree, and the system setting should win when the visitor has not chosen.

## 5 · Say plainly when a page is heavy

If a page is large (a big scene file, a lot of script), say so beside the link or at the top of the page, in plain
words, with the size if you know it, and say how to get the lighter version. People on a slow connection or a small
phone are then not surprised, and a person who needs less can find it at once.

Keep a still version that is complete. If the scene can do something (open a panel, play a replay), the still version
should be able to do it too.

## Installing a website as a web app

Many browsers can install a website as a web app: on Chrome and Edge, the install icon in the address bar or the
menu's "Install" or "Add to Home Screen"; on Safari, Share, then "Add to Dock" or "Add to Home Screen". The site then
opens in its own window, with its own icon, like an app.

It is the same website. Installing changes nothing about what the site stores: the same browser storage, the same
cookies, the same choices (such as the level above). It does not give the site new access to the computer, and
removing the app removes only the shortcut and, if the browser offers it, the site's data. A site needs a small
manifest file and a few icons to be installable, and it does not need to do anything else.

## Check it before you ship

- Lose and restore the context on purpose (section 1) and watch the scene come back.
- Slow the CPU in the browser's tools by 4 times and watch the guard step down, then step up when you stop.
- Turn on reduced motion and check that nothing moves by itself.
- Try each level and read the line that names it.
- Run the [flash check](../tools/flashcheck/README.md) so the page does not flash the wrong look while loading.
