"""URL routing: path patterns, the route table and file-based page discovery."""

from __future__ import annotations

import importlib.util
import re
import sys
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import Any

_PARAM = re.compile(r'\{(\w+)\}')
_FILE_PARAM = re.compile(r'^\[(\w+)\]$')


def normalize(path: str) -> str:
    return '/' + path.strip('/')


@dataclass
class Route:
    path: str
    handler: Callable[..., Any]
    methods: frozenset[str]
    kind: str = 'page'  # page | api
    title: str | None = None
    paths: Callable[[], Any] | None = None  # static export: yields param dicts for dynamic pages
    pattern: re.Pattern[str] = field(init=False)

    def __post_init__(self) -> None:
        self.path = normalize(self.path)
        if 'GET' in self.methods:
            self.methods = self.methods | {'HEAD'}
        regex = _PARAM.sub(lambda m: f'(?P<{m[1]}>[^/]+)', re.escape(self.path).replace(r'\{', '{').replace(r'\}', '}'))
        self.pattern = re.compile(f'^{regex}$')

    @property
    def is_dynamic(self) -> bool:
        return bool(_PARAM.search(self.path))


class Router:
    """Static paths are matched first (dict lookup), then dynamic ones in registration order."""

    def __init__(self) -> None:
        self._static: dict[str, list[Route]] = {}
        self._dynamic: list[Route] = []

    def add(self, route: Route) -> Route:
        for existing in self:
            if existing.path == route.path and existing.methods & route.methods:
                raise ValueError(f'route conflict: {sorted(existing.methods & route.methods)} {route.path}')
        if route.is_dynamic:
            self._dynamic.append(route)
        else:
            self._static.setdefault(route.path, []).append(route)
        return route

    def match(self, method: str, path: str) -> tuple[Route | None, dict[str, str], set[str]]:
        """Return ``(route, params, allowed_methods)``. ``route`` is None if nothing accepts ``method``."""
        path = normalize(path)
        candidates: list[tuple[Route, dict[str, str]]] = [(route, {}) for route in self._static.get(path, [])]
        if not candidates:
            for route in self._dynamic:
                found = route.pattern.match(path)
                if found:
                    candidates.append((route, found.groupdict()))
        allowed: set[str] = set()
        for route, params in candidates:
            if method in route.methods:
                return route, params, allowed
            allowed |= route.methods
        return None, {}, allowed

    def __iter__(self) -> Iterator[Route]:
        for routes in self._static.values():
            yield from routes
        yield from self._dynamic


def import_file(file: Path, name: str) -> ModuleType:
    """Import a source file under a stable module name (keeps @action ids stable across restarts)."""
    spec = importlib.util.spec_from_file_location(name, file)
    if spec is None or spec.loader is None:
        raise ImportError(f'cannot import {file}')
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        del sys.modules[name]
        raise
    return module


def discover_pages(folder: Path) -> Iterator[tuple[str | None, ModuleType]]:
    """Yield ``(route_path, module)`` for each page file; ``route_path`` is None for ``layout.py``.

    ``index.py`` -> ``/``, ``about.py`` -> ``/about``, ``blog/[slug].py`` -> ``/blog/{slug}``.
    Files and folders starting with ``_`` are skipped.
    """
    folder = folder.resolve()
    for file in sorted(folder.rglob('*.py')):
        parts = file.relative_to(folder).with_suffix('').parts
        if any(part.startswith('_') for part in parts):
            continue
        module = import_file(file, 'pages.' + '.'.join(parts))
        if parts == ('layout',):
            yield None, module
            continue
        segments = [_FILE_PARAM.sub(r'{\1}', part) for part in parts]
        if segments[-1] == 'index':
            segments.pop()
        yield '/' + '/'.join(segments), module
