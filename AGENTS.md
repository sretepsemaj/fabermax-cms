---
kind: reference
domain: none
status: current
---

# Agent entry point

FaberMax CMS: a multi-site website builder. Read [CLAUDE.md](CLAUDE.md) for the layout, commands,
modularity rules and test conventions, and [TESTING.md](TESTING.md) for what must pass. Live
operations are in [ops/README.md](ops/README.md); never touch `/srv/fabermax-cms`,
`/etc/fabermax-cms` or the live database from a task.

An explicit FAS stage contract decides the task and its scope. Branches: `build` is where FAS
merges; `main` is what is live and changes only by a pull request the operator merges.
