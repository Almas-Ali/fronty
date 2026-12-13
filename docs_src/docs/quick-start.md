# Quick start

## Create a project

```bash
fronty new mysite
cd mysite
fronty dev
```

Open <http://127.0.0.1:8000>. Edit any file and save: the server restarts and the browser refreshes by itself.

```
mysite/
  app.py            # app = App('mysite', nav={...})
  pages/
    index.py        # /
    about.py        # /about
  public/
    robots.txt      # served at /robots.txt
```

## Add a page

Create `pages/pricing.py`:

```python
from fronty import ui

title = 'Pricing'


def page():
    return ui.grid(
        ui.card(ui.p('$0 / month'), title='Hobby'),
        ui.card(ui.p('$9 / month'), title='Pro'),
    )
```

It is live at `/pricing`. Add it to the navigation in `app.py`: `nav={'Home': '/', 'Pricing': '/pricing'}`.

## Single-file apps

You don't need the project layout. A script works too:

```python
from fronty import App, ui

app = App('Tiny')
app.page('/')(lambda: ui.h1('Hello'))
app.run()
```

## Commands

| Command | What it does |
|---|---|
| `fronty new NAME` | create a project |
| `fronty dev` | development server with auto-reload and tracebacks |
| `fronty start` | production server (`--host 0.0.0.0 --port 80 --workers 64`; port defaults to `$PORT`) |
| `fronty build` | export static HTML to `dist/` |
