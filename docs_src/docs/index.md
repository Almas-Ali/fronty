# Fronty

[![logo](./assets/images/fronty.png "Fronty Logo")][docs]

<center>
<em>Build websites in pure Python</em>
</center>

Created by [Md. Almas Ali][almas]

[![pypi](https://img.shields.io/pypi/v/fronty.svg)](https://pypi.python.org/pypi/fronty)
[![python](https://img.shields.io/pypi/pyversions/fronty.svg)](https://pypi.python.org/pypi/fronty)
[![Hits](https://hits.sh/almas-ali.github.io/fronty.svg)](https://hits.sh/almas-ali.github.io/fronty/)
[![Total downloads](https://static.pepy.tech/badge/fronty)](https://pepy.tech/project/fronty)
[![This month downloads](https://static.pepy.tech/badge/fronty/month)](https://pepy.tech/project/fronty)
[![license](https://img.shields.io/github/license/Almas-Ali/fronty.svg)](https://github.com/Almas-Ali/fronty/blob/main/LICENSE)
[![stars](https://img.shields.io/github/stars/Almas-Ali/fronty.svg?style=social)][github]

---

**Documentation**: [https://almas-ali.github.io/fronty][docs]{:target="\_blank"}

**Source Code**: [https://github.com/Almas-Ali/fronty][github]{:target="\_blank"}

---

Fronty builds websites in pure Python: pages, layouts, server actions, SPA navigation and a clean built-in
design system. Zero dependencies: if Python 3.10+ runs, Fronty runs. No Node, no npm, no build step.

## The key features are:

- **Pure Python**: no HTML, CSS or JavaScript to write (you still can, if you want).
- **Zero dependencies**: the server, styles and browser runtime ship inside the package.
- **File-based routing** with layouts and dynamic `[slug]` pages, or plain `@app.page` decorators.
- **Server actions**: a button calls a Python function; no API to write.
- **SPA navigation**: no full page reloads, with hover prefetch and scroll restoration.
- **Built-in design system**: light and dark themes plus ready-made components.
- **Production ready**: threaded server, gzip, security headers, WSGI support and static export.

![Example app](./assets/images/examples/hello-light.png "A Fronty app in light mode")

## Hello, Fronty

```python
from fronty import App, action, ui

app = App('Acme', nav={'Home': '/', 'About': '/about'})
likes = 0


@action
def like():
    global likes
    likes += 1
    return like_button()  # the returned HTML replaces the button


def like_button():
    return ui.button(f'♥ {likes}', on_click=like, class_='secondary')


@app.page('/')
def home():
    return ui.hero('Websites in pure Python', 'Nothing to install but Python.', like_button())


if __name__ == '__main__':
    app.run()  # http://127.0.0.1:8000, reloads on save
```

## Coming from Next.js

| Feature | Next.js | Fronty |
|---|---|---|
| Routing | `app/page.tsx` | `pages/index.py` or `@app.page('/')` |
| Dynamic routes | `[slug]` | `pages/blog/[slug].py` or `'/blog/{slug}'` |
| Layouts | `layout.tsx` | `pages/layout.py` or `@app.layout` |
| Client navigation | `<Link>` | automatic for every same-site link, with hover prefetch |
| Server actions | `"use server"` | `@action` |
| API routes | `route.ts` | `@app.api('/api/x')` |
| Static export | `output: 'export'` | `fronty build` |
| Styling | Tailwind / CSS | built-in light and dark theme with components |
| Production server | `next start` | `fronty start`, or any WSGI server |

Next: [Installation](installation.md) · [Quick start](quick-start.md) · [Examples](examples.md)

!!! note "Looking for the 0.0.x docs?"
    Fronty 0.1 is a rewrite. The old components, widgets and customization guides are in the
    [0.0.6 docs](https://almas-ali.github.io/fronty/0.0.6/); switch versions from the selector in the header.

## Sponsors

No sponsors yet. Be the first one to sponsor this project. [Become a sponsor][sponsor]{:target="\_blank"}

[almas]: https://github.com/Almas-Ali "Md. Almas Ali"
[github]: https://github.com/Almas-Ali/fronty "Fronty"
[docs]: https://almas-ali.github.io/fronty/ "Docs"
[pypi]: https://pypi.org/project/fronty/ "Pypi"
[sponsor]: https://linkedin.com/in/md-almasali "Contact the author"
