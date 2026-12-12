/*! The cookie · what this site remembers · my-template patterns/the-cookie · v1.0.0
 *
 * Copy this file unchanged. Everything that belongs to one site (its words, its list, what it loads from
 * elsewhere) is in that site's list file, remembers.js, and its look is in that site's own stylesheet.
 *
 * Load the list first, then this file, at the end of the body (or both with defer), before any script of the
 * site's own that keeps something through window.Remember:
 *   <link rel="stylesheet" href="/cookie/cookie.css">
 *   <script src="/cookie/remembers.js"></script>
 *   <script src="/cookie/cookie.js"></script>
 *
 * What it does:
 *   - Draws the cookie: a real button, bottom left, that never moves. It is a drawing: no cookie is set.
 *   - Pressing it opens the card, the browser's own dialog: every item this site keeps on the device, by its
 *     real name, what it is for and what is there now; whether anything is sent anywhere; one button.
 *   - The button, "Ask this site not to remember", clears every listed item (and anything else under the
 *     site's prefix) and keeps one answer, the word "no". Pressed again it reads "Let this site remember again".
 *   - A browser's Global Privacy Control signal counts as the same answer, and then not even the answer is kept.
 *   - A site that keeps nothing says so in one sentence, and shows no button.
 *
 * For the site's own scripts, window.Remember:
 *   Remember.keeps()                 may the site keep anything now? false after "no", or with the signal
 *   Remember.get(key) / .set(key, v) read and keep a listed item; set refuses after "no" and for unlisted names
 *   Remember.firstPageOfVisit()      true when this page was reached from another address (or typed in), not by
 *                                    moving within this one: how a welcome is offered once a visit with nothing kept
 *   Remember.open()                  opens the card
 * and a "remember:change" event on window ({ detail: { keep: true | false } }) when the answer changes.
 *
 * It sets no cookie, makes no request, and keeps nothing of its own except the answer.
 */
(function () {
  "use strict";
  var L = window.REMEMBERS;
  if (!L || window.Remember) return;

  var doc = document;
  var root = doc.documentElement;

  var W = {
    label: "What this site remembers",
    title: "What this site remembers",
    lead: "Everything this site keeps is kept on this device, in this browser's own storage, under the names below. There is nothing else.",
    none: "This site keeps nothing on this device: nothing in the browser's storage, and no cookies.",
    now: "On this device now:",
    nothing: "nothing",
    kept: "something is kept",
    close: "Close",
    sent: "",
    ask: "Ask this site not to remember",
    asked: "Done. This site has cleared everything above, and from now on it keeps only your answer.",
    standing: "This site has been asked not to remember. It keeps only your answer.",
    undo: "Let this site remember again",
    undone: "This site remembers again.",
    signal: "This browser sends the Global Privacy Control signal. This site takes that as the same answer: it has cleared everything above and keeps nothing, not even the answer.",
    blocked: "This browser does not let this site keep anything, so nothing is kept.",
  };
  for (var w in L.words || {}) W[w] = L.words[w];

  var prefix = L.prefix || "";
  var items = L.items || [];
  var answer = L.answer || null;
  var beside = L.beside || [];
  var listed = items.slice();
  if (answer) listed.push(answer);
  beside.forEach(function (g) {
    listed = listed.concat(g.items || []);
  });

  /* ── the browser's storage, every touch guarded ─────────────────────────────────────── */
  function area(k) {
    return k && k.store === "session" ? window.sessionStorage : window.localStorage;
  }
  function wild(k) {
    return k.key.slice(-1) === "*";
  }
  function stem(k) {
    return k.key.slice(0, -1);
  }
  function readable() {
    try {
      return typeof window.localStorage.length === "number";
    } catch (e) {
      return false;
    }
  }
  function signal() {
    try {
      return navigator.globalPrivacyControl === true;
    } catch (e) {
      return false;
    }
  }
  function said() {
    if (!answer) return false;
    try {
      return area(answer).getItem(answer.key) === "no";
    } catch (e) {
      return false;
    }
  }
  function keeps() {
    return items.length > 0 && readable() && !signal() && !said();
  }
  /* What is kept under a listed name right now: the value, or for a name ending in * how many are kept. */
  function now(k) {
    try {
      var s = area(k);
      if (!wild(k)) return s.getItem(k.key);
      var n = 0;
      for (var i = 0; i < s.length; i++) if ((s.key(i) || "").indexOf(stem(k)) === 0) n++;
      return n ? String(n) : null;
    } catch (e) {
      return null;
    }
  }
  function onList(name) {
    for (var i = 0; i < listed.length; i++) {
      var k = listed[i];
      if (wild(k) ? name.indexOf(stem(k)) === 0 : name === k.key) return true;
    }
    return false;
  }
  function mine(name) {
    return (prefix && name.indexOf(prefix) === 0) || onList(name);
  }
  /* Clear every listed name and everything under the prefix, in both storages. The answer is kept apart,
     unless the browser sends the signal: then not even the answer stays. */
  function clear() {
    var dropAnswer = signal();
    ["localStorage", "sessionStorage"].forEach(function (where) {
      try {
        var s = window[where]; /* reading it can throw where storage is blocked */
        for (var i = s.length - 1; i >= 0; i--) {
          var name = s.key(i);
          if (!name || !mine(name)) continue;
          if (answer && name === answer.key && !dropAnswer) continue;
          s.removeItem(name);
        }
      } catch (e) {
        /* A browser that keeps nothing has nothing to clear. */
      }
    });
  }
  function tell(keep) {
    var ev;
    try {
      ev = new CustomEvent("remember:change", { detail: { keep: keep } });
    } catch (e) {
      ev = doc.createEvent("CustomEvent");
      ev.initCustomEvent("remember:change", false, false, { keep: keep });
    }
    window.dispatchEvent(ev);
  }

  /* As the page opens: with the answer, or the signal, what was kept before is cleared at once. */
  if (items.length && (signal() || said())) {
    clear();
    root.setAttribute("data-remember", "no");
  }

  function firstPageOfVisit() {
    try {
      var nav = performance.getEntriesByType && performance.getEntriesByType("navigation")[0];
      if (nav && (nav.type === "reload" || nav.type === "back_forward")) return false;
    } catch (e) {}
    if (!doc.referrer) return true;
    try {
      return new URL(doc.referrer).origin !== location.origin;
    } catch (e) {
      return true;
    }
  }

  /* ── the cookie, drawn ─────────────────────────────────────────────────────────────── */
  /* A round biscuit with a bite of three teeth out of its upper right, six chips and two crumbs. Every colour and
     the line weight come from the site's stylesheet (cookie.css lists the variables). */
  var DRAWING =
    '<svg class="cookie-drawing" viewBox="0 0 32 32" aria-hidden="true" focusable="false">' +
    '<path class="cookie-dough" d="M28.39 17.64A12.5 12.5 0 1 1 19.38 3.97A4 4 0 0 0 25.02 6.11A4.3 4.3 0 0 0 28.39 11.75A3.9 3.9 0 0 0 28.39 17.64Z"/>' +
    '<g class="cookie-chips">' +
    '<path d="M9 10.2l2.4-.6.5 2.1-2.1.9z"/><path d="M14.2 15.6l2.6.3-.4 2.4-2.4-.6z"/><path d="M8.4 18.6l2-.9 1 1.9-2 .8z"/>' +
    '<path d="M18.8 20.4l2.5-.2.3 2.2-2.4.4z"/><path d="M13.6 23.4l2.2.6-.8 2-1.9-.9z"/><path d="M19.6 11.2l1.8.4-.5 1.8-1.6-.6z"/>' +
    "</g>" +
    '<g class="cookie-crumbs"><circle cx="29.7" cy="8.3" r=".75"/><circle cx="27.4" cy="3.4" r=".55"/></g>' +
    "</svg>";

  function el(tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  var button, card, body, actions, act, state, opener;

  function row(k) {
    var li = el("li", "cookie-item");
    li.appendChild(el("code", "cookie-key", k.key));
    var what = el("span", "cookie-what");
    if (k.name) what.appendChild(el("strong", null, k.name + ". "));
    what.appendChild(doc.createTextNode(k.text || ""));
    li.appendChild(what);
    var v = now(k);
    var shown = v === null ? W.nothing : wild(k) ? v + " kept" : k.shown ? "“" + v + "”" : W.kept;
    li.appendChild(el("span", "cookie-now", W.now + " " + shown));
    return li;
  }
  function list(ks) {
    var ul = el("ul", "cookie-list");
    ks.forEach(function (k) {
      ul.appendChild(row(k));
    });
    return ul;
  }

  function mode() {
    if (!items.length) return "none";
    if (!readable()) return "blocked";
    if (signal()) return "signal";
    return said() ? "asked" : "remembers";
  }

  function draw(message) {
    var m = mode();
    body.textContent = "";
    if (m === "none") {
      body.appendChild(el("p", "cookie-lead", W.none));
    } else {
      body.appendChild(el("p", "cookie-lead", W.lead));
      body.appendChild(list(answer ? items.concat([answer]) : items));
    }
    /* Other sites at the same address: what they keep, or a plain word that they are not on this list. */
    beside.forEach(function (g) {
      if (g.title) body.appendChild(el("h3", "cookie-sub", g.title));
      if (g.lead) body.appendChild(el("p", "cookie-note", g.lead));
      if (g.items && g.items.length) body.appendChild(list(g.items));
      if (g.caveat) body.appendChild(el("p", "cookie-note", g.caveat));
    });
    if (W.sent) body.appendChild(el("p", "cookie-sent", W.sent));

    actions.hidden = !answer || !(m === "remembers" || m === "asked");
    act.textContent = m === "asked" ? W.undo : W.ask;
    var line = message || (m === "asked" ? W.standing : m === "signal" ? W.signal : m === "blocked" ? W.blocked : "");
    state.textContent = line;
    state.hidden = !line;
  }

  function ask() {
    clear();
    try {
      area(answer).setItem(answer.key, "no");
    } catch (e) {
      /* A browser that keeps nothing has nothing to clear. */
    }
    root.setAttribute("data-remember", "no");
    tell(false);
    draw(W.asked);
    if (state.scrollIntoView) state.scrollIntoView({ block: "nearest" });
  }
  function undo() {
    try {
      area(answer).removeItem(answer.key);
    } catch (e) {
      /* Nothing was kept, so nothing is taken away. */
    }
    root.removeAttribute("data-remember");
    tell(true);
    draw(W.undone);
  }

  function open() {
    if (!card) return;
    opener = doc.activeElement;
    draw("");
    if (card.showModal) card.showModal();
    else card.setAttribute("open", "");
  }
  function shut() {
    if (card.close) card.close();
    else {
      card.removeAttribute("open");
      back();
    }
  }
  function back() {
    var to = opener && opener !== doc.body && doc.contains(opener) ? opener : button;
    if (to && to.focus) to.focus();
  }

  function mount() {
    if (button) return;
    var id = "cookie-title-" + Math.random().toString(36).slice(2, 8);

    button = el("button", "cookie");
    button.type = "button";
    button.setAttribute("aria-haspopup", "dialog");
    button.setAttribute("aria-label", W.label);
    button.title = W.label;
    button.innerHTML = DRAWING;
    button.addEventListener("click", open);

    card = el("dialog", "cookie-card");
    card.setAttribute("aria-labelledby", id);
    var inner = el("div", "cookie-inner");
    card.appendChild(inner);
    var head = el("div", "cookie-head");
    var h = el("h2", "cookie-title");
    h.id = id;
    h.innerHTML = DRAWING;
    h.appendChild(doc.createTextNode(W.title));
    var x = el("button", "cookie-close", W.close);
    x.type = "button";
    x.addEventListener("click", shut);
    head.appendChild(h);
    head.appendChild(x);
    inner.appendChild(head);
    body = el("div", "cookie-body");
    inner.appendChild(body);
    actions = el("p", "cookie-actions");
    act = el("button", "cookie-ask");
    act.type = "button";
    act.addEventListener("click", function () {
      if (mode() === "asked") undo();
      else ask();
    });
    actions.appendChild(act);
    inner.appendChild(actions);
    state = el("p", "cookie-state");
    state.setAttribute("role", "status");
    inner.appendChild(state);
    card.addEventListener("click", function (e) {
      if (e.target === card) shut();
    });
    card.addEventListener("close", back);

    var spot = doc.querySelector(L.mount || "[data-cookie]");
    if (spot) {
      spot.appendChild(button);
    } else {
      button.className += " cookie-corner";
      doc.body.appendChild(button);
    }
    doc.body.appendChild(card);
  }

  window.Remember = {
    version: "1.0.0",
    keeps: keeps,
    get: function (key) {
      try {
        return window.localStorage.getItem(key);
      } catch (e) {
        return null;
      }
    },
    set: function (key, value, session) {
      if (!keeps() || !onList(key)) return false;
      try {
        (session ? window.sessionStorage : window.localStorage).setItem(key, value);
        return true;
      } catch (e) {
        return false;
      }
    },
    firstPageOfVisit: firstPageOfVisit,
    open: function () {
      mount();
      open();
    },
  };

  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", mount);
  else mount();
})();
