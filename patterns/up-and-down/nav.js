/*! Up and down · how far you are, and the way there and back · my-template patterns/up-and-down · v1.0.0
 *  Copy this file unchanged. One line in every page, after the page's own bar:
 *
 *    <script src="/nav/nav.js" data-into=".dock" data-line=".topbar"></script>
 *
 *    data-into   the bar at the foot of the window that holds the two buttons. Without it they float, lower right.
 *    data-line   the header under which a thin line fills as the page is read. Leave it out where a site has one.
 *    data-cue    "no" leaves out "More below", for a page whose own controls stand at the bottom centre.
 *
 *  A site with no bar of its own at the foot can use the small one in bar.css; its row of links shows, by a fade at
 *  either end, that it moves sideways.
 *
 *  Nothing is kept and nothing is sent. With less motion asked for, the page jumps instead of gliding.
 */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement, me = doc.currentScript, say = (me && me.dataset) || {};
  /* Spanish, Portuguese, French and German: written by a helper, not yet reviewed by a person who speaks them. */
  var WORDS = {
    en: { up: "Back to the top", down: "To the foot of the page", cue: "More below" },
    es: { up: "Volver arriba", down: "Ir al final de la página", cue: "Hay más abajo" },
    pt: { up: "Voltar ao início", down: "Ir ao fim da página", cue: "Há mais abaixo" },
    fr: { up: "Revenir en haut", down: "Aller en bas de la page", cue: "La suite plus bas" },
    de: { up: "Zurück nach oben", down: "Zum Ende der Seite", cue: "Weiter unten geht es weiter" },
  };
  var UP = '<path d="m5 12 7-7 7 7M12 19V5"/>', DOWN = '<path d="m19 12-7 7-7-7M12 5v14"/>';
  function art(d) { return '<svg class="nav-art" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + d + "</svg>"; }
  function make(cls, html) {
    var b = doc.createElement("button");
    b.type = "button";
    b.className = cls;
    b.innerHTML = html;
    return b;
  }
  function calm() {
    return window.matchMedia("(prefers-reduced-motion: reduce)").matches || /^(still|none|off|reduced?|low)$/.test(root.getAttribute("data-motion") || "");
  }
  function end() { return Math.max(0, root.scrollHeight - window.innerHeight); }
  function to(y) { window.scrollTo({ top: y, behavior: calm() ? "auto" : "smooth" }); }

  /* A span, not a div: some bars style every div inside them. */
  var pair = doc.createElement("span");
  pair.className = "nav-jump";
  pair.setAttribute("role", "group");
  var up = make("nav-button nav-up", '<svg class="nav-ring" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><circle cx="20" cy="20" r="18"/><circle class="nav-fill" cx="20" cy="20" r="18" pathLength="100"/></svg>' + art(UP));
  var down = make("nav-button nav-down", art(DOWN));
  pair.appendChild(up);
  pair.appendChild(down);
  var bar = say.into && doc.querySelector(say.into);
  if (bar) bar.classList.add("nav-bar");
  else pair.className += " nav-floats";
  (bar || doc.body).appendChild(pair);

  var head = say.line && doc.querySelector(say.line);
  var line = null, row = bar && bar.querySelector(".foot-links");
  if (head) {
    line = doc.createElement("span");
    line.className = "nav-line";
    line.setAttribute("aria-hidden", "true");
    head.appendChild(line);
  }

  var cue = say.cue === "no" ? null : make("nav-cue", "<span></span>" + art(DOWN));
  if (cue) {
    doc.body.appendChild(cue);
    cue.addEventListener("click", function () { to(window.scrollY + window.innerHeight * 0.8); });
  }

  function name() {
    var w = WORDS[(root.getAttribute("lang") || "en").slice(0, 2).toLowerCase()] || WORDS.en;
    [[up, w.up], [down, w.down]].forEach(function (p) { p[0].setAttribute("aria-label", p[1]); p[0].title = p[1]; });
    if (cue) cue.firstChild.textContent = w.cue;
  }

  up.addEventListener("click", function () { to(0); });
  down.addEventListener("click", function () { to(end()); });

  var asked = 0;
  function read() {
    asked = 0;
    var most = end(), y = window.scrollY;
    root.style.setProperty("--read", (most > 40 ? Math.max(0, Math.min(1, y / most)) : 0).toFixed(4));
    pair.hidden = most <= 40;
    if (line) line.hidden = most <= 40;
    if (row) {
      row.toggleAttribute("data-more-left", row.scrollLeft > 2);
      row.toggleAttribute("data-more-right", row.scrollLeft + row.clientWidth < row.scrollWidth - 2);
    }
    /* aria-disabled and not disabled: the keyboard keeps its place at an end. */
    up.setAttribute("aria-disabled", y < 4 ? "true" : "false");
    down.setAttribute("aria-disabled", y > most - 4 ? "true" : "false");
    if (cue) cue.hidden = !(y < 40 && most > 160);
  }
  function ask() { if (!asked) asked = requestAnimationFrame(read); }
  window.addEventListener("scroll", ask, { passive: true });
  window.addEventListener("resize", ask);
  if (row) row.addEventListener("scroll", ask, { passive: true });
  window.addEventListener("load", ask);
  if ("ResizeObserver" in window) new ResizeObserver(ask).observe(doc.body);
  new MutationObserver(name).observe(root, { attributes: true, attributeFilter: ["lang"] });
  name();
  read();
})();
