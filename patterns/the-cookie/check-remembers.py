#!/usr/bin/env python3
"""Check that a site keeps nothing on a device that is not on its list, and loads nothing it does not name.

Run it from the top of the site (the folder that is served), or name the folder:

    python3 -I check-remembers.py [SITE] [--list PATH]

The list is the site's remembers.js (or remembers.ts): every item the site keeps in the browser's storage, by its
real name. The cookie in the corner shows that list, so the list has to be whole. The pattern, and the two rules:
my-template patterns/the-cookie/README.md.

What it does:
  1. Reads the list: the prefix, every name, the answer, the files allowed to touch storage (`writers`) and the
     other addresses a page asks for files (`loadsFrom`).
  2. Reads every page and script of the site (the files git knows, or every file when it is not a repository)
     and finds each place the browser's storage or a cookie is touched.
  3. Fails if a file that is not a writer touches storage, if a name is kept or read that is not on the list,
     if anything sets a cookie, if something is kept outside the browser's simple storage, if the welcome kit
     (arrival.js) is older than 1.7.0 or keeps a name the list leaves out, if a page loads a file from an
     address the list does not name, if a copy of the cookie (cookie.js) is older than 1.2.0, or if the site
     has two languages and the card's words are not in each (the list's `i18n`).

It exits with 1 if something is wrong, otherwise 0. It uses only Python's standard library and never goes online.
The headless network list is still the last word on what a page asks for: a script can build an address this
check cannot see.
"""
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

PAGES = {".html", ".htm", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".astro", ".vue", ".svelte", ".css"}
# Built output and local analysis (graphify-out is a private map of the code, never published) are not the site.
SKIP_DIRS = {"node_modules", ".git", ".next", "out", "dist", ".astro", "coverage", "graphify-out"}


def usage(msg):
    sys.exit(f"check-remembers: {msg}\nusage: python3 -I check-remembers.py [SITE] [--list PATH]")


args = sys.argv[1:]
listpath = None
if "--list" in args:
    i = args.index("--list")
    if i + 1 >= len(args):
        usage("--list needs a path")
    listpath = args[i + 1]
    del args[i : i + 2]
site = Path(args[0] if args else ".").resolve()
if not site.is_dir():
    usage(f"{site} is not a folder")


def files():
    """Every file of the site: what git knows (tracked, or new and not ignored), else a walk."""
    try:
        out = subprocess.run(
            ["git", "-C", str(site), "ls-files", "-co", "--exclude-standard", "-z", "."],
            capture_output=True, check=True,
        ).stdout.decode("utf-8", "replace")
        found = [site / p for p in out.split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        found = []
        for d, dirs, names in os.walk(site):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
            found += [Path(d) / n for n in names]
    return sorted(p for p in found if p.is_file() and not (set(p.relative_to(site).parts) & SKIP_DIRS))


every = files()
if listpath:
    lst = (site / listpath).resolve()
else:
    cands = [p for p in every if p.name in ("remembers.js", "remembers.ts")]
    if len(cands) != 1:
        usage(f"found {len(cands)} list files named remembers.js or remembers.ts; name one with --list")
    lst = cands[0]
if not lst.is_file():
    usage(f"no list file at {lst}")
rel_list = lst.relative_to(site).as_posix()
text = lst.read_text(encoding="utf-8")
# The list's comments may show examples (v1.1): only what is outside them counts.
text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
text = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("//"))


def block(src, name, opener):
    """The text of `name: { ... }` or `name: [ ... ]`, braces counted, strings respected."""
    m = re.search(r"\b" + name + r"\s*:\s*" + re.escape(opener), src)
    if not m:
        return None
    closer = {"{": "}", "[": "]"}[opener]
    depth, i, quote = 0, m.end() - 1, None
    while i < len(src):
        c = src[i]
        if quote:
            if c == "\\":
                i += 1
            elif c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif c == opener:
            depth += 1
        elif c == closer:
            depth -= 1
            if depth == 0:
                return src[m.end() : i]
        i += 1
    return None


m = re.search(r'\bprefix\s*:\s*"([^"]*)"', text)
prefix = m.group(1) if m else ""
names = re.findall(r'^\s*key\s*:\s*"([^"]+)"', text, re.M)
items_block = block(text, "items", "[") or ""
items = re.findall(r'^\s*key\s*:\s*"([^"]+)"', items_block, re.M)
answer_block = block(text, "answer", "{")
answer = None
if answer_block:
    m = re.search(r'\bkey\s*:\s*"([^"]+)"', answer_block)
    answer = m.group(1) if m else None
m = re.search(r'\baddress\s*:\s*"([^"]+)"', text)
address = m.group(1).lower() if m else ""

writers = {}
wb = block(text, "writers", "{") or ""
for wm in re.finditer(r'"([^"]+)"\s*:\s*(\{|"(?:[^"\\]|\\.)*")', wb):
    keys = []
    if wm.group(2) == "{":
        rest = wb[wm.end(2) :]
        close = rest.find("}")
        inner = rest[:close] if close >= 0 else ""
        kb = re.search(r"\bkeys\s*:\s*\[(.*?)\]", inner, re.S)
        keys = re.findall(r'"([^"]+)"', kb.group(1)) if kb else []
    writers[wm.group(1)] = keys
hosts = {}
lb = block(text, "loadsFrom", "[") or ""
for hm in re.finditer(r'\bhost\s*:\s*"([^"]+)"', lb):
    hosts[hm.group(1).lower()] = False

failed = 0


def fail(msg):
    global failed
    print(f"FAIL  {msg}")
    failed += 1


def listed(name):
    for n in names:
        if n.endswith("*") and name.startswith(n[:-1]):
            return True
        if name == n:
            return True
    return False


print(f"The list: {rel_list}")
# v1.1: the languages the card must speak. The list's own `languages: ["en", "es"]`, and the welcome kit's
# (org.js `languages: { list: [{ id: ... }] }`), read further down; `base` is the language the list is written in.
m = re.search(r'\bbase\s*:\s*"([^"]+)"', text)
base = (m.group(1) if m else "en").lower()
langs = set()
m = re.search(r"\blanguages\s*:\s*\[([^\]]*)\]", text)
if m:
    langs |= {x.lower() for x in re.findall(r'"([^"]+)"', m.group(1))}
i18n_block = block(text, "i18n", "{") or ""

if items and not answer:
    fail("the list keeps items but names no answer: a visitor would have no way to say no.")
for n in items + ([answer] if answer else []):
    if prefix and not n.startswith(prefix):
        fail(f"{n} is on the list but does not start with the prefix {prefix}")
for w, keys in writers.items():
    for k in keys:
        if not listed(k):
            fail(f"{w} keeps {k} (the list says so under writers), but {k} is not on the list.")


def strip(code, suffix):
    if suffix in (".html", ".htm", ".astro", ".vue", ".svelte"):
        code = re.sub(r"<!--.*?-->", "", code, flags=re.S)
    code = re.sub(r"/\*.*?\*/", "", code, flags=re.S)
    return "\n".join(line for line in code.splitlines() if not line.lstrip().startswith("//"))


touches = re.compile(r"\b(localStorage|sessionStorage)\b")
cookies = re.compile(r"document\.cookie|\bcookieStore\b")
deeper = re.compile(r"\bindexedDB\b|\bcaches\s*\.\s*(open|match|keys|delete|has)\b")
literal = re.compile(r"""(?:localStorage|sessionStorage)\s*\.\s*(?:getItem|setItem|removeItem)\(\s*(["'`])([^"'`$]*)\1""")
through = re.compile(r"""Remember\s*\.\s*(?:get|set)\(\s*(["'`])([^"'`$]*)\1""")

# Where a page asks for a file: tags that load, a stylesheet's url() and @import, and a script's fetch, import
# and .src. A link a visitor follows is not a request, so <a href> is left alone.
loads_html = re.compile(r"""<(?:script|img|iframe|source|video|audio|embed|track|input)\b[^>]*?\s(?:src|srcset|poster)\s*=\s*["']([^"']+)["']""", re.I)
link_tag = re.compile(r"<link\b[^>]*>", re.I)
loads_css = re.compile(r"""url\(\s*["']?([^"')\s]+)|@import\s+(?:url\()?\s*["']([^"']+)""", re.I)
loads_js = re.compile(r"""(?:\bfetch|\bimport|\bimportScripts)\(\s*["'`]([^"'`]+)|\.src\s*=\s*["'`]([^"'`]+)|\bnew\s+(?:Worker|EventSource|WebSocket)\(\s*["'`]([^"'`]+)""")


def outside(url):
    url = url.strip().split()[0] if url.strip() else ""
    if not re.match(r"^(https?:)?//", url, re.I) and not re.match(r"^wss?://", url, re.I):
        return None
    host = (urlsplit(url if not url.startswith("//") else "https:" + url).hostname or "").lower()
    if not host or "<" in url or host in ("localhost", "127.0.0.1"):
        return None
    if address and (host == address or host.endswith("." + address)):
        return None
    return host


found_hosts = {}
for path in every:
    if path.suffix.lower() not in PAGES:
        continue
    rel = path.relative_to(site).as_posix()
    if path.resolve() == lst:
        continue
    raw = path.read_text(encoding="utf-8", errors="replace")
    if raw.lstrip().startswith("/*! The cookie"):
        # The pattern's own script or stylesheet: it touches storage only for what the list names. From 1.1 its
        # card says what is fetched from elsewhere, speaks the site's languages and leads back to the welcome.
        vm0 = re.search(r"the-cookie · v(\d+)\.(\d+)\.(\d+)", raw[:200])
        if not vm0 or tuple(int(x) for x in vm0.groups()) < (1, 2, 0):
            fail(f"{rel} is a copy of the cookie older than 1.2.0: copy cookie.js and cookie.css again from the pattern.")
        else:
            print(f"ok    {rel} is the cookie {'.'.join(vm0.groups())}")
        continue
    code = strip(raw, path.suffix.lower())

    for u in loads_html.findall(code):
        for part in u.split(","):
            h = outside(part)
            if h:
                found_hosts.setdefault(h, set()).add(rel)
    for tag in link_tag.findall(code):
        rel_m = re.search(r"""\brel\s*=\s*["']([^"']+)["']""", tag, re.I)
        href_m = re.search(r"""\bhref\s*=\s*["']([^"']+)["']""", tag, re.I)
        kinds = (rel_m.group(1).lower() if rel_m else "").split()
        if href_m and set(kinds) & {"stylesheet", "preload", "modulepreload", "prefetch", "preconnect", "dns-prefetch", "icon", "apple-touch-icon", "manifest", "mask-icon"}:
            h = outside(href_m.group(1))
            if h:
                found_hosts.setdefault(h, set()).add(rel)
    if path.suffix.lower() in (".css", ".html", ".htm", ".astro", ".vue", ".svelte"):
        for a, b in loads_css.findall(code):
            h = outside(a or b)
            if h:
                found_hosts.setdefault(h, set()).add(rel)
    if path.suffix.lower() != ".css":
        for groups in loads_js.findall(code):
            for u in groups:
                h = outside(u) if u else None
                if h:
                    found_hosts.setdefault(h, set()).add(rel)

    for _, key in through.findall(code):
        if not listed(key):
            fail(f"{rel} keeps or reads \"{key}\" through Remember, which is not on the list.")
    if not (touches.search(code) or cookies.search(code) or deeper.search(code)):
        continue
    if cookies.search(code):
        fail(f"{rel} touches cookies. The site sets none.")
    if deeper.search(code):
        fail(f"{rel} keeps something outside the browser's simple storage, which the list does not cover.")
    before = failed
    if rel not in writers:
        fail(f"{rel} touches the browser's storage, but the list does not name it among the writers.")
    for _, key in literal.findall(code):
        if key and not listed(key):
            fail(f"{rel} keeps or reads \"{key}\", which is not on the list.")
    if failed == before:
        print(f"ok    {rel} touches storage, as the list says it may")

# The welcome kit (changelog-template/arrival) keeps its own names, built from the key in org.js.
kit = next((w for w in writers if w.endswith("arrival.js")), None)
if kit:
    kit_path = site / kit
    org_path = kit_path.with_name("org.js")
    if not kit_path.is_file() or not org_path.is_file():
        fail(f"{kit} is a writer, but it or the org.js beside it is missing.")
    else:
        vm = re.search(r'var VERSION = "(\d+)\.(\d+)\.(\d+)"', kit_path.read_text(encoding="utf-8"))
        if not vm or tuple(int(x) for x in vm.groups()) < (1, 7, 0):
            fail(f"{kit} is older than kit 1.7.0, the first with Welcome in the footer and the guide (1.6 was the first to read the answer and the browser's signal).")
        org = strip(org_path.read_text(encoding="utf-8"), ".js")
        sb = block(org, "storage", "{") or ""
        km = re.search(r'\bkey\s*:\s*(?:"([^"]+)"|([A-Za-z_$][\w$]*))', sb)
        kit_key = "arrival"
        if km and km.group(1):
            kit_key = km.group(1)
        elif km:
            vm2 = re.search(r"\b(?:var|let|const)\s+" + re.escape(km.group(2)) + r'\s*=\s*"([^"]+)"', org)
            kit_key = vm2.group(1) if vm2 else kit_key
        am = re.search(r'\banswer\s*:\s*"([^"]+)"', sb)
        kit_answer = am.group(1) if am else kit_key + ":remember"
        need = [kit_key, kit_key + ":visits"]
        if re.search(r"\blanguages\s*[:=]", org):
            need.append(kit_key + ":langnote:*")
            lm = re.search(r"\blanguages\s*[:=]\s*\{\s*list\s*:\s*\[(.*?)\]", org, re.S)
            if lm:
                langs |= {x.lower() for x in re.findall(r'\bid\s*:\s*"([^"]+)"', lm.group(1))}
        # Names an earlier version of the site kept, which the kit still reads once so a choice carries over.
        lb2 = re.search(r"\blegacy\s*:\s*\{([^}]*)\}", sb)
        for lit, ident in re.findall(r'"([^"]+)"|\b([A-Z_][A-Z0-9_]*)\b', lb2.group(1) if lb2 else ""):
            if lit:
                need.append(lit)
            elif ident:
                vm3 = re.search(r"\b(?:var|let|const)\s+" + re.escape(ident) + r'\s*=\s*"([^"]+)"', org)
                if vm3:
                    need.append(vm3.group(1))
        before = failed
        for n in need:
            if n not in names:
                fail(f"the welcome kit keeps or reads {n} on this site, but it is not on the list.")
        if answer != kit_answer:
            fail(f"the welcome kit reads its answer from {kit_answer}, but the list's answer is {answer}.")
        if failed == before:
            print(f"ok    {kit}: the welcome kit's names ({', '.join(need)}) and its answer are on the list")

# v1.1: on a site with two languages the card speaks both: words, every item, every address.
for lang in sorted(langs - {base}):
    lb3 = block(i18n_block, lang, "{") if i18n_block else None
    if lb3 is None:
        lb3 = block(i18n_block, '"' + lang + '"', "{") if i18n_block else None
    if lb3 is None:
        fail(f"the site speaks {lang}, but the list has no words for the card in it (i18n.{lang}).")
        continue
    before = failed
    wb3 = block(lb3, "words", "{") or ""
    for wk in ("label", "title"):
        if not re.search(r"\b" + wk + r"\s*:", wb3):
            fail(f"i18n.{lang}.words has no {wk}: the cookie's name would stay in {base}.")
    ib3 = block(lb3, "items", "{") or ""
    for n in items + ([answer] if answer else []):
        if '"' + n + '"' not in ib3:
            fail(f"i18n.{lang}.items has no words for {n}.")
    hb3 = block(lb3, "loadsFrom", "{") or ""
    for h in hosts:
        if '"' + h + '"' not in hb3:
            fail(f"i18n.{lang}.loadsFrom has no words for {h}.")
    if failed == before:
        print(f"ok    the card speaks {lang} too: its words, every item and every address")

for h in sorted(found_hosts):
    if h in hosts:
        hosts[h] = True
        print(f"ok    a page loads files from {h}, and the list names it")
    else:
        fail(f"{', '.join(sorted(found_hosts[h]))} load(s) a file from {h}, which the list does not name under loadsFrom.")
for h, seen in sorted(hosts.items()):
    if not seen:
        print(f"note  the list names {h} under loadsFrom, but no page here was found loading from it (a script may).")

print(f"\nThe names on the list: {', '.join(names) if names else 'none'}")
if not items:
    print("      the site keeps nothing, so its card says so and shows no button.")
print(f"Loads from elsewhere: {', '.join(sorted(hosts)) if hosts else 'nothing'}")
if failed:
    print(f"\n{failed} thing(s) to put right.")
else:
    print("ok    nothing is kept that is not on the list, no cookie is set, and nothing loads from an address the list does not name.")
sys.exit(1 if failed else 0)
