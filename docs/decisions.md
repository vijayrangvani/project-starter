# Design decisions

One entry per significant choice. This file is your interview preparation: "why did you choose X?"

## 001: <decision title>  (YYYY-MM-DD)
- **Context:** what problem / constraint forced a choice
- **Options:** A, B, C
- **Decision:** what you picked
- **Why:** the deciding reasons
- **Trade-off:** what you gave up, and when you'd revisit it

## 001: Readiness checks rely on client timeouts, not a thread-pool timeout  (2026-10-16)
- **Context:** a hung dependency inside a readiness check can stall `/ready` until the probe times out.
- **Options:** (A) run checks in a thread pool with a deadline; (B) require each check to use its client's own timeout (DB `connect_timeout`, Redis `socket_timeout`, httpx `timeout=`).
- **Decision:** B.
- **Why:** Python can't kill a hung thread. With A, repeated probes against a hung dependency leave stuck threads until the pool is exhausted; then healthy checks also time out and `/ready` misreports which dependency is broken. B fixes the cause, with less code.
- **Trade-off:** relies on discipline: a check written without a timeout can still hang. Revisit if checks call code that has no timeout option (wrap that one check, not all of them).

## 002: Block AI-assistant access to `.env` with a hook, not only a CLAUDE.md rule  (2026-11-29)
- **Context:** `.env` holds real secrets; an AI coding assistant that reads it can echo keys into chat, logs or commits.
- **Options:** (A) rule in CLAUDE.md; (B) Claude Code `PreToolUse` hook that rejects Read/Edit/Write on `.env*` files.
- **Decision:** B, keeping the CLAUDE.md rule as the explanation.
- **Why:** an instruction can be missed; a hook runs every time. `.env.example` stays editable so new settings still get documented.
- **Trade-off:** only guards Claude Code's file tools; a shell command (`cat .env`) isn't covered. Revisit if the assistant is given shell access to production-like secrets.

## 003: Security lint rules and strict type checking from day one  (2026-12-14)
- **Context:** ruff ran style and bug rules but no security rules, and type hints were never checked, so a `None` passed where a `str` is expected, or a hard-coded password, would only surface at runtime or in review.
- **Options:** (A) rely on code review; (B) add ruff's `S` (bandit) rules plus mypy in `make check` and CI.
- **Decision:** B, with mypy `strict` on `src/` and the pydantic plugin; `assert` allowed in tests only.
- **Why:** both run in seconds on every commit and catch whole classes of bugs a reviewer can miss. Starting strict on a tiny codebase is free; adding it to a large codebase later is expensive.
- **Trade-off:** occasional false positives (e.g. `S104` for binding `0.0.0.0` in a container). Silence them per line with a comment saying why, never globally. Relax strictness per module (`[[tool.mypy.overrides]]`) if a project inherits untyped legacy code.
