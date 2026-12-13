"""Static export: render pages to HTML files that any static host can serve."""

from __future__ import annotations

import logging
import shutil
from pathlib import Path
from typing import TYPE_CHECKING
from urllib.parse import quote, unquote

from . import assets
from .routing import Route

if TYPE_CHECKING:
    from .app import App

logger = logging.getLogger('fronty')

MARKER = '.fronty-build'


class BuildError(RuntimeError):
    pass


def export(app: App, out: Path) -> list[Path]:
    """Write every page to ``out/<path>/index.html``, plus ``404.html``, the built-in assets and ``public/``.

    Dynamic pages are exported for each parameter set their ``paths`` returns. Server actions
    and API routes need a running server and are not exported.
    """
    out = out.resolve()
    _prepare(out)
    if app.public.is_dir():
        shutil.copytree(app.public, out, dirs_exist_ok=True)
    for name in ('fronty.css', 'fronty.js'):
        asset = assets.get(name)
        assert asset is not None
        _write(out, assets.PREFIX + name, asset.body)

    written = []
    for route in app.router:
        if route.kind != 'page':
            continue
        for url in _urls(route):
            response = app.handle('GET', url)
            if response.status != 200:
                raise BuildError(f'{url} returned {response.status}')
            written.append(_write(out, unquote(url).rstrip('/') + '/index.html', response.body))
    written.append(_write(out, '/404.html', app.error_page(404).body))
    (out / MARKER).touch()
    return written


def _urls(route: Route) -> list[str]:
    if not route.is_dynamic:
        return [route.path]
    if route.paths is None:
        logger.warning('  skipped %s: add paths=... to export dynamic pages', route.path)
        return []
    urls = []
    for params in route.paths():
        values = {key: str(value) for key, value in params.items()}
        if any(value in ('', '.', '..') for value in values.values()):
            raise BuildError(f'invalid path parameter for {route.path}: {params}')
        urls.append(route.path.format_map({key: quote(value, safe='') for key, value in values.items()}))
    return urls


def _prepare(out: Path) -> None:
    """Only ever delete a folder that a previous build created (guards against out='.' and friends)."""
    if out.exists():
        if not (out / MARKER).exists() and any(out.iterdir()):
            raise BuildError(f'{out} is not empty and was not created by fronty build; refusing to delete it')
        shutil.rmtree(out)
    out.mkdir(parents=True)


def _write(out: Path, url_path: str, data: bytes) -> Path:
    file = (out / url_path.lstrip('/')).resolve()
    if not file.is_relative_to(out):  # a crafted path parameter must not escape the output folder
        raise BuildError(f'refusing to write outside {out}: {url_path}')
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(data)
    return file
