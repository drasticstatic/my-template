#!/usr/bin/env python3
"""Write the give page from its one data file, or check that the page still matches it.

    python3 -I give/write-give.py            # writes the words into give/index.html
    python3 -I give/write-give.py --check    # changes nothing; exits 1 if anything is out of step

The words are in give.json, beside this script. The page is index.html, beside it too, and holds two marks:

    <!-- give:start (written from give.json by write-give.py) -->
    <!-- give:end -->

Everything between them is written here. The window (give.js) shows the same part of the same page. So there is one
place to change a word, and nothing for the two to disagree about.

It refuses:
  - a way or a quotation that does not say on which page of the owner's it was read, and on which day;
  - a page read that is not on an address listed under "owner_pages";
  - anything shaped like a wallet address, unless "address_given_by" says who gave it and when;
  - a give.json that git would leave out (a .gitignore with *.json does it silently);
  - a file with no plain line saying what the site does not do ("foot");
  - with --check, a page of the site whose foot has no link to the give page, or does not load give.js and give.css.
It uses only Python's standard library and never goes online: reading the owner's page is a person's job.
"""
import html
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
START = "<!-- give:start (written from give.json by write-give.py) -->"
END = "<!-- give:end -->"
WALLET = re.compile(r"\b(0x[0-9a-fA-F]{40}|bc1[02-9ac-hj-np-z]{8,87}|[1-9A-HJ-NP-Za-km-z]{32,44}|[\w-]+\.eth)\b")
DAY = re.compile(r"^\d{1,2} [A-Z][a-z]+ \d{4}$")

problems = []
esc = lambda s: html.escape(s, quote=False)
att = lambda s: html.escape(s, quote=True)


def host(url):
    return urlsplit(url).netloc.lower().removeprefix("www.")


def read_line(read, where, owned):
    if not read or not read.get("page") or not DAY.match(read.get("day", "")):
        problems.append(f"{where}: says nothing about the page it was read on and the day (read: page, name, day).")
        return ""
    if not any((host(read["page"]) + urlsplit(read["page"]).path).startswith(p) for p in owned):
        problems.append(f"{where}: {read['page']} is not one of the owner's own pages (owner_pages).")
    return (f'<p class="give-source">{esc(read.get("before", "Read on"))} <a href="{att(read["page"])}">{esc(read["name"])}</a>, '
            f'<span class="give-day">{esc(read["day"])}</span>.</p>')


def words(g):
    owned = [p.removeprefix("https://").removeprefix("www.") for p in g.get("owner_pages", [])]
    out = [START]
    if g.get("kicker"):
        out.append(f'  <p class="kicker">{esc(g["kicker"])}</p>')
    out.append(f'  <h1 data-give-title>{esc(g["title"])}</h1>')
    out.append('  <div class="give" data-give-words>')
    out.append(f'    <p class="give-lead">{esc(g["lead"])}</p>')
    for part in g["parts"]:
        name = part["title"]
        out.append('    <section class="give-part">')
        out.append(f'      <h2 class="give-h">{esc(name)}</h2>')
        if part.get("text"):
            out.append(f'      <p>{esc(part["text"])}</p>')
        if part.get("steps"):
            out.append('      <ol class="give-steps">')
            out += [f"        <li>“{esc(s)}”</li>" for s in part["steps"]]
            out.append("      </ol>")
        if part.get("quote"):
            out.append(f'      <blockquote class="give-quote">“{esc(part["quote"])}”</blockquote>')
        if part.get("steps") or part.get("quote"):
            out.append("      " + read_line(part.get("read"), name, owned))
        if part.get("ways"):
            out.append('      <ul class="give-ways">')
            for w in part["ways"]:
                out.append("        <li>")
                out.append(f'          <h3 class="give-name">{esc(w["name"])}</h3>')
                if w.get("text"):
                    out.append(f'          <p>{esc(w["text"])}</p>')
                if w.get("quote"):
                    out.append(f'          <blockquote class="give-quote">“{esc(w["quote"])}”</blockquote>')
                out.append(f'          <a class="give-go" href="{att(w["href"])}">{esc(w["label"])}</a>')
                out.append("          " + read_line(w.get("read"), f"{name}: {w['name']}", owned))
                out.append("        </li>")
            out.append("      </ul>")
        if part.get("kept"):
            out.append(f'      <p class="give-kept"><strong>{esc(g.get("kept_word", "Kept."))}</strong> {esc(part["kept"])}</p>')
        if not (part.get("ways") or part.get("kept") or part.get("steps")):
            problems.append(f"{name}: has no way and no kept place, so it would be an empty heading.")
        out.append("    </section>")
    if not g.get("foot"):
        problems.append('there is no "foot": the page has to say what the site does not do.')
    out.append(f'    <p class="give-foot">{esc(g.get("foot", ""))}</p>')
    out.append("  </div>")
    out.append("  " + END)
    return "\n".join(out)


def main():
    check = "--check" in sys.argv[1:]
    g = json.loads((HERE / "give.json").read_text(encoding="utf-8"))
    shown = json.dumps({k: v for k, v in g.items() if not k.startswith("_")}, ensure_ascii=False)
    if WALLET.search(re.sub(r'https?://[^"\s]+', "", shown)) and not g.get("address_given_by"):
        problems.append('something here is shaped like a wallet address, and "address_given_by" does not say who gave it and when.')
    try:
        if subprocess.run(["git", "check-ignore", "-q", "give.json"], cwd=HERE, capture_output=True).returncode == 0:
            problems.append("git ignores give.json, so it would never be committed: add !give/give.json to .gitignore.")
    except OSError:
        pass  # no git here: nothing to say
    page = HERE / "index.html"
    text = page.read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        problems.append("index.html does not hold the two marks, once each.")
    else:
        before, rest = text.split(START)
        after = rest.split(END)[1]
        new = before + words(g) + after
        if check and new != text:
            problems.append("index.html no longer matches give.json: run write-give.py.")
        elif not check and not problems and new != text:
            page.write_text(new, encoding="utf-8")
            print(f"wrote {HERE.name}/index.html")
    if check and HERE.name != "give-page-and-window":  # the pattern's own folder is not a site
        for f in sorted(HERE.parent.rglob("*.html")):
            t = f.read_text(encoding="utf-8")
            if "<footer" not in t:
                continue
            for need in ("data-give-open", "give/give.js", "give/give.css"):
                if need not in t:
                    problems.append(f"{f.relative_to(HERE.parent)}: no {need}.")
    for p in problems:
        print("FAIL  " + p)
    if not problems:
        print("ok    the give page matches give.json, and every way names the owner's page and the day it was read"
              + ("; every page with a foot opens the window" if check else ""))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
