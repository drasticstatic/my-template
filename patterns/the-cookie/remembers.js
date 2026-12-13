/*
 * What this site remembers: the one list of everything this site keeps on a visitor's device, by its real name
 * in the browser's storage, with what each is for. The cookie in the corner shows this list, and its one button
 * clears it. The pattern: my-template patterns/the-cookie/README.md.
 *
 * THE TWO RULES
 *   1. The list is the truth. Anything the site keeps on a device is in `items`, under its real name, before the
 *      site keeps it. Every name starts with `prefix`, so a name somebody forgot to list is still cleared.
 *      check-remembers.py fails if the code keeps or reads a name that is not here.
 *   2. "No" means nothing. When a visitor asks the site not to remember, or the browser sends the Global Privacy
 *      Control signal, everything here is cleared and nothing is kept again. The only thing kept is the answer
 *      itself (`answer.key`), and with the browser's signal not even that.
 *
 * This copy belongs to the pattern's example page. A site that keeps nothing leaves `items` empty and drops
 * `answer`: its card then says so in one sentence, and shows no button.
 */
window.REMEMBERS = {
  /* Every name this site keeps starts with this. */
  prefix: "example-",

  /* The site's own host (for example "name.github.io"), so a page that links to itself is not counted as loading
     from elsewhere. Empty for this example, which has no address of its own. */
  address: "",

  items: [
    {
      key: "example-scheme",
      name: "The light",
      text: "Light or dark, as you chose it, so the next page opens the same way.",
      shown: true,
    },
    {
      key: "example-welcome",
      name: "The welcome",
      text: "That you have seen this site's welcome, so it does not open by itself again.",
      shown: true,
    },
  ],

  /* The one answer. While it is kept, nothing else is. */
  answer: {
    key: "example-remember",
    name: "Your answer",
    text: "Kept only if you ask this site not to remember: the one word “no”. While it is there, the site keeps nothing else.",
    shown: true,
  },

  /* Other pages served at this same address keep their items in the same storage: list them here, in groups, so
     the list is whole. Each group: { title, lead, items: [...], caveat }. */
  beside: [],

  /* The only files that may touch the browser's storage directly, and what each does. Everything else goes
     through Remember.get and Remember.set, which keep nothing unlisted and nothing after "no". */
  writers: {
    "example.html": "the script in the head reads the light before the first paint, and only when keeping is allowed",
  },

  /* Every other address a page here asks for a file (fonts, icons, scripts, pictures). Empty means none, and only
     then may the card say that nothing is sent anywhere. Each entry: { host, what }. The card's row "What is
     fetched from elsewhere" lists them, or says "Nothing." (v1.1). */
  loadsFrom: [],

  /* The site's welcome, so the card can open it again (v1.1): true sends a "remember:welcome" event the page
     answers (this example), a function is called, false shows no Welcome button. Left out, a site that wears the
     arrival kit gets its "Choose how you arrive" by itself. */
  welcome: true,

  /* A site with more than one language (v1.1): the languages, the one these words are written in, and the card's
     words in each other one. Any word left out comes from the pattern's own translation of it.
       languages: ["en", "es"], base: "en",
       i18n: { es: { words: { label, title, lead, sent, ... },
                     items: { "example-scheme": { name, text }, ... },   every item and the answer
                     loadsFrom: { "fonts.example.com": "what comes from it" },
                     beside: [ ... ] } }
     check-remembers.py fails when a language the site speaks has no words, item or address here. */

  words: {
    label: "What this site remembers",
    title: "What this site remembers",
    lead: "Everything this site keeps is kept on this device, in this browser's own storage, under the names below. There is nothing else.",
    sent: "Nothing is sent anywhere. Every file a page needs comes from this address: there are no trackers, no forms and no cookies. The cookie in the corner is a drawing.",
    ask: "Ask this site not to remember",
    asked: "Done. The site has cleared everything above, and from now on it keeps only your answer. Every visit starts in the site's own light, and the welcome is offered once a visit.",
    standing: "This site has been asked not to remember. It keeps only your answer.",
    undo: "Let this site remember again",
    undone: "The site remembers again, from your next choice.",
    welcomeLead: "The welcome you met on your first visit opens again from here, and from Welcome at the foot of the page.",
    signal: "This browser sends the Global Privacy Control signal. The site takes that as the same answer: it has cleared everything above and keeps nothing, not even the answer. Every visit starts in the site's own light, and the welcome is offered once a visit.",
  },
};
