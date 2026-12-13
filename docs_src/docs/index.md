# Fronty

**Build websites in pure Python.** Pages, layouts, server actions, SPA navigation and a clean built-in
design system. Zero dependencies: if Python 3.10+ runs, Fronty runs. No Node, no npm, no build step.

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

## What you get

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

Next: [Installation](installation.md) · [Quick start](quick-start.md)
