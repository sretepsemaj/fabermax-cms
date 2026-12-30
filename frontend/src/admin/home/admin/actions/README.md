---
kind: readme
domain: none
status: current
---

# Account actions

The endpoints under `/admin/action/auth/` dispatch to these handlers.

| Entry | Status | Clauses | Purpose |
|---|---|---|---|
| [login.ts](login.ts) | Current | — | Sign in with submitted credentials. |
| [signup.ts](signup.ts) | Current | — | Create the invited account. |
| [logout.ts](logout.ts) | Current | — | End the session and redirect. |
| [handoff.ts](handoff.ts) | Current | — | Complete the login handoff on the site's address. |
