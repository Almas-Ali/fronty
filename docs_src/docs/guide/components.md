# UI & components

## Any HTML tag

Every tag is a function on `ui`. Positional arguments are children, keyword arguments are attributes.

```python
ui.div(ui.h1('Title'), ui.p('Text'), class_='box', id='intro')
ui.a('Docs', href='/docs', data_track='nav')   # data-track="nav"
ui.input(type='email', required=True)          # boolean attribute
ui.label('Email', for_='email')                # trailing _ avoids Python keywords
ui.my_widget()                                 # <my-widget></my-widget>
```

| Rule | Example |
|---|---|
| `_` in names becomes `-` | `aria_label='Close'` → `aria-label` |
| `True` renders the bare attribute, `False`/`None` omit it | `hidden=True` |
| Lists and generators are flattened | `ui.ul(ui.li(x) for x in items)` |
| `None` and booleans render nothing | `ui.p('Hi', user and ui.b(user))` |

**Text is always escaped.** Use `ui.raw('<b>trusted</b>')` only for HTML you control.
Elements work in Jinja, Flask and Django templates too (they implement `__html__`).

## Components

| Component | Use |
|---|---|
| `ui.navbar(brand, links, current=path)` | sticky top navigation |
| `ui.hero(title, text, *buttons)` | page intro |
| `ui.card(*children, title=...)` | content box |
| `ui.grid(*children, min='240px')` | responsive columns |
| `ui.stack(*children, gap='1rem')` | vertical spacing |
| `ui.row(*children, gap='.75rem')` | horizontal, wrapping |
| `ui.link_button(text, href, variant)` | a link that looks like a button |
| `ui.badge(text)` | small label |
| `ui.alert(*children, kind='info')` | `info`, `success` or `error` message |
| `ui.field(label, name, type='text')` | labelled input (`type='textarea'` for a textarea) |
| `ui.data_table(rows, columns=None)` | table from a list of dicts |

Native elements are styled too: `ui.button`, `ui.input`, `ui.table`, `ui.pre` and more look good without classes.
Button variants: `class_='secondary'` or `class_='ghost'`.

## Your own components

A component is just a function:

```python
def pricing_card(plan, price, *features):
    return ui.card(
        ui.p(ui.b(price), ' / month'),
        ui.ul(ui.li(f) for f in features),
        ui.link_button('Choose', f'/signup?plan={plan}'),
        title=plan.title(),
    )
```

## Theme

The theme uses CSS variables and follows the visitor's light/dark preference.
Change the accent with `App(accent='#e11d48')`, or override any variable in your own stylesheet:

```python
app.head.append(ui.link(rel='stylesheet', href='/site.css'))   # public/site.css
```

```css
:root { --fx-radius: 6px; --fx-width: 960px; --fx-font: 'Inter', sans-serif; }
```
