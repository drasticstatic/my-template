/*! The cookie · what this site remembers · my-template patterns/the-cookie · v1.2.0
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
 *   - v1.1: every card has a row "What is fetched from elsewhere": "Nothing", or each address in the list's
 *     loadsFrom with what comes from it. Where the site has a welcome, a Welcome button opens it again
 *     (the arrival kit's "Choose how you arrive" by itself; another welcome through the list's `welcome`).
 *     The card speaks the visitor's language where the list has words for it (`i18n`, `base`).
 *
 *   - v1.2: when the card is taller than its window, two round buttons stay at its lower right: up to the top of the
 *     card, down to its foot. Each is dimmed at its own end. With reduced motion the card jumps instead of gliding.
 *
 * For the site's own scripts, window.Remember:
 *   Remember.keeps()                 may the site keep anything now? false after "no", or with the signal
 *   Remember.get(key) / .set(key, v) read and keep a listed item; set refuses after "no" and for unlisted names
 *   Remember.firstPageOfVisit()      true when this page was reached from another address (or typed in), not by
 *                                    moving within this one: how a welcome is offered once a visit with nothing kept
 *   Remember.open()                  opens the card
 *   Remember.welcome()               opens the site's welcome again, when it has one (v1.1)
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
    count: "{n} kept",
    close: "Close",
    sent: "",
    ask: "Ask this site not to remember",
    asked: "Done. This site has cleared everything above, and from now on it keeps only your answer.",
    standing: "This site has been asked not to remember. It keeps only your answer.",
    undo: "Let this site remember again",
    undone: "This site remembers again.",
    signal: "This browser sends the Global Privacy Control signal. This site takes that as the same answer: it has cleared everything above and keeps nothing, not even the answer.",
    blocked: "This browser does not let this site keep anything, so nothing is kept.",
    // v1.1
    fetched: "What is fetched from elsewhere",
    fetchedNone: "Nothing.",
    welcomeLead: "The welcome you met on your first visit opens again from here, and from Welcome at the foot of every page.",
    welcome: "Welcome",
    // v1.2
    up: "To the top of this card",
    down: "To the foot of this card",
  };
  var EN = W;

  /* v1.1: the card's words in the visitor's language. A site with more than one language gives the list
     `i18n: { es: { words: {...}, items: { <key>: { name, text } }, beside: [...], loadsFrom: { <host>: what } } }`;
     the words below are the pattern's own, used for any word the site leaves out. A language the list has no
     words for is drawn in the site's own (`base`, "en" by default). */
  var BUILT = {
    es: {
      label: "Lo que este sitio recuerda", title: "Lo que este sitio recuerda",
      lead: "Todo lo que este sitio guarda se guarda en este dispositivo, en el almacenamiento propio de este navegador, con los nombres de abajo. No hay nada más.",
      none: "Este sitio no guarda nada en este dispositivo: nada en el almacenamiento del navegador y ninguna cookie.",
      now: "En este dispositivo ahora:", nothing: "nada", kept: "algo guardado", count: "guardados: {n}", close: "Cerrar",
      ask: "Pedir a este sitio que no recuerde",
      asked: "Hecho. Este sitio ha borrado todo lo de arriba y, desde ahora, solo guarda tu respuesta.",
      standing: "Se ha pedido a este sitio que no recuerde. Solo guarda tu respuesta.",
      undo: "Dejar que este sitio vuelva a recordar", undone: "Este sitio vuelve a recordar.",
      signal: "Este navegador envía la señal Global Privacy Control. Este sitio la toma como la misma respuesta: ha borrado todo lo de arriba y no guarda nada, ni siquiera la respuesta.",
      blocked: "Este navegador no deja que este sitio guarde nada, así que no se guarda nada.",
      fetched: "Lo que se trae de otros sitios", fetchedNone: "Nada.",
      welcomeLead: "La bienvenida que viste en tu primera visita se vuelve a abrir desde aquí, y desde Bienvenida al pie de cada página.",
      welcome: "Bienvenida",
      up: "Al principio de esta tarjeta", down: "Al final de esta tarjeta",
    },
    pt: {
      label: "O que este site lembra", title: "O que este site lembra",
      lead: "Tudo o que este site guarda fica neste aparelho, no armazenamento do próprio navegador, com os nomes abaixo. Não há mais nada.",
      none: "Este site não guarda nada neste aparelho: nada no armazenamento do navegador e nenhum cookie.",
      now: "Neste aparelho agora:", nothing: "nada", kept: "algo guardado", count: "guardados: {n}", close: "Fechar",
      ask: "Pedir a este site que não lembre",
      asked: "Pronto. Este site apagou tudo o que está acima e, de agora em diante, só guarda a sua resposta.",
      standing: "Pediram a este site que não lembre. Ele só guarda a sua resposta.",
      undo: "Deixar este site lembrar de novo", undone: "Este site lembra de novo.",
      signal: "Este navegador envia o sinal Global Privacy Control. Este site o entende como a mesma resposta: apagou tudo o que está acima e não guarda nada, nem a resposta.",
      blocked: "Este navegador não deixa este site guardar nada, então nada é guardado.",
      fetched: "O que vem de outros endereços", fetchedNone: "Nada.",
      welcomeLead: "As boas-vindas da sua primeira visita abrem de novo daqui, e de Boas-vindas no pé de cada página.",
      welcome: "Boas-vindas",
      up: "Ao início deste cartão", down: "Ao fim deste cartão",
    },
    fr: {
      label: "Ce que ce site retient", title: "Ce que ce site retient",
      lead: "Tout ce que ce site garde est gardé sur cet appareil, dans le stockage propre à ce navigateur, sous les noms ci-dessous. Il n'y a rien d'autre.",
      none: "Ce site ne garde rien sur cet appareil : rien dans le stockage du navigateur, et aucun cookie.",
      now: "Sur cet appareil maintenant :", nothing: "rien", kept: "quelque chose est gardé", count: "gardés : {n}", close: "Fermer",
      ask: "Demander à ce site de ne rien retenir",
      asked: "C'est fait. Ce site a effacé tout ce qui est ci-dessus et, désormais, ne garde que votre réponse.",
      standing: "On a demandé à ce site de ne rien retenir. Il ne garde que votre réponse.",
      undo: "Laisser ce site retenir à nouveau", undone: "Ce site retient à nouveau.",
      signal: "Ce navigateur envoie le signal Global Privacy Control. Ce site le prend comme la même réponse : il a effacé tout ce qui est ci-dessus et ne garde rien, pas même la réponse.",
      blocked: "Ce navigateur ne laisse ce site rien garder, donc rien n'est gardé.",
      fetched: "Ce qui vient d'ailleurs", fetchedNone: "Rien.",
      welcomeLead: "L'accueil de votre première visite se rouvre d'ici, et depuis Bienvenue au pied de chaque page.",
      welcome: "Bienvenue",
      up: "En haut de cette carte", down: "En bas de cette carte",
    },
    de: {
      label: "Was diese Seite sich merkt", title: "Was diese Seite sich merkt",
      lead: "Alles, was diese Seite aufbewahrt, liegt auf diesem Gerät, im eigenen Speicher dieses Browsers, unter den Namen unten. Sonst gibt es nichts.",
      none: "Diese Seite bewahrt nichts auf diesem Gerät auf: nichts im Speicher des Browsers und keine Cookies.",
      now: "Jetzt auf diesem Gerät:", nothing: "nichts", kept: "etwas ist gespeichert", count: "gespeichert: {n}", close: "Schließen",
      ask: "Diese Seite bitten, sich nichts zu merken",
      asked: "Erledigt. Diese Seite hat alles oben gelöscht und bewahrt von jetzt an nur deine Antwort auf.",
      standing: "Diese Seite wurde gebeten, sich nichts zu merken. Sie bewahrt nur deine Antwort auf.",
      undo: "Diese Seite wieder merken lassen", undone: "Diese Seite merkt sich wieder etwas.",
      signal: "Dieser Browser sendet das Signal Global Privacy Control. Diese Seite nimmt es als dieselbe Antwort: Sie hat alles oben gelöscht und bewahrt nichts auf, nicht einmal die Antwort.",
      blocked: "Dieser Browser lässt diese Seite nichts aufbewahren, also wird nichts aufbewahrt.",
      fetched: "Was von anderswo geladen wird", fetchedNone: "Nichts.",
      welcomeLead: "Die Begrüßung deines ersten Besuchs öffnet sich hier wieder, und über Willkommen unten auf jeder Seite.",
      welcome: "Willkommen",
      up: "Zum Anfang dieser Karte", down: "Zum Ende dieser Karte",
    },
  };
  var BASE = (L.base || "en").toLowerCase();
  function langNow() {
    var l = "";
    try {
      if (typeof L.lang === "function") l = L.lang();
      else if (window.Arrival && typeof window.Arrival.lang === "function") l = window.Arrival.lang();
    } catch {
      l = "";
    }
    if (!l) l = root.getAttribute("data-lang") || root.getAttribute("lang") || BASE;
    return String(l).toLowerCase().split("-")[0];
  }
  var T = null; /* the list's words in the visitor's language, or null in the site's own */
  function speak() {
    var lang = langNow();
    T = lang !== BASE && L.i18n && L.i18n[lang] ? L.i18n[lang] : null;
    var out = {};
    var k;
    for (k in EN) out[k] = EN[k];
    if (T) {
      for (k in BUILT[lang] || {}) out[k] = BUILT[lang][k];
      for (k in T.words || {}) out[k] = T.words[k];
    } else {
      for (k in L.words || {}) out[k] = L.words[k];
    }
    W = out;
  }
  function wordsFor(k) {
    var t = T && T.items && T.items[k.key];
    return { name: (t && t.name) || k.name, text: (t && t.text) || k.text };
  }
  speak();

  var prefix = L.prefix || "";
  var items = L.items || [];
  var answer = L.answer || null;
  var beside = L.beside || [];
  var hosts = L.loadsFrom || [];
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
    } catch {
      return false;
    }
  }
  function signal() {
    try {
      return navigator.globalPrivacyControl === true;
    } catch {
      return false;
    }
  }
  function said() {
    if (!answer) return false;
    try {
      return area(answer).getItem(answer.key) === "no";
    } catch {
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
    } catch {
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
      } catch {
        /* A browser that keeps nothing has nothing to clear. */
      }
    });
  }
  function tell(keep) {
    var ev;
    try {
      ev = new CustomEvent("remember:change", { detail: { keep: keep } });
    } catch {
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
    } catch {}
    if (!doc.referrer) return true;
    try {
      return new URL(doc.referrer).origin !== location.origin;
    } catch {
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

  var rail, toUp, toDown;
  var button, card, body, actions, act, state, opener, again, againLead, againBtn, going, head, closeX;

  function row(k) {
    var li = el("li", "cookie-item");
    li.appendChild(el("code", "cookie-key", k.key));
    var what = el("span", "cookie-what");
    var t = wordsFor(k);
    if (t.name) what.appendChild(el("strong", null, t.name + ". "));
    what.appendChild(doc.createTextNode(t.text || ""));
    li.appendChild(what);
    var v = now(k);
    var shown = v === null ? W.nothing : wild(k) ? W.count.replace("{n}", v) : k.shown ? "“" + v + "”" : W.kept;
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

  /* v1.2: up and down, inside the card. */
  var ARROW = {
    up: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 12 7-7 7 7M12 19V5"/></svg>',
    down: '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m19 12-7 7-7-7M12 5v14"/></svg>',
  };
  function jumper(way) {
    var b = el("button", "cookie-jump");
    b.type = "button";
    b.innerHTML = ARROW[way];
    b.addEventListener("click", function () {
      var calm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      card.scrollTo({ top: way === "up" ? 0 : card.scrollHeight, behavior: calm ? "auto" : "smooth" });
    });
    return b;
  }
  function ends() {
    if (!rail) return;
    var most = card.scrollHeight - card.clientHeight;
    rail.hidden = most < 24; /* a card that fits has nowhere to go */
    card.classList.toggle("cookie-tall", !rail.hidden);
    toUp.setAttribute("aria-disabled", card.scrollTop < 4 ? "true" : "false");
    toDown.setAttribute("aria-disabled", card.scrollTop > most - 4 ? "true" : "false");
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
    /* v1.1: what is fetched from elsewhere, always: "Nothing", or every address the list names. */
    var fx = el("div", "cookie-fetched");
    fx.appendChild(el("h3", "cookie-sub", W.fetched));
    if (!hosts.length) {
      fx.appendChild(el("p", "cookie-none", W.fetchedNone));
    } else {
      var ul = el("ul", "cookie-list");
      hosts.forEach(function (h) {
        var li = el("li", "cookie-item");
        li.appendChild(el("code", "cookie-key", h.host));
        li.appendChild(el("span", "cookie-what", (T && T.loadsFrom && T.loadsFrom[h.host]) || h.what || ""));
        ul.appendChild(li);
      });
      fx.appendChild(ul);
    }
    if (W.sent) fx.appendChild(el("p", "cookie-sent", W.sent));
    body.appendChild(fx);
    /* Other sites at the same address: what they keep, or a plain word that they are not on this list. */
    ((T && T.beside) || beside).forEach(function (g) {
      if (g.title) body.appendChild(el("h3", "cookie-sub", g.title));
      if (g.lead) body.appendChild(el("p", "cookie-note", g.lead));
      if (g.items && g.items.length) body.appendChild(list(g.items));
      if (g.caveat) body.appendChild(el("p", "cookie-note", g.caveat));
    });
    /* v1.1: the way back to the site's welcome, where it has one. */
    var fn = welcomeOf();
    again.hidden = !fn;
    againLead.textContent = W.welcomeLead;
    againBtn.textContent = W.welcome;

    actions.hidden = !answer || !(m === "remembers" || m === "asked");
    act.textContent = m === "asked" ? W.undo : W.ask;
    var line = message || (m === "asked" ? W.standing : m === "signal" ? W.signal : m === "blocked" ? W.blocked : "");
    state.textContent = line;
    state.hidden = !line;
    ends();
  }

  function ask() {
    clear();
    try {
      area(answer).setItem(answer.key, "no");
    } catch {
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
    } catch {
      /* Nothing was kept, so nothing is taken away. */
    }
    root.removeAttribute("data-remember");
    tell(true);
    draw(W.undone);
  }

  function relabel() {
    speak();
    if (button) {
      button.setAttribute("aria-label", W.label);
      button.title = W.label;
    }
    if (head) {
      head.lastChild.textContent = W.title;
      closeX.textContent = W.close;
      [[toUp, W.up], [toDown, W.down]].forEach(function (p) {
        p[0].setAttribute("aria-label", p[1]);
        p[0].title = p[1];
      });
    }
  }
  /* v1.1: the site's welcome. The list's `welcome` (a function, or true to send a "remember:welcome" event the
     site's own script answers), else the arrival kit's "Choose how you arrive", else none. */
  function welcomeOf() {
    if (L.welcome === false) return null;
    if (typeof L.welcome === "function") return L.welcome;
    if (L.welcome === true) {
      return function () {
        var ev;
        try {
          ev = new CustomEvent("remember:welcome");
        } catch {
          ev = doc.createEvent("CustomEvent");
          ev.initCustomEvent("remember:welcome", false, false, null);
        }
        window.dispatchEvent(ev);
      };
    }
    var A = window.Arrival;
    if (A && typeof A.open === "function" && !(A.config && A.config.splash === false)) {
      return function () {
        A.open("splash");
      };
    }
    return null;
  }
  function welcome() {
    var fn = welcomeOf();
    if (!fn) return false;
    if (card && card.open) {
      going = fn; /* once the card has closed and the cookie has the keyboard again */
      shut();
    } else fn();
    return true;
  }
  function open() {
    if (!card) return;
    opener = doc.activeElement;
    relabel();
    draw("");
    if (card.showModal) card.showModal();
    else card.setAttribute("open", "");
    card.scrollTop = 0;
    ends();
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
    if (going) {
      var fn = going;
      going = null;
      fn();
    }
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
    var top = el("div", "cookie-head");
    var h = el("h2", "cookie-title");
    h.id = id;
    h.innerHTML = DRAWING;
    h.appendChild(doc.createTextNode(W.title));
    head = h;
    var x = el("button", "cookie-close", W.close);
    closeX = x;
    x.type = "button";
    x.addEventListener("click", shut);
    top.appendChild(h);
    top.appendChild(x);
    inner.appendChild(top);
    body = el("div", "cookie-body");
    inner.appendChild(body);
    again = el("div", "cookie-again");
    againLead = el("p", "cookie-note");
    againBtn = el("button", "cookie-welcome");
    againBtn.type = "button";
    againBtn.addEventListener("click", welcome);
    again.appendChild(againLead);
    again.appendChild(againBtn);
    again.hidden = true;
    inner.appendChild(again);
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
    rail = el("div", "cookie-rail");
    toUp = jumper("up");
    toDown = jumper("down");
    rail.appendChild(toUp);
    rail.appendChild(toDown);
    card.appendChild(rail);
    card.addEventListener("scroll", ends, { passive: true });
    window.addEventListener("resize", ends);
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

  /* v1.1: a language chosen on the page (the arrival kit's, or <html lang> changed by the site) renames the cookie. */
  window.addEventListener("arrival:change", relabel);
  try {
    new MutationObserver(relabel).observe(root, { attributes: true, attributeFilter: ["lang", "data-lang"] });
  } catch {
    /* An older browser keeps the first words. */
  }

  window.Remember = {
    version: "1.2.0",
    keeps: keeps,
    get: function (key) {
      try {
        return window.localStorage.getItem(key);
      } catch {
        return null;
      }
    },
    set: function (key, value, session) {
      if (!keeps() || !onList(key)) return false;
      try {
        (session ? window.sessionStorage : window.localStorage).setItem(key, value);
        return true;
      } catch {
        return false;
      }
    },
    firstPageOfVisit: firstPageOfVisit,
    welcome: welcome,
    open: function () {
      mount();
      open();
    },
  };

  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", mount);
  else mount();
})();
