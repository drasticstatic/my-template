<div align="center">

<img src="../assets/icons-phosphor/bell.svg" width="56" height="56" alt="">

# Comments on artifacts, and which chat hears them

*A comment stays on the page. Only some comments wake a Claude chat.*

![Kind](https://img.shields.io/badge/Kind-Walkthrough-800020?style=flat-square)
![Changed](https://img.shields.io/badge/Changed-2026--12--24-800020?style=flat-square)
![For](https://img.shields.io/badge/For-Anyone_who_keeps_artifact_pages-800020?style=flat-square)

<img src="../assets/icons-phosphor/map-pin.svg" width="16" height="16" alt=""> **You are here:** drasticstatic lab › [`my-template`](../README.md) › [`walkthroughs`](README.md) › `ARTIFACT-COMMENTS-AND-WATCHES.md` · public · `main` is the working branch

</div>

## <img src="../assets/icons-phosphor/compass.svg" width="24" height="24" alt=""> TL;DR

1. <img src="../assets/icons-phosphor/bell.svg" width="16" height="16" alt=""> **Only your own "send to Claude" wakes a watching chat.** A reader's comment does not.
2. <img src="../assets/icons-phosphor/message-square.svg" width="16" height="16" alt=""> **To get an answer on a reader's comment, send it on to Claude** yourself.
3. <img src="../assets/icons-phosphor/book-open.svg" width="16" height="16" alt=""> **Have the comments read at the start of a working day.** They are on the pages.
4. <img src="../assets/icons-phosphor/eye.svg" width="16" height="16" alt=""> **Watch the pages you comment on most** (send each link yourself), and say on each page that a comment may not be seen the same day.

> **Handing this to your AI helper?** Say: *"Read ARTIFACT-COMMENTS-AND-WATCHES.md. Tell me which of my pages you are
> watching, then read the comments on the ones I name."*

## <img src="../assets/icons-phosphor/route.svg" width="24" height="24" alt=""> How it works

Two kinds of fact are in the table. "Documented" means the artifact tools a Claude chat is given say so in their own
descriptions. "Observed" means it is what the tools answered, or what happened, in one long session on 2026-12-24; it
is not documented behaviour and may change.

| What happens | How we know |
|---|---|
| A comment wakes a watching chat only when you send it to Claude, on an artifact you can edit. Plain comments, and comments other people send to Claude, do not wake it. | Documented in part (your own send, on a page you can edit); the rest observed, 2026-12-24 |
| A comment watch starts when the session publishes the page. | Documented |
| It also starts when you send the page's link in your own message, you can edit the page, and the session then watches it. | Observed, 2026-12-24 |
| A session cannot move its comment watches around by itself. Asked to watch a page it did not publish in that turn and that you did not name, it watched for new versions only, and said a comment was not expected to wake it. | Observed, 2026-12-24 |
| Ending a watch stops both comments and new versions for that page. Publishing it again can start a new one; do not publish a page only for that. | Observed, 2026-12-24 |
| At the limit, the answer was that the session "is already watching as many artifacts as it can", and that you can end a watch in `/tasks`. | Observed, 2026-12-24 |
| The limit was 25 pages. | Seen once, not documented |
| A comment that wakes nobody stays on the page and can be read on demand, one page at a time. | Reading a page's threads is documented; how long comments are kept is not |

Two limits on reading, from the same descriptions:

- A chat may be shown only the threads that were sent to Claude. It says so when that is the case, and reading the
  held-back ones asks you first.
- Reading works page by page. To read "all of them", ask your helper to go through your list of pages.

## <img src="../assets/icons-phosphor/eye.svg" width="24" height="24" alt=""> The practice

1. **A reader's comment that needs an answer:** open the page and send that comment on to Claude.
2. **Start of a working day:** have your helper read the comments on the pages you keep.
3. **For a page you comment on often,** send its link in your own message and ask the session to watch it. **End**
   watches on finished pages and small reference pages (a page of icons, say); `/tasks` shows them.
4. **On the page itself,** near the foot, write one plain line: a comment left here is seen when the owner next opens
   the page, which may not be today; if it matters now, tell the owner directly.

Words to say to your helper: *"Here is the link to a page of mine. Watch it."* *"Stop watching the finished pages."* *"Read the new comments on my pages
before we start."*

## <img src="../assets/icons-phosphor/git-pull-request.svg" width="24" height="24" alt=""> Suggest a change

Open an [issue](https://github.com/drasticstatic/my-template/issues) or a pull request against `main`; a person with
the role merges with a merge commit.

<sub>Part of [`walkthroughs`](README.md). Icons: Phosphor duotone (MIT).</sub>
