# Contributing

Issues and pull requests are welcome. For larger changes, open an issue first.

## Setup

```bash
git clone https://github.com/Almas-Ali/fronty.git
cd fronty
uv sync --extra dev
```

## Checks (CI runs the same)

```bash
uv run ruff check src tests examples
uv run ruff format src tests examples
uv run mypy
uv run pytest --cov              # coverage must stay >= 90%
```

Browser tests for the JavaScript runtime:

```bash
uv run --extra e2e playwright install chromium
uv run --extra e2e pytest -m e2e tests/e2e
```

## Layout

| Path | Responsibility |
|---|---|
| `src/fronty/html.py` | element model, escaping, rendering |
| `src/fronty/components.py` | built-in components |
| `src/fronty/ui.py` | the `ui` namespace (tags and components) |
| `src/fronty/actions.py` | server action registry |
| `src/fronty/http.py` | `Request`, `Response`, errors |
| `src/fronty/routing.py` | route table, file-based discovery |
| `src/fronty/app.py` | `App`: dispatch, rendering, WSGI |
| `src/fronty/static.py`, `assets.py` | `public/` files and built-in CSS/JS |
| `src/fronty/server.py`, `reloader.py` | built-in server and dev reload |
| `src/fronty/build.py` | static export |
| `src/fronty/project.py`, `cli.py` | project conventions and the `fronty` command |
| `src/fronty/static/` | `fronty.css`, `fronty.js` (runtime), `livereload.js` |

Rules: no runtime dependencies, Python 3.10+, and every change ships with tests.
