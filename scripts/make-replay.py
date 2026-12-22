#!/usr/bin/env python3
"""make-replay.py: a home's "Play it again" page, beside its banners. Part of README-STANDARD.md.

A README allows no script and no button, so a banner on GitHub cannot be restarted by a click: it plays once, and
again by itself every few minutes when drawn with make-banner.py --again. This page is the button. It shows every
banner and constellation the home's profile shows, each with a real "Play it again" button, in the home's own tones.

    python3 scripts/make-replay.py --home "Wilson's Lawn Maintenance" --palette 365314,4d7c0f,65a30d,ecfccb \\
        --profile ~/ORG/.github/profile/README.md --site https://org.github.io/ --out replay/index.html
    ... --extra "banner.svg|Its name|its alt text|where it sits"                 # a banner the profile does not show
    ... --into employees/index.html                                              # set it into one of the site's own pages
    ... --next --out src/app/replay                                              # a built Next.js site: its own page
    ... --next --out src/app/replay --files public/assets/replay                 # the same, its pictures kept as files

What it promises:
  * Nothing is loaded from elsewhere. Every picture is written into the page itself; a replay makes a fresh copy of the
    picture in the browser (a blob: address), which is what restarts an SVG's motion inside an <img>.
  * With --files FOLDER (only with --next) the pictures are files of the site instead, copied byte for byte under their
    own names into FOLDER, a folder inside the site's public/ (public/assets/replay is served at /assets/replay/). The
    page then holds their addresses, and a button fetches the file from the site itself to make its fresh copy. Use it
    for a large picture, or one that carries its own fonts: the public-lane scanner allows an embedded font in a file
    under assets/, not in the page's source. It takes a site served from the root of its address.
  * Keyboard alone reaches every button; each says what happened in a polite live region.
  * Reduced motion: the pictures show finished and hold still, the page says why in one line, and a button says so
    instead of playing. Without script the buttons stay hidden and the page says that reloading plays them again.
  * Light and dark follow the visitor's device; every colour pair is checked for contrast before the page is written.
"""
import argparse
import html
import importlib.util
import re
import sys
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("make_banner", HERE / "make-banner.py")
mb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mb)


def esc(text):
    """Escapes for text and for double-quoted attributes, leaving an apostrophe as it is written."""
    return html.escape(text, quote=False).replace('"', "&quot;")


def data_uri(svg, srcset=False):
    """A picture as an address. In a srcset a space or a comma would end the address, so there they are encoded too."""
    return "data:image/svg+xml," + quote(svg.strip(), safe="/=:;'()!*-._~" + ("" if srcset else " ,"))


def local(src, profile):
    """The file a profile's <img> points at: a raw.githubusercontent.com address of the same .github, or a relative path."""
    m = re.match(r"https://raw\.githubusercontent\.com/[^/]+/\.github/[^/]+/profile/(.+)$", src)
    rel = m.group(1) if m else re.sub(r"^\./", "", src)
    if rel.startswith("http"):
        sys.exit(f"make-replay: {src} is not a file of this profile")
    return profile.parent / rel


def scenes_from(profile):
    text = profile.read_text(encoding="utf-8")
    found, taken = [], []
    for m in re.finditer(r"<picture>(.*?)</picture>", text, re.S):
        dark = re.search(r'<source[^>]*media="\(prefers-color-scheme:\s*dark\)"[^>]*srcset="([^"]+)"', m.group(1))
        img = re.search(r"<img\b[^>]*>", m.group(1))
        if not img:
            continue
        src, alt = re.search(r'src="([^"]+)"', img.group(0)).group(1), re.search(r'alt="([^"]*)"', img.group(0))
        if "banner" in src.lower():
            found.append((m.start(), local(src, profile), local(dark.group(1), profile) if dark else None, html.unescape(alt.group(1) if alt else "")))
        taken.append((m.start(), m.end()))
    for m in re.finditer(r"<img\b[^>]*>", text):
        if any(a <= m.start() < b for a, b in taken):
            continue
        src = re.search(r'src="([^"]+)"', m.group(0))
        alt = re.search(r'alt="([^"]*)"', m.group(0))
        if src and re.search(r"banner[^/]*\.svg$", src.group(1), re.I):
            found.append((m.start(), local(src.group(1), profile), None, html.unescape(alt.group(1) if alt else "")))
    out = []
    for _, light, dark, alt in sorted(found, key=lambda x: x[0]):
        name = "The constellation" if "constellation" in light.name else "The banner"
        where = "near the end of the profile, one star for each repository" if "constellation" in light.name else "at the top of the profile"
        out.append({"light": light, "dark": dark, "alt": alt, "name": name, "where": where})
    return out


def tones(palette):
    deep, mid, primary, tint = palette
    light_bg, dark_bg = mb.mix(tint, "ffffff", .55), mb.mix(deep, "0a0f1a", .72)
    t = {
        "light_bg": light_bg, "light_ink": mb.mix(deep, "0b0f14", .55), "light_soft": mb.mix(deep, light_bg, .25),
        "light_rule": mb.mix(mid, light_bg, .55), "light_card": mb.mix(tint, "ffffff", .8),
        "dark_bg": dark_bg, "dark_ink": mb.mix(tint, "ffffff", .5), "dark_soft": mb.mix(tint, dark_bg, .25),
        "dark_rule": mb.mix(mid, dark_bg, .45), "dark_card": mb.mix(deep, "0a0f1a", .55),
    }
    # the button: the home's primary, darkened on light pages and lightened on dark ones until its words read
    btn = primary
    for k in range(0, 101, 2):
        btn = mb.mix(primary, "000000", k / 100)
        if mb.contrast(btn, "ffffff") >= 4.6:
            break
    t["light_btn"], t["light_btn_ink"] = btn, "ffffff"
    t["dark_btn"] = mb.legible(primary, t["dark_bg"], 7)
    t["dark_btn_ink"] = mb.mix(deep, "000000", .5)
    for scheme in ("light", "dark"):
        for a, b, least in (("ink", "bg", 7), ("soft", "bg", 4.5), ("btn_ink", "btn", 4.5), ("ink", "card", 7), ("soft", "card", 4.5)):
            c = mb.contrast(t[f"{scheme}_{a}"], t[f"{scheme}_{b}"])
            if c < least:
                t[f"{scheme}_{a}"] = mb.legible(t[f"{scheme}_{a}"], t[f"{scheme}_{b}"], least) if scheme == "dark" else _darken(t[f"{scheme}_{a}"], t[f"{scheme}_{b}"], least)
        if mb.contrast(t[f"{scheme}_btn"], t[f"{scheme}_bg"]) < 3:
            sys.exit(f"make-replay: the {scheme} button would not stand out from its page")
    return t


def _darken(c, on, least):
    for k in range(0, 101, 2):
        x = mb.mix(c, "000000", k / 100)
        if mb.contrast(x, on) >= least:
            return x
    return "000000"


STYLE = """.replay{--bg:#%(light_bg)s;--ink:#%(light_ink)s;--soft:#%(light_soft)s;--rule:#%(light_rule)s;--card:#%(light_card)s;--btn:#%(light_btn)s;--btn-ink:#%(light_btn_ink)s}
@media (prefers-color-scheme: dark){.replay{--bg:#%(dark_bg)s;--ink:#%(dark_ink)s;--soft:#%(dark_soft)s;--rule:#%(dark_rule)s;--card:#%(dark_card)s;--btn:#%(dark_btn)s;--btn-ink:#%(dark_btn_ink)s}}
.replay{color:var(--ink);max-width:62rem;margin:0 auto;padding:0 0 2rem}
.replay .replay-kicker{margin:0 0 .25rem;font-size:.8rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}
.replay h1{margin:0 0 .5rem;font-size:clamp(1.6rem,3.2vw,2.2rem);line-height:1.15}
.replay .replay-lede{margin:0 0 1rem;max-width:46rem;line-height:1.55}
.replay .replay-calm{margin:0 0 1rem;padding:.6rem .8rem;border-left:4px solid var(--btn);background:var(--card);color:var(--ink);border-radius:6px;max-width:46rem;line-height:1.5}
.replay .replay-scene{margin:0 0 1.6rem;padding:0;background:var(--card);border:1px solid var(--rule);border-radius:14px;overflow:hidden}
.replay .replay-scene img{display:block;width:100%%;height:auto}
.replay figcaption{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;padding:.75rem 1rem .9rem;line-height:1.45}
.replay .replay-words{flex:1 1 20rem;min-width:0}
.replay .replay-name{display:block;font-weight:700}
.replay .replay-alt{display:block;color:var(--soft);font-size:.92rem}
.replay .replay-btn{flex:0 0 auto;font:inherit;font-weight:700;font-size:.95rem;padding:.55rem 1rem;min-height:44px;border-radius:999px;border:2px solid var(--btn);background:var(--btn);color:var(--btn-ink);cursor:pointer}
.replay .replay-btn:hover{filter:brightness(1.08)}
.replay .replay-btn:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
.replay .replay-say{flex:1 0 100%%;min-height:1.2em;margin:0;font-size:.9rem;color:var(--soft)}
.replay .replay-note{color:var(--soft);font-size:.9rem;max-width:46rem;line-height:1.5}
@media (prefers-reduced-motion: no-preference){.replay .replay-btn{transition:filter .15s}}"""

SCRIPT = """(function(){
  var calm=window.matchMedia("(prefers-reduced-motion: reduce)"),note=document.querySelector(".replay [data-calm]");
  function show(){if(note)note.hidden=!calm.matches}
  show();if(calm.addEventListener)calm.addEventListener("change",show);
  function fresh(uri){return URL.createObjectURL(new Blob([decodeURIComponent(uri.slice(uri.indexOf(",")+1))],{type:"image/svg+xml"}))}
  function attr(el){return el.tagName==="IMG"?"src":"srcset"}
  Array.prototype.forEach.call(document.querySelectorAll(".replay [data-again]"),function(btn){
    btn.hidden=false;
    btn.addEventListener("click",function(){
      var fig=btn.closest("figure"),say=fig.querySelector("[role=status]"),pic=fig.querySelector("picture");
      if(calm.matches){say.textContent="Shown finished: your device asks for less motion, so the picture holds still.";return}
      Array.prototype.forEach.call(pic.querySelectorAll("source,img"),function(el){if(!el.getAttribute("data-svg"))el.setAttribute("data-svg",el.getAttribute(attr(el)))});
      var copy=pic.cloneNode(true),made=[],old=pic.made||[];
      Array.prototype.forEach.call(copy.querySelectorAll("source,img"),function(el){var u=fresh(el.getAttribute("data-svg"));made.push(u);el.setAttribute(attr(el),u)});
      pic.replaceWith(copy);copy.made=made;
      setTimeout(function(){old.forEach(function(u){URL.revokeObjectURL(u)})},2000);
      say.textContent="Playing from the start.";
    });
  });
})();"""


NUM_ES = ("", "un", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez")


def every_es(every):
    m = every / 60
    if m == int(m) and 1 <= m <= 10:
        return "cada minuto" if m == 1 else f"cada {NUM_ES[int(m)]} minutos"
    return f"cada {every:g} segundos"


def motion(text):
    """How a picture moves on GitHub: it plays once and again ("again"), it moves without end ("loops"), or once."""
    if "-again-" in text:
        return "again"
    if re.search(r"animation:[^;}]*infinite", text) and not re.search(r"animation:(?![^;}]*infinite)[^;}]*\b(both|forwards)\b", text):
        return "loops"
    return "once"


# The page's words, in each language a site may have. A picture's alt text stays in the language its profile wrote it in.
SAYS = {
    "en": {
        "title": "Play it again", "button": "Play it again",
        "lede": lambda home, n: f"The {'pictures' if n > 1 else 'picture'} on the GitHub page of {home}, {'each with a button' if n > 1 else 'with a button'} that plays it from the start whenever you like.",
        "description": lambda home: f"The pictures on the GitHub page of {home}, each with a button that plays it again.",
        "calm": "Your device asks for less motion, so every picture here shows finished and holds still, as it does on GitHub. That is on purpose: the buttons say so instead of playing.",
        "saidCalm": "Shown finished: your device asks for less motion, so the picture holds still.",
        "saidPlay": "Playing from the start.",
        "note": "Nothing on this page is fetched from elsewhere: every picture is written into the page itself.",
        "noteFiles": "Nothing on this page is fetched from elsewhere: every picture is a file of this site.",
        "saidLost": "The picture could not be fetched again. Reloading the page plays it from the start.",
        "noscript": "The buttons need the page's small script. Without it, reloading the page plays every picture again.",
        "how": lambda kind, every: {"again": f"on GitHub it plays once, then again by itself {mb.every_words(every)}", "loops": "on GitHub it moves without end", "once": "on GitHub it plays once"}[kind],
        "names": {}, "places": {},
    },
    "es": {
        "title": "Ver de nuevo", "button": "Ver de nuevo",
        "lede": lambda home, n: (f"Las imágenes de la página de GitHub de {home}, cada una con un botón que la reproduce desde el principio cuando quieras." if n > 1
                                 else f"La imagen de la página de GitHub de {home}, con un botón que la reproduce desde el principio cuando quieras."),
        "description": lambda home: f"Las imágenes de la página de GitHub de {home}, cada una con un botón para verla de nuevo.",
        "calm": "Tu dispositivo pide menos movimiento, así que cada imagen se muestra terminada y quieta, como en GitHub. Es a propósito: los botones lo dicen en lugar de reproducirla.",
        "saidCalm": "Se muestra terminada: tu dispositivo pide menos movimiento, así que la imagen queda quieta.",
        "saidPlay": "Reproduciendo desde el principio.",
        "note": "Nada en esta página se trae de otro sitio: cada imagen está escrita en la página misma.",
        "noteFiles": "Nada en esta página se trae de otro sitio: cada imagen es un archivo de este sitio.",
        "saidLost": "No se pudo volver a traer la imagen. Al recargar la página se reproduce desde el principio.",
        "noscript": "Los botones necesitan el pequeño script de la página. Sin él, al recargar la página se reproducen todas las imágenes otra vez.",
        "how": lambda kind, every: {"again": f"en GitHub se reproduce una vez y luego otra vez sola, {every_es(every)}", "loops": "en GitHub se mueve sin fin", "once": "en GitHub se reproduce una vez"}[kind],
        "names": {"The banner": "El banner", "The constellation": "La constelación"},
        "places": {"at the top of the profile": "arriba del perfil",
                   "near the end of the profile, one star for each repository": "cerca del final del perfil, una estrella por cada repositorio"},
    },
}


def facts(s, every, langs=("en",), at=None):
    """What a picture is, for any way out: its addresses, its shape, and, in each language, its name, where it sits and
    how it moves on GitHub. With `at`, its addresses are files of the site there; without, the picture itself."""
    text = s["light"].read_text(encoding="utf-8")
    box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', text)
    w, h = (round(float(box.group(1))), round(float(box.group(2)))) if box else (1200, 260)
    kind = motion(text)
    if at:
        light, dark = at + quote(s["light"].name), at + quote(s["dark"].name) if s.get("dark") else None
    else:
        light, dark = data_uri(text), data_uri(s["dark"].read_text(encoding="utf-8"), srcset=True) if s.get("dark") else None
    return {"name": {k: SAYS[k]["names"].get(s["name"], s["name"]) for k in langs},
            "where": {k: SAYS[k]["places"].get(s["where"], s["where"]) for k in langs},
            "how": {k: SAYS[k]["how"](kind, every) for k in langs},
            "alt": s["alt"], "altLang": "en", "width": w, "height": h, "light": light, "dark": dark}


NEXT_REPLAY = """"use client";
/* The replay page's section and its buttons. Written by my-template's scripts/make-replay.py; run it again rather than
   editing. A picture inside an <img> restarts its motion only as a new picture, so a button makes a fresh copy (a
   blob: address) of the picture written into scenes.ts. Nothing is fetched. With reduced motion a button says why it
   does not play. Without script the buttons never appear. */
import { useState, useSyncExternalStore } from "react";
import { replay, type Lang } from "./scenes";

type Made = { light: string; dark: string | null } | null;
const QUERY = "(prefers-reduced-motion: reduce)";

function watch(changed: () => void) {
  const m = window.matchMedia(QUERY);
  m.addEventListener("change", changed);
  return () => m.removeEventListener("change", changed);
}
const never = () => () => {};

function fresh(uri: string) {
  return URL.createObjectURL(new Blob([decodeURIComponent(uri.slice(uri.indexOf(",") + 1))], { type: "image/svg+xml" }));
}

export default function Replay({ lang }: { lang: Lang }) {
  const w = replay.langs[lang];
  // the reader's setting, read from the browser (false while the page is written out, before any browser has it)
  const calm = useSyncExternalStore(watch, () => window.matchMedia(QUERY).matches, () => false);
  // the buttons appear only once the script runs, so a page without script shows none that do nothing
  const ready = useSyncExternalStore(never, () => true, () => false);
  const [made, setMade] = useState<Made[]>(() => replay.scenes.map(() => null));
  const [said, setSaid] = useState<string[]>(() => replay.scenes.map(() => ""));
  function play(i: number) {
    const say = (t: string) => setSaid((all) => all.map((x, k) => (k === i ? t : x)));
    if (calm) return say(w.saidCalm);
    const sc = replay.scenes[i];
    const old = made[i];
    setMade((all) => all.map((x, k) => (k === i ? { light: fresh(sc.light), dark: sc.dark ? fresh(sc.dark) : null } : x)));
    say(w.saidPlay);
    if (old) window.setTimeout(() => [old.light, old.dark].forEach((u) => u && URL.revokeObjectURL(u)), 2000);
  }
  return (
    <section className="replay" aria-labelledby="replay-h">
      <p className="replay-kicker">{replay.home}</p>
      <h1 id="replay-h">{w.title}</h1>
      <p className="replay-lede">{w.lede}</p>
      <p className="replay-calm" data-calm hidden={!calm}>{w.calm}</p>
      {replay.scenes.map((sc, i) => {
        const m = made[i];
        return (
          <figure className="replay-scene" key={sc.name.en + i}>
            <picture key={m ? m.light : "first"}>
              {sc.dark ? <source media="(prefers-color-scheme: dark)" srcSet={m?.dark ?? sc.dark} /> : null}
              <img src={m?.light ?? sc.light} alt={sc.alt} lang={sc.altLang === lang ? undefined : sc.altLang} width={sc.width} height={sc.height} decoding="async" />
            </picture>
            <figcaption>
              <span className="replay-words">
                <span className="replay-name" id={`scene-${i}-name`}>{sc.name[lang]}</span>
                <span className="replay-alt">{sc.where[lang]} · {sc.how[lang]}</span>
              </span>
              {ready ? (
                <button type="button" className="replay-btn" data-again aria-describedby={`scene-${i}-name`} onClick={() => play(i)}>
                  {w.button}
                </button>
              ) : null}
              <span className="replay-say" role="status" aria-live="polite">{said[i]}</span>
            </figcaption>
          </figure>
        );
      })}
      <noscript>
        <p className="replay-note">{w.noscript}</p>
      </noscript>
      <p className="replay-note">{w.note}</p>
    </section>
  );
}
"""

def changed(text, *pairs):
    """The text with each piece replaced once. A piece that is not there stops the run: the two would have drifted apart."""
    for old, new in pairs:
        if text.count(old) != 1:
            sys.exit(f"make-replay: the page's own template no longer holds: {old[:60]}")
        text = text.replace(old, new)
    return text


# Pictures kept as files (--files): scenes.ts holds their addresses, and a button fetches the file from the site itself.
NEXT_REPLAY_FILES = changed(
    NEXT_REPLAY,
    ("blob: address) of the picture written into scenes.ts. Nothing is fetched. With reduced motion a button says why it\n   does not play.",
     "blob: address) of the picture, from this site's own file (scenes.ts has its address). Nothing is fetched from\n   elsewhere. With reduced motion a button says why it does not play."),
    ("""function fresh(uri: string) {
  return URL.createObjectURL(new Blob([decodeURIComponent(uri.slice(uri.indexOf(",") + 1))], { type: "image/svg+xml" }));
}""", """async function fresh(file: string) {
  const res = await fetch(file);
  if (!res.ok) throw new Error(`${file}: ${res.status}`);
  return URL.createObjectURL(new Blob([await res.text()], { type: "image/svg+xml" }));
}"""),
    ("  function play(i: number) {", "  async function play(i: number) {"),
    ("""    setMade((all) => all.map((x, k) => (k === i ? { light: fresh(sc.light), dark: sc.dark ? fresh(sc.dark) : null } : x)));
    say(w.saidPlay);
""", """    try {
      const [light, dark] = await Promise.all([fresh(sc.light), sc.dark ? fresh(sc.dark) : null]);
      setMade((all) => all.map((x, k) => (k === i ? { light, dark } : x)));
    } catch {
      return say(w.saidLost);
    }
    say(w.saidPlay);
"""),
    ("onClick={() => play(i)}", "onClick={() => void play(i)}"),
)

# A dark version written into the page: a data: address holds a comma, and a site's link check may read a comma in a srcset
# as the end of the address. So the two are plain pictures, and replay.css shows the one that fits the device.
NEXT_REPLAY_DARK = changed(
    NEXT_REPLAY,
    ("""            <picture key={m ? m.light : "first"}>
              {sc.dark ? <source media="(prefers-color-scheme: dark)" srcSet={m?.dark ?? sc.dark} /> : null}
              <img src={m?.light ?? sc.light} alt={sc.alt} lang={sc.altLang === lang ? undefined : sc.altLang} width={sc.width} height={sc.height} decoding="async" />
            </picture>
""", """            <div key={m ? m.light : "first"} data-both={sc.dark ? true : undefined}>
              {[m?.light ?? sc.light, m?.dark ?? sc.dark].map((src, k) =>
                // eslint-disable-next-line @next/next/no-img-element -- the picture is written into the page
                src ? <img key={k} src={src} alt={sc.alt} lang={sc.altLang === lang ? undefined : sc.altLang} width={sc.width} height={sc.height} decoding="async" /> : null,
              )}
            </div>
"""),
)
NEXT_STYLE_DARK = """/* A picture with a light and a dark version: only the one for the device's scheme is shown, or read out. */
.replay .replay-scene [data-both]>img:last-child{display:none}
@media (prefers-color-scheme: dark){.replay .replay-scene [data-both]>img:first-child{display:none}.replay .replay-scene [data-both]>img:last-child{display:block}}
"""

NEXT_PAGE = """/* The replay page%(which)s: every picture on this home's GitHub page, each with a button that plays it again. A
   README allows no button, so the profile links here. Written by my-template's scripts/make-replay.py; run it again
   rather than editing. The title is written whole, so it names the page on any site, with or without a title template. */
import type { Metadata } from "next";
import Replay from "%(up)sReplay";
import { replay } from "%(up)sscenes";
import "%(up)sreplay.css";

const w = replay.langs.%(lang)s;

export const metadata: Metadata = {
  title: { absolute: `${w.title} | ${replay.home}` },
  description: w.description,%(alternates)s
};

export default function ReplayPage%(suffix)s() {
  return <Replay lang="%(lang)s" />;
}
"""


NEXT_STYLE = """/* The replay page's own look, scoped to .replay. It takes its words' colour and its theme from the site; only the
   button wears the home's colour, chosen so its words read on it (contrast checked when written). */
.replay{--btn:#%(light_btn)s;--btn-ink:#%(light_btn_ink)s;width:100%%;max-width:62rem;margin:0 auto;padding:2.5rem 1.25rem 3rem;box-sizing:border-box}
.replay .replay-kicker{margin:0 0 .25rem;font-size:.8rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;opacity:.8}
.replay h1{margin:0 0 .5rem;font-size:clamp(1.6rem,3.2vw,2.2rem);line-height:1.15}
.replay .replay-lede{margin:0 0 1.25rem;max-width:46rem;line-height:1.55}
.replay .replay-calm{margin:0 0 1rem;padding:.6rem .8rem;border-left:4px solid var(--btn);background:color-mix(in srgb,currentColor 7%%,transparent);border-radius:6px;max-width:46rem;line-height:1.5}
.replay .replay-calm[hidden]{display:none}
.replay .replay-scene{margin:0 0 1.6rem;padding:0;border:1px solid color-mix(in srgb,currentColor 22%%,transparent);background:color-mix(in srgb,currentColor 5%%,transparent);border-radius:14px;overflow:hidden}
.replay .replay-scene img{display:block;width:100%%;height:auto}
.replay figcaption{display:flex;flex-wrap:wrap;align-items:center;gap:.5rem 1rem;padding:.75rem 1rem .9rem;line-height:1.45}
.replay .replay-words{flex:1 1 20rem;min-width:0}
.replay .replay-name{display:block;font-weight:700}
.replay .replay-alt{display:block;opacity:.82;font-size:.92rem}
.replay .replay-btn{flex:0 0 auto;font:inherit;font-weight:700;font-size:.95rem;padding:.55rem 1rem;min-height:44px;border-radius:999px;border:2px solid color-mix(in srgb,currentColor 35%%,var(--btn));background:var(--btn);color:var(--btn-ink);cursor:pointer}
.replay .replay-btn:focus-visible{outline:3px solid currentColor;outline-offset:3px}
.replay .replay-say{flex:1 0 100%%;min-height:1.2em;margin:0;font-size:.9rem;opacity:.82}
.replay .replay-note{opacity:.82;font-size:.9rem;max-width:46rem;line-height:1.5}
"""


def write_next(folder, home, kicker, scenes, every, style, twins=(), files=None):
    """A built (Next.js) site: the page, its section and buttons, its look, and the pictures as data, in
    src/app/replay/. For each twin language (es), a page at src/app/<lang>/replay/ in that language, both naming each
    other as their language twins. With `files`, a folder inside the site's public/, the pictures are copied there and
    the page holds only their addresses."""
    import json
    at = None
    if files:
        parts = files.parts
        if "public" not in parts or parts[-1] == "public":
            sys.exit("make-replay: --files takes a folder inside the site's public/, for example public/assets/replay")
        at = "/" + "/".join(parts[len(parts) - parts[::-1].index("public"):]) + "/"
        files.mkdir(parents=True, exist_ok=True)
        put = {}
        for f in (s[k] for s in scenes for k in ("light", "dark") if s.get(k)):
            if put.setdefault(f.name, f.read_bytes()) != f.read_bytes():
                sys.exit(f"make-replay: two different pictures are named {f.name}; --files keeps each under its own name")
        for name, data in put.items():
            (files / name).write_bytes(data)
    paired = not files and any(s.get("dark") for s in scenes)
    langs = ("en",) + tuple(twins)
    folder.mkdir(parents=True, exist_ok=True)
    data = {"home": kicker or home,
            "langs": {k: {"title": SAYS[k]["title"], "button": SAYS[k]["button"], "lede": SAYS[k]["lede"](home, len(scenes)),
                          "description": SAYS[k]["description"](home), "calm": SAYS[k]["calm"], "saidCalm": SAYS[k]["saidCalm"],
                          "saidPlay": SAYS[k]["saidPlay"], "note": SAYS[k]["noteFiles" if files else "note"], "noscript": SAYS[k]["noscript"],
                          **({"saidLost": SAYS[k]["saidLost"]} if files else {})} for k in langs},
            "scenes": [facts(s, every, langs, at) for s in scenes]}
    head = ("/* The pictures on this home's GitHub page, written into the page, and the page's words in each language. Written\n"
            "   by my-template's scripts/make-replay.py from the profile README; run it again rather than editing. */\nexport const replay = ")
    if files:
        head = head.replace("written into the page, and the page's words", "files of this site, and the page's words", 1)
    (folder / "scenes.ts").write_text(head + json.dumps(data, ensure_ascii=False, indent=2) + " as const;\n\nexport type Lang = keyof typeof replay.langs;\n", encoding="utf-8")
    (folder / "Replay.tsx").write_text(NEXT_REPLAY_FILES if files else NEXT_REPLAY_DARK if paired else NEXT_REPLAY, encoding="utf-8")
    (folder / "replay.css").write_text(NEXT_STYLE % style + (NEXT_STYLE_DARK if paired else ""), encoding="utf-8")

    def alternates(lang):
        if not twins:
            return ""
        all_ = ", ".join([f'en: "/replay/"'] + [f'{t}: "/{t}/replay/"' for t in twins] + ['"x-default": "/replay/"'])
        here = "/replay/" if lang == "en" else f"/{lang}/replay/"
        return f'\n  alternates: {{ canonical: "{here}", languages: {{ {all_} }} }},'
    (folder / "page.tsx").write_text(NEXT_PAGE % {"which": "", "up": "./", "lang": "en", "alternates": alternates("en"), "suffix": ""}, encoding="utf-8")
    written = [folder / f for f in ("scenes.ts", "Replay.tsx", "page.tsx", "replay.css")]
    for t in twins:
        twin = folder.parent / t / "replay"
        twin.mkdir(parents=True, exist_ok=True)
        (twin / "page.tsx").write_text(NEXT_PAGE % {"which": f" in its {t} twin", "up": "../../replay/", "lang": t, "alternates": alternates(t), "suffix": t.capitalize()}, encoding="utf-8")
        written.append(twin / "page.tsx")
    return sum(len(f.read_bytes()) for f in written)


def fragment(home, scenes, every, kicker):
    figs = []
    for i, s in enumerate(scenes, 1):
        text = s["light"].read_text(encoding="utf-8")
        light = data_uri(text)
        box = re.search(r'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', text)
        w, h = (round(float(box.group(1))), round(float(box.group(2)))) if box else (1200, 260)  # each picture keeps its own shape
        if "-again-" in text:
            how = f"on GitHub it plays once, then again by itself {mb.every_words(every)}" if every else "on GitHub it plays once"
        elif re.search(r"animation:[^;}]*infinite", text) and not re.search(r"animation:(?![^;}]*infinite)[^;}]*\b(both|forwards)\b", text):
            how = "on GitHub it moves without end"
        else:
            how = "on GitHub it plays once"
        source = f'<source media="(prefers-color-scheme: dark)" srcset="{data_uri(s["dark"].read_text(encoding="utf-8"), srcset=True)}">' if s.get("dark") else ""
        figs.append(f'''<figure class="replay-scene" id="scene-{i}">
  <picture>{source}<img src="{light}" alt="{esc(s["alt"])}" width="{w}" height="{h}" decoding="async"></picture>
  <figcaption>
    <span class="replay-words"><span class="replay-name" id="scene-{i}-name">{esc(s["name"])}</span><span class="replay-alt">{esc(s["where"])} · {how}</span></span>
    <button type="button" class="replay-btn" data-again aria-describedby="scene-{i}-name" hidden>Play it again</button>
    <span class="replay-say" role="status" aria-live="polite"></span>
  </figcaption>
</figure>''')
    return f'''<section class="replay" aria-labelledby="replay-h">
<p class="replay-kicker">{esc(kicker)}</p>
<h1 id="replay-h">Play it again</h1>
<p class="replay-lede">The {"pictures" if len(scenes) > 1 else "picture"} on the GitHub page of {esc(home)}, {"each with a button" if len(scenes) > 1 else "with a button"} that plays it from the start whenever you like.</p>
<p class="replay-calm" data-calm hidden>Your device asks for less motion, so every picture here shows finished and holds still, as it does on GitHub. That is on purpose: the buttons say so instead of playing.</p>
{chr(10).join(figs)}
<noscript><p class="replay-note">The buttons need the page's small script. Without it, reloading the page plays every picture again.</p></noscript>
<p class="replay-note">Nothing on this page is fetched from elsewhere: every picture is written into the page itself.</p>
<script>{SCRIPT}</script>
</section>'''


def standalone(home, frag, style, site, lang):
    back = f'<p class="replay-back"><a href="{esc(site)}">Back to {esc(home)}</a></p>' if site else ""
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>Play it again · {esc(home)}</title>
<meta name="description" content="The pictures on {esc(home)}'s GitHub page, each with a button that plays it again.">
<link rel="icon" href="data:,">
<style>
html{{background:var(--page,#fff)}}
:root{{--page:#{style["light_bg"]}}}
@media (prefers-color-scheme: dark){{:root{{--page:#{style["dark_bg"]}}}}}
body{{margin:0;padding:2rem 1.25rem;font-family:system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;background:var(--page)}}
.replay a{{color:inherit}}
.replay .replay-back{{margin:0 0 1rem}}
{STYLE % style}
</style>
</head>
<body>
<main>
{frag.replace('<section class="replay" aria-labelledby="replay-h">', '<section class="replay" aria-labelledby="replay-h">' + chr(10) + back, 1)}
</main>
</body>
</html>
'''


def into(page, frag, style, site, home):
    """Sets the section into one of the site's own pages, keeping its head, bar, foot and scripts."""
    text = page.read_text(encoding="utf-8")
    m = re.search(r"<main\b[^>]*>", text)
    if not m:
        sys.exit(f"make-replay: {page} has no <main> to set the page into")
    end = text.find("</main>", m.end())
    foot = text.find("<footer", m.end())
    stop = foot if 0 <= foot < end else end
    text = text[:m.end()] + "\n" + frag + "\n" + text[stop:]
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    tail = title.group(1).split(" · ")[-1] if title and " · " in title.group(1) else home
    text = re.sub(r"<title>.*?</title>", f"<title>Play it again · {esc(tail)}</title>", text, count=1, flags=re.S)
    text = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda x: x.group(1) + esc(f"The pictures on {home}'s GitHub page, each with a button that plays it again.") + x.group(2), text, count=1)
    if site:
        text = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda x: x.group(1) + site.rstrip("/") + "/replay/" + x.group(2), text, count=1)
        text = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda x: x.group(1) + site.rstrip("/") + "/replay/" + x.group(2), text, count=1)
    text = re.sub(r'\s+aria-current="page"', "", text)
    text = re.sub(r'(<body\b[^>]*\bdata-page=")[^"]*(")', r"\1replay\2", text, count=1)
    return text.replace("</head>", f"<style>\n{STYLE % style}\n</style>\n</head>", 1)


def main():
    ap = argparse.ArgumentParser(description="A home's Play it again page. See the top of this file.")
    ap.add_argument("--home", required=True, help="the home's name, as its own pages write it")
    ap.add_argument("--palette", required=True, help="the home's four shades: deep,mid,primary,tint (hex, no #)")
    ap.add_argument("--profile", action="append", default=[], help="a profile README whose banners and constellations to show")
    ap.add_argument("--extra", action="append", default=[], help='"FILE|NAME|ALT": another banner, after the profile\'s')
    ap.add_argument("--again", type=float, default=180, help="how often the banners repeat by themselves on GitHub, in seconds (0: they do not)")
    ap.add_argument("--kicker", help="the small line above the heading (default: the home's name)")
    ap.add_argument("--site", help="the site's address, for the way back and the canonical link")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--into", metavar="PAGE", help="one of the site's own pages: keep its head, bar and foot, put this in its <main>")
    ap.add_argument("--fragment", action="store_true", help="write only the section and its style")
    ap.add_argument("--next", action="store_true", help="a built Next.js site: --out is the folder src/app/replay/ (page, buttons, look, pictures)")
    ap.add_argument("--twin", action="append", default=[], choices=["es"], help="with --next: the same page in another language the site has, at src/app/<lang>/replay/")
    ap.add_argument("--files", metavar="FOLDER", help="with --next: keep the pictures as files in this folder inside the site's public/, instead of writing them into the page")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    shades = tuple(x.strip().lstrip("#").lower() for x in a.palette.split(","))
    if len(shades) != 4 or not all(re.fullmatch(r"[0-9a-f]{6}", x) for x in shades):
        ap.error("--palette takes four hex colours: deep,mid,primary,tint")
    if a.files and not a.next:
        ap.error("--files goes with --next")
    scenes = [s for p in a.profile for s in scenes_from(Path(p).expanduser())]
    for e in a.extra:
        f, name, alt, where = (e.split("|") + ["", "", ""])[:4]
        scenes.append({"light": Path(f).expanduser(), "dark": None, "alt": alt, "name": name or "A banner", "where": where or "elsewhere in the home"})
    if not scenes:
        sys.exit("make-replay: no banner found to show")
    for s in scenes:
        for k in ("light", "dark"):
            if s.get(k) and not s[k].is_file():
                sys.exit(f"make-replay: no such file {s[k]}")
            if s.get(k):
                bad, _ = mb.lint_svg(s[k].read_text(encoding="utf-8"))
                if bad:
                    sys.exit(f"make-replay: {s[k]} fails the banner check: {bad}")
    style = tones(shades)
    if a.next:
        size = write_next(Path(a.out), a.home, a.kicker or a.home, scenes, a.again, style, a.twin, Path(a.files) if a.files else None)
        print(f"{a.out}: {len(scenes)} picture{'s' if len(scenes) != 1 else ''}, {size / 1024:.1f} KB in {4 + len(a.twin)} files")
        return 0
    frag = fragment(a.home, scenes, a.again, a.kicker or a.home)
    if a.fragment:
        page = f"<style>\n{STYLE % style}\n</style>\n{frag}\n"
    elif a.into:
        page = into(Path(a.into), frag, style, a.site, a.home)
    else:
        page = standalone(a.home, frag, style, a.site, a.lang)
    if re.search(r"""(?:src|href|srcset)=["'](?:https?:)?//""", re.sub(r'<a\b[^>]*>|<link rel="canonical"[^>]*>', "", page)):
        sys.exit("make-replay: the page would load something from elsewhere")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(page, encoding="utf-8")
    print(f"{a.out}: {len(scenes)} picture{'s' if len(scenes) != 1 else ''}, {len(page.encode()) / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
