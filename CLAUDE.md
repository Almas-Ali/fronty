# CLAUDE.md

Fronty: a pure-Python alternative to Next.js. Pages, layouts, file routing, server actions,
SPA navigation and a built-in design system, rendered on the server.

## Hard constraints

- **Zero runtime dependencies.** A user needs only Python. Never add a package to `dependencies`;
  stdlib only (dev/test tooling goes in optional extras).
- **Python 3.10+.** Nothing newer than 3.10 syntax/stdlib (`sys.orig_argv` ok, no `typing.Self`, no 3.11+ APIs).
- **Less code for users.** Prefer one short call over configuration; good design by default.
- Text is escaped by default; `ui.raw()` is the only opt-out. Only `@action` functions are callable from the browser.

## Commands

```bash
uv sync --extra dev
uv run ruff check src tests examples      # lint
uv run ruff format src tests examples     # format (single quotes, 120 cols)
uv run mypy                               # strict
uv run pytest --cov                       # coverage must stay >= 90%
uv run --extra e2e pytest -m e2e tests/e2e   # browser tests; FRONTY_E2E_CHANNEL=msedge on Windows
uv run python examples/hello.py           # run the demo at http://127.0.0.1:8000
```

## Layout

`src/fronty/`: `html` (elements/escaping) · `components` · `ui` (tag namespace) · `actions` (registry) ·
`http` (Request/Response/errors) · `routing` (router, file discovery) · `app` (dispatch, render, WSGI) ·
`static`/`assets` (public files, built-in CSS/JS) · `server`/`reloader` · `build` (static export) ·
`project`/`cli`. Browser runtime: `static/fronty.js` (actions + SPA nav), theme: `static/fronty.css`.

`App.handle()` is pure (request in, response out); the server, WSGI adapter, exporter and tests all use it.

## Conventions

- Every change ships with tests; JS runtime changes need an e2e test in `tests/e2e/`.
- Keep modules single-purpose; no abstractions or options nobody asked for.
- Docs live in `docs_src/` (mkdocs); update them with any public API change, plus `CHANGELOG.md`.

## Git

- **Never add a Claude co-author or "Generated with Claude" line** to commits or PRs.
- Conventional commits, imperative, lowercase, no trailing period: `feat(router): add catch-all segments`.
- Short subject (≤ 72 chars); body only when the why isn't obvious.
- One commit per feature or logical group of files; tests go in the same commit as the code they cover.
