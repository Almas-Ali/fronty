"""Server actions: Python functions the browser is allowed to call.

Only functions decorated with :func:`action` are reachable, so a crafted request can never
invoke arbitrary code. Ids are ``module.qualname``, which stay stable across restarts.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TypeVar

F = TypeVar('F', bound=Callable[..., Any])

_ATTR = '__fronty_action__'
_REGISTRY: dict[str, Callable[..., Any]] = {}


def action(fn: F) -> F:
    """Expose ``fn`` to the browser: ``ui.button(on_click=fn)`` or ``ui.form(..., action=fn)``.

    Form fields arrive as keyword arguments; declare ``request`` to receive the request.
    The return value (elements or a Response) is sent back and swapped into the page.
    """
    if '<' in fn.__qualname__:
        raise TypeError('@action needs a module-level function, not a lambda or nested function')
    action_id = f'{fn.__module__}.{fn.__qualname__}'
    setattr(fn, _ATTR, action_id)
    _REGISTRY[action_id] = fn
    return fn


def action_id(fn: Callable[..., Any]) -> str:
    try:
        return str(getattr(fn, _ATTR))
    except AttributeError:
        name = getattr(fn, '__name__', repr(fn))
        raise TypeError(f'{name} must be decorated with @fronty.action') from None


def resolve(action_id: str) -> Callable[..., Any] | None:
    return _REGISTRY.get(action_id)
