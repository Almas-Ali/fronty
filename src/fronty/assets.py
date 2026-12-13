"""Built-in CSS/JS, served from ``/_fx/assets/`` with content-hash URLs so browsers cache them for a year."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from functools import cache
from pathlib import Path

from .http import Request, Response

PREFIX = '/_fx/assets/'
_DIR = Path(__file__).parent / 'static'
_TYPES = {'.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8'}
_NAMES = frozenset({'fronty.css', 'fronty.js', 'livereload.js'})


@dataclass(frozen=True)
class Asset:
    name: str
    body: bytes
    version: str

    @property
    def url(self) -> str:
        return f'{PREFIX}{self.name}?v={self.version}'

    def response(self, request: Request) -> Response:
        etag = f'"{self.version}"'
        cache = 'public, max-age=31536000, immutable' if request.query.get('v') == self.version else 'no-cache'
        headers = {'ETag': etag, 'Cache-Control': cache}
        if request.headers.get('if-none-match') == etag:
            return Response(status=304, headers=headers)
        return Response(self.body, headers={'Content-Type': _TYPES[Path(self.name).suffix], **headers})


@cache
def get(name: str) -> Asset | None:
    if name not in _NAMES:
        return None
    body = (_DIR / name).read_bytes()
    return Asset(name, body, hashlib.sha256(body).hexdigest()[:12])
