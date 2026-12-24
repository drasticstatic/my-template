/*! A give page and a window · my-template patterns/give-page-and-window · v1.0.0
 *
 * Copy this file unchanged. The page (/give/) is written from give.json by write-give.py. This file opens the same
 * words as a window over any page: it takes them from the page itself, so the two cannot differ.
 *
 *   The link, in the foot of every page:   <a href="/give/" data-give-open>…</a>
 *   The words, on the page:                <h1 data-give-title>…</h1>  and  <div data-give-words>…</div>
 *
 * Without JavaScript, or if anything here fails, the link simply opens the page. The window keeps nothing, sends
 * nothing and asks no other address for anything: the one file it reads is the page at this same address.
 */
(function () {
  "use strict";
  var doc = document;
  var card = null; // the window, once it has been made
  var from = null; // the link that opened it: the keyboard goes back there
  var busy = false;
  var close = (doc.currentScript && doc.currentScript.getAttribute("data-close")) || "Close";

  function make(page) {
    var title = page.querySelector("[data-give-title]");
    var words = page.querySelector("[data-give-words]");
    if (!title || !words) throw new Error("the give page holds no words");
    var d = doc.createElement("dialog");
    d.className = "give-window";
    d.setAttribute("aria-labelledby", "give-window-title");
    var head = doc.createElement("div");
    head.className = "give-window-head";
    var h = doc.createElement("h2");
    h.id = "give-window-title";
    h.textContent = title.textContent;
    var b = doc.createElement("button");
    b.type = "button";
    b.className = "give-close";
    b.textContent = close;
    b.addEventListener("click", function () { d.close(); });
    head.appendChild(h);
    head.appendChild(b);
    d.appendChild(head);
    d.appendChild(doc.importNode(words, true));
    /* A press on the dimmed page around the window closes it. */
    d.addEventListener("click", function (e) { if (e.target === d) d.close(); });
    /* Tab goes round inside. Escape is the browser's own. */
    d.addEventListener("keydown", function (e) {
      if (e.key !== "Tab") return;
      var all = d.querySelectorAll("a[href], button");
      var first = all[0];
      var last = all[all.length - 1];
      if (e.shiftKey && doc.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && doc.activeElement === last) { e.preventDefault(); first.focus(); }
    });
    d.addEventListener("close", function () { if (from && doc.contains(from)) from.focus(); });
    doc.body.appendChild(d);
    return d;
  }

  function show() {
    card.showModal();
    card.scrollTop = 0;
    card.querySelector(".give-close").focus();
  }

  doc.addEventListener("click", function (e) {
    var a = e.target.closest ? e.target.closest("a[data-give-open]") : null;
    if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (typeof HTMLDialogElement === "undefined" || !window.fetch || !window.DOMParser) return;
    if (doc.querySelector("main [data-give-words]")) return; // already on the page itself
    e.preventDefault();
    from = a;
    if (card) return show();
    if (busy) return;
    busy = true;
    fetch(a.href)
      .then(function (r) {
        if (!r.ok) throw new Error("the give page answered " + r.status);
        return r.text();
      })
      .then(function (t) {
        card = make(new DOMParser().parseFromString(t, "text/html"));
        show();
      })
      .catch(function () { location.href = a.href; })
      .then(function () { busy = false; });
  });
})();
