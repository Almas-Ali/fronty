# Pages & routing

## Decorator routes

```python
@app.page('/')
def home():
    return ui.h1('Home')


@app.page('/blog/{slug}', title='Blog')
def post(slug):            # path segments become arguments
    return ui.h1(slug)


@app.page('/search')
def search(request):       # declare `request` to receive it
    return ui.p(request.query.get('q', ''))
```

A page returns anything renderable: an element, a string, or a list of them.
Return a `Response` for full control, e.g. `redirect('/login')`.

## File routes

| File | URL |
|---|---|
| `pages/index.py` | `/` |
| `pages/about.py` | `/about` |
| `pages/blog/index.py` | `/blog` |
| `pages/blog/[slug].py` | `/blog/{slug}` |
| `pages/_helpers.py` | ignored (leading `_`) |

Each file defines `page()` and may set `title = '...'` and `paths()` (see [Deployment](../deployment.md#static-export)).

## Layouts

By default every page gets a navbar (from `App(nav=...)`) and a centred `<main>`. To replace it:

```python
@app.layout                       # or pages/layout.py with def layout(content)
def layout(content, request):
    return [
        ui.navbar('Acme', {'Home': '/', 'Docs': '/docs'}, current=request.path),
        ui.main(content, class_='fx-main'),
        ui.footer(ui.p('© Acme', class_='fx-muted'), class_='fx-main'),
    ]
```

## Errors and redirects

```python
from fronty import HTTPError, NotFound, redirect


@app.page('/posts/{slug}')
def post(slug):
    if slug not in POSTS:
        raise NotFound
    ...


@app.page('/admin')
def admin(request):
    if 'session' not in request.cookies:
        return redirect('/login')
    raise HTTPError(403, 'Admins only')


@app.error(404)
def not_found(request):
    return ui.hero('Lost?', f'Nothing at {request.path}.', ui.link_button('Home', '/'))
```

Tracebacks are only shown in `fronty dev`. In production, errors are logged and visitors see a generic page.

## Head tags and theme

```python
app = App('Acme', accent='#e11d48', lang='en')
app.head.append(ui.link(rel='icon', href='/favicon.png'))
app.head.append(ui.meta(name='description', content='Acme makes anvils.'))
```
