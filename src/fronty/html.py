"""The HTML model: elements, escaping and rendering.

Everything is escaped by default. Anything with an ``__html__`` method (``Element``, ``Raw``,
markupsafe ``Markup``) is trusted and inserted as-is, which also makes elements usable
directly in Jinja/Flask/Django templates.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from html import escape
from typing import Any

from . import actions

VOID_TAGS = frozenset(
    ['area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr']
)
_NAME = re.compile(r'^[A-Za-z][A-Za-z0-9_.:-]*$')
_ACTION_KEYS = ('on_click', 'action')


class Raw(str):
    """Trusted HTML, inserted without escaping. Never wrap user input in it."""

    __slots__ = ()

    def __html__(self) -> str:
        return str(self)


def raw(html: str) -> Raw:
    return Raw(html)


class Element:
    __slots__ = ('attrs', 'children', 'tag')

    def __init__(self, tag: str, children: tuple[Any, ...] = (), attrs: dict[str, Any] | None = None) -> None:
        if not _NAME.match(tag):
            raise ValueError(f'invalid tag name: {tag!r}')
        self.tag = tag
        self.children = children
        self.attrs = attrs or {}

    def __html__(self) -> str:
        attrs = ''.join(_render_attr(key, value) for key, value in self.attrs.items())
        if self.tag in VOID_TAGS:
            return f'<{self.tag}{attrs}>'
        return f'<{self.tag}{attrs}>{render(self.children)}</{self.tag}>'

    __str__ = __html__

    def __repr__(self) -> str:
        return f'<Element {self.tag}>'


def render(node: Any) -> str:
    """Render elements, text, numbers and (nested) iterables of them. ``None``/booleans render nothing."""
    if node is None or isinstance(node, bool):
        return ''
    if hasattr(node, '__html__'):
        return str(node.__html__())
    if isinstance(node, (str, int, float)):
        return escape(str(node), quote=False)
    if isinstance(node, Iterable):
        return ''.join(render(child) for child in node)
    return escape(str(node), quote=False)


def _render_attr(key: str, value: Any) -> str:
    if value is None or value is False:
        return ''
    name = key.rstrip('_').replace('_', '-')  # class_ -> class, data_id -> data-id
    if not _NAME.match(name):
        raise ValueError(f'invalid attribute name: {key!r}')
    if value is True:
        return f' {name}'
    return f' {name}="{escape(str(value))}"'


def el(tag: str, *children: Any, **attrs: Any) -> Element:
    """Build an element.

    ``on_click=fn`` (any element) and ``action=fn`` (forms) call a server action;
    ``swap='#id'`` chooses the element the action's result replaces (default: the element itself).
    """
    for key in _ACTION_KEYS:
        handler = attrs.get(key)
        if callable(handler):
            del attrs[key]
            attrs['data_fx'] = actions.action_id(handler)
    if 'swap' in attrs:
        attrs['data_fx_swap'] = attrs.pop('swap')
    return Element(tag, children, attrs)
