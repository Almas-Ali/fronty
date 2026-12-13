"""Built-in components. Plain functions over :func:`fronty.html.el`, styled by ``static/fronty.css``."""

from __future__ import annotations

from typing import Any

from .html import Element, el


def _cls(base: str, extra: str | None) -> str:
    return f'{base} {extra}' if extra else base


def _style(var: str, value: str, attrs: dict[str, Any]) -> str:
    return f'{var}:{value};' + str(attrs.pop('style', ''))


def navbar(brand: Any, links: dict[str, str] | None = None, current: str | None = None) -> Element:
    """Sticky top navigation. ``links`` maps label to href; the ``current`` path is highlighted."""
    items = [
        el('a', label, href=href, aria_current='page' if href == current else None)
        for label, href in (links or {}).items()
    ]
    return el(
        'header',
        el('nav', el('a', brand, href='/', class_='fx-brand'), *items, class_='fx-nav-inner', aria_label='Main'),
        class_='fx-nav',
    )


def hero(title: Any, text: Any = None, *actions: Any, class_: str | None = None) -> Element:
    """Large page intro with an optional subtitle and buttons."""
    return el(
        'section',
        el('h1', title),
        el('p', text) if text else None,
        el('div', *actions, class_='fx-row fx-center') if actions else None,
        class_=_cls('fx-hero', class_),
    )


def card(*children: Any, title: Any = None, class_: str | None = None, **attrs: Any) -> Element:
    return el('article', el('h3', title) if title else None, *children, class_=_cls('fx-card', class_), **attrs)


def grid(*children: Any, min: str = '240px', class_: str | None = None, **attrs: Any) -> Element:
    """Responsive grid: as many columns as fit, each at least ``min`` wide."""
    return el('div', *children, class_=_cls('fx-grid', class_), style=_style('--fx-min', min, attrs), **attrs)


def stack(*children: Any, gap: str = '1rem', class_: str | None = None, **attrs: Any) -> Element:
    """Vertical list with even spacing."""
    return el('div', *children, class_=_cls('fx-stack', class_), style=_style('--fx-gap', gap, attrs), **attrs)


def row(*children: Any, gap: str = '.75rem', class_: str | None = None, **attrs: Any) -> Element:
    """Horizontal, wrapping line of items."""
    return el('div', *children, class_=_cls('fx-row', class_), style=_style('--fx-gap', gap, attrs), **attrs)


def link_button(text: Any, href: str, variant: str = 'primary', **attrs: Any) -> Element:
    """A link styled as a button. Variants: ``primary``, ``secondary``, ``ghost``."""
    return el('a', text, href=href, class_=f'btn {variant}', **attrs)


def badge(text: Any) -> Element:
    return el('span', text, class_='fx-badge')


def alert(*children: Any, kind: str = 'info') -> Element:
    """Message box. Kinds: ``info``, ``success``, ``error``."""
    return el('div', *children, class_=f'fx-alert {kind}', role='alert' if kind == 'error' else 'status')


def field(label: str, name: str, type: str = 'text', **attrs: Any) -> Element:
    """Labelled form control. ``type='textarea'`` renders a textarea."""
    attrs.setdefault('id', name)
    control = (
        el('textarea', attrs.pop('value', None), name=name, **attrs)
        if type == 'textarea'
        else el('input', type=type, name=name, **attrs)
    )
    return el('div', el('label', label, for_=attrs['id']), control, class_='fx-field')


def data_table(rows: list[dict[str, Any]], columns: list[str] | None = None) -> Element:
    """Table from a list of dicts. Columns default to the first row's keys."""
    columns = columns or (list(rows[0]) if rows else [])
    return el(
        'div',
        el(
            'table',
            el('thead', el('tr', *(el('th', column, scope='col') for column in columns))),
            el('tbody', *(el('tr', *(el('td', row.get(column)) for column in columns)) for row in rows)),
        ),
        class_='fx-table',
    )
