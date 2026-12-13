# Changelog

## 0.1.1 (2026-12-13)

### Docs
- README: logo, badges, author credit and a screenshot (shown on PyPI).
- Docs site: restored the branded home page and added an Examples page with screenshots.

## 0.1.0 (2026-12-13)

A rewrite. Fronty is now a zero-dependency, full-stack website framework.

### Added
- `App` with decorator routes, `{param}` segments, layouts, custom error pages, redirects and JSON API routes.
- File-based routing (`pages/index.py`, `pages/blog/[slug].py`, `pages/layout.py`).
- `ui` namespace: every HTML tag as a function, automatic escaping, plus components
  (`navbar`, `hero`, `card`, `grid`, `stack`, `row`, `link_button`, `badge`, `alert`, `field`, `data_table`).
- Built-in light/dark design system with an `accent` option.
- Server actions (`@action`) with CSRF protection.
- SPA navigation with hover prefetch, scroll restoration and screen-reader announcements.
- Built-in server: worker pool, timeouts, gzip, security headers, body limits, SIGTERM shutdown.
- WSGI support (`App` is a WSGI callable).
- Static export (`fronty build`) with `paths` for dynamic pages.
- CLI: `fronty new | dev | start | build`; dev mode auto-reloads and refreshes the browser.
- Type hints (`py.typed`), strict mypy, ruff, and a CI matrix across Linux, Windows and macOS on Python 3.10–3.15.

### Removed
- The old `fronty.html`, `fronty.css`, `fronty.js` and `fronty.widgets` class-per-tag APIs.
- Python 3.7–3.9 support.
