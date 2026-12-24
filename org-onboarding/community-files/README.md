# The rule files of a home

*The masters for the pages every home keeps in `<org>/.github`: how to suggest a change, how to report a security
problem, what may be reused, and what a home does not promise.*

## In short

- One shape for every home; each home keeps its own words and rules.
- Every page opens with "In short", explains a GitHub word the first time, and uses sentence case headings.
- A licence's type, holder and year are the owner's to choose. A note may explain a licence; it never changes one.
- No email address or phone number is written: link to the public page that shows it.

## The files

| Copy this | To, in `<org>/.github` |
|---|---|
| [`CONTRIBUTING.template.md`](CONTRIBUTING.template.md) | `CONTRIBUTING.md` |
| [`SECURITY.template.md`](SECURITY.template.md) | `SECURITY.md` |
| [`SECURITY-REPORTING-OFF.md`](SECURITY-REPORTING-OFF.md) | the reporting section of `SECURITY.md`, while private reporting is off |
| [`LICENSE-NOTE.template.md`](LICENSE-NOTE.template.md) | `LICENSE-NOTE.md`, beside `LICENSE` and `LICENSE-CONTENT` |
| [`TRADEMARKS.template.md`](TRADEMARKS.template.md) | `TRADEMARKS.md` |
| [`DISCLAIMER.template.md`](DISCLAIMER.template.md) | `DISCLAIMER.md`, linked from the foot of `profile/README.md` and from `LICENSE-NOTE.md` |
| [`LICENSE.template`](LICENSE.template) | `LICENSE` in a repository's root, once its owner has chosen the terms |

GitHub uses a home's `CONTRIBUTING.md` and `SECURITY.md` on every repository there that has none of its own. It never
does that for a licence: each repository needs its own `LICENSE` file.
