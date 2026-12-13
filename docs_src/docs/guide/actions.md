# Server actions

A server action is a Python function the browser can call. The HTML it returns replaces part of the page.
You write no JavaScript.

```python
from fronty import action, ui

count = 0


@action
def increment():
    global count
    count += 1
    return counter()            # replaces the clicked button


def counter():
    return ui.button(f'Clicked {count} times', on_click=increment)
```

## Forms

Form fields arrive as keyword arguments, matched by name:

```python
@action
def subscribe(email, request):
    save(email)
    return ui.alert(f'Thanks, {email}!', kind='success')   # replaces the form


ui.form(
    ui.field('Email', 'email', type='email', required=True),
    ui.button('Subscribe'),
    action=subscribe,
)
```

If a required field is missing, the action responds with `400`. Declare `request` to read cookies, headers or the raw body.

## Updating another element

```python
ui.button('Refresh', on_click=refresh, swap='#stats')   # result replaces #stats
```

## Rules

- The function must be module-level and decorated with `@action`. Only decorated functions can be called.
- Actions require a same-origin `POST` with the `X-Fronty` header that the runtime sends. This blocks cross-site request forgery.
- Return elements or a `Response`. Raise `HTTPError(403, '...')` to refuse.
- Module-level variables are shared by **all visitors** and reset on restart. Keep real data in a database.
