<!-- Master for <org>/.github. Copy it, replace every <angle> slot, then delete this comment. Links must be full addresses: GitHub shows the page on other repositories too. This is the wording for a home whose private vulnerability reporting is ON (check: gh api repos/<org>/.github/private-vulnerability-reporting). If it is off, lead with SECURITY-REPORTING-OFF.md instead: never promise a button that is not there. -->
# Security

*How to tell us, privately, that something is wrong in one of `<ORG>`'s repositories.*

## In short

- Something exposed, or a way in that should not be there? **Do not put the details in a public issue.**
- Report it privately, the way described below.
- Never paste the secret itself. Say which file and which line.
- A report never needs your password or any code from you.

This page applies to every repository under `<ORG>` that has no `SECURITY.md` of its own.

## What to report

- A password, key or sign-in code that can be seen.
- A page or file showing something private, such as personal details.
- A way into a private repository or room that should be closed.
- A link or script that could harm someone who visits.

A typo, a broken link or an ordinary bug is not a security problem: an issue is the right place.

## How to report it privately

1. On the repository, open the **Security** tab and choose **Report a vulnerability** (a "vulnerability" is a
   weakness someone could misuse). Only the people who look after the repository see what you write.
2. No such button there? Use this one, which works for any repository here:
   [report privately](https://github.com/<ORG>/.github/security/advisories/new).
3. Or <the public contact route of this home: a page of its own, or who to tell>.

The first two need a free GitHub account.

## What to include

- What you saw, and where (the page, or the file and line).
- How you came across it, or the steps to see it again.
- What you think could happen.

## What happens next

1. A person who looks after these repositories reads it.
2. A real secret is changed first and discussed second.
3. The fix goes through a pull request: a change a person reads before it goes in.
4. If you left a way to reply, you are told what was done.

No reply time is promised.

## What we will never ask for

A report never needs your password, a sign-in code, a recovery code or a wallet's seed phrase. Never send one, and treat anyone who asks for one in this name as false.
