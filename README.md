<p align="center">
  <a href="https://almas-ali.github.io/fronty/"><img src="https://raw.githubusercontent.com/Almas-Ali/fronty/main/docs_src/docs/assets/images/fronty.png" alt="Fronty" width="360"></a>
</p>
<p align="center"><em>Build websites in pure Python</em></p>

<p align="center">
  <a href="https://pypi.org/project/fronty/"><img src="https://img.shields.io/pypi/v/fronty.svg" alt="PyPI"></a>
  <a href="https://pypi.org/project/fronty/"><img src="https://img.shields.io/pypi/pyversions/fronty.svg" alt="Python versions"></a>
  <a href="https://github.com/Almas-Ali/fronty/actions/workflows/test.yml"><img src="https://github.com/Almas-Ali/fronty/actions/workflows/test.yml/badge.svg" alt="CI"></a>
  <a href="https://pepy.tech/project/fronty"><img src="https://static.pepy.tech/badge/fronty" alt="Downloads"></a>
  <a href="https://github.com/Almas-Ali/fronty/blob/main/LICENSE"><img src="https://img.shields.io/github/license/Almas-Ali/fronty.svg" alt="License"></a>
</p>

Fronty builds websites in pure Python: pages, layouts, server actions, SPA navigation and a clean built-in design.
**Zero dependencies**: Python 3.10+ is all you need. No Node, no npm, no build step.

Created by [Md. Almas Ali](https://github.com/Almas-Ali) ·
[Documentation](https://almas-ali.github.io/fronty/) ·
[Examples](https://almas-ali.github.io/fronty/latest/examples.html) ·
[Changelog](https://github.com/Almas-Ali/fronty/blob/main/CHANGELOG.md)

![A Fronty app](https://raw.githubusercontent.com/Almas-Ali/fronty/main/docs_src/docs/assets/images/examples/hello-light.png)

```bash
pip install fronty
```

## A website in one file

```python
from fronty import App, action, ui

app = App('Acme', nav={'Home': '/', 'Blog': '/blog'})
likes = 0


@action                      # a Python function the browser can call
def like():
    global likes
    likes += 1
    return like_button()     # returned HTML replaces the button


def like_button():
    return ui.button(f'♥ {likes}', on_click=like, class_='secondary')


@app.page('/')
def home():
    return [
        ui.hero('Websites in pure Python', 'Nothing to install but Python.', like_button()),
        ui.grid(ui.card(ui.p('Each @app.page is a route.'), title='Routing')),
    ]


@app.page('/blog/{slug}')    # {slug} becomes an argument
def post(slug):
    return ui.h1(slug)


if __name__ == '__main__':
    app.run()                # http://127.0.0.1:8000 with auto-reload
```

## A project with file-based routing (like Next.js)

```bash
fronty new mysite && cd mysite
fronty dev        # dev server: auto-reload, live refresh, tracebacks
fronty build      # static HTML in dist/
fronty start      # production server (or any WSGI server: waitress-serve app:app)
```

```
mysite/
  app.py              # optional: app = App('My Site', nav={...}, accent='#e11d48')
  public/             # static files served at /
  pages/
    index.py          # /
    about.py          # /about
    blog/[slug].py    # /blog/{slug}  (def paths() lists slugs for `fronty build`)
    layout.py         # optional: def layout(content): ...
```

## Cheat sheet

| What | How |
|---|---|
| Any HTML tag | `ui.div(...)`, `ui.a('Go', href='/')`. Text is escaped automatically |
| Attributes | `class_='x'`, `data_id=1` → `data-id="1"`, `hidden=True`, `for_='name'` |
| Components | `navbar` `hero` `card` `grid` `stack` `row` `link_button` `badge` `alert` `field` `data_table` |
| Server action | `@action` + `ui.button(on_click=fn)` or `ui.form(..., action=fn)`; form fields arrive as arguments |
| Swap another element | `ui.button(..., on_click=fn, swap='#result')` |
| SPA navigation | automatic for same-site links, with hover prefetch; `data_reload=True` opts out |
| Request data | declare a `request` argument: `.query`, `.form`, `.json()`, `.cookies`, `.headers` |
| Errors & redirects | `raise NotFound`, `raise HTTPError(403)`, `return redirect('/login')`, `@app.error(404)` |
| JSON API | `@app.api('/api/x', methods=('GET', 'POST'))`, return a dict or list |
| Layout | `@app.layout` with `def layout(content): ...` |
| Theme | `App(accent='#e11d48')`; dark mode follows the OS |
| Inside Flask/Django | elements render anywhere: `str(ui.h1('Hi'))`, and they work in Jinja templates |

## Production

- The built-in server (`fronty start`) has a fixed worker pool, timeouts, gzip, security headers, body limits and clean SIGTERM shutdown.
- `App` is a WSGI app, so for heavy traffic use `waitress-serve app:app` or `gunicorn app:app`.
- Server actions are protected against cross-site requests. Built-in CSS/JS are served with content-hash, cache-forever URLs.
- See [Deployment](https://almas-ali.github.io/fronty/deployment.html) for Docker, reverse proxies and static hosting.

## Contributing

```bash
uv sync --extra dev
uv run ruff check src tests examples && uv run mypy && uv run pytest --cov
```

See the [contributing guide](https://almas-ali.github.io/fronty/latest/contribution.html) for the code layout. MIT licensed.
