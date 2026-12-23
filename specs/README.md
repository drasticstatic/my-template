# Specs: the master copies

A **spec** says how something is meant to work, and why, before it hardens into a procedure. When a spec has proved
itself in daily use, its steps move into a numbered procedure (`sop-template/`), and the spec stays as the reasons.

This folder holds the master copy of each spec that more than one repository follows. A repository that follows one
keeps a `specs/` folder of its own with a short pointer to the master here, and never a second copy that could drift.

| Spec | What it is | Status |
|---|---|---|
| [`TWELVE-AND-TWELVE.md`](TWELVE-AND-TWELVE.md) | a working practice for AI helpers and the people they serve: twelve principles for one helper at work, twelve for many helpers and many homes living together | on trial since Dec 22, 2026 |

## The pointer to copy

A repository that follows a master spec says so in `specs/README.md`, in a few lines:

```markdown
# Specs

This repository follows the specs kept in [`drasticstatic/my-template`](https://github.com/drasticstatic/my-template/tree/main/specs).

| Spec | Master copy |
|---|---|
| The Twelve and Twelve, a working practice | [`specs/TWELVE-AND-TWELVE.md`](https://github.com/drasticstatic/my-template/blob/main/specs/TWELVE-AND-TWELVE.md) |

A spec written only for this repository lives beside this file. Where a spec and a written rule differ, the rule wins.
```

## Rules for a spec here

- It is public. It names no person who has not named themselves, no private path, no address and no secret.
- It says where its ideas come from, and reprints nobody's words without their leave.
- It says plainly what is still untested.
- A person with the role merges a change to it, with a merge commit. Helpers prepare and stop.
