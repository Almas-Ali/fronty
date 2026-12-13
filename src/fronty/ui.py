"""The ``ui`` namespace: every HTML tag as a function, plus the built-in components.

ui.div(ui.h1('Hello'), class_='box')      # any tag
ui.my_widget()                            # -> <my-widget></my-widget>
ui.card(ui.p('Body'), title='Title')      # components
"""

from __future__ import annotations

from collections.abc import Callable
from functools import partial

from .components import alert, badge, card, data_table, field, grid, hero, link_button, navbar, row, stack
from .html import Element, Raw, el, raw, render

__all__ = [
    'Element',
    'Raw',
    'alert',
    'badge',
    'card',
    'data_table',
    'el',
    'field',
    'grid',
    'hero',
    'link_button',
    'navbar',
    'raw',
    'render',
    'row',
    'stack',
]


def __getattr__(name: str) -> Callable[..., Element]:
    if name.startswith('__'):
        raise AttributeError(name)
    tag: Callable[..., Element] = partial(el, name.replace('_', '-'))
    return tag


def __dir__() -> list[str]:
    return __all__
