"""HTTP primitives shared by the app, the built-in server and the WSGI adapter."""

from __future__ import annotations

import json as jsonlib
from dataclasses import dataclass, field
from functools import cached_property
from http import HTTPStatus
from http.cookies import SimpleCookie
from typing import Any
from urllib.parse import parse_qsl, unquote, urlsplit

HTML = 'text/html; charset=utf-8'
TEXT = 'text/plain; charset=utf-8'
JSON = 'application/json'


@dataclass
class Request:
    method: str
    path: str
    query: dict[str, str] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)  # lower-case names
    body: bytes = b''
    kind: str = 'page'  # page | api | action | static: decides the error format

    @classmethod
    def from_target(cls, method: str, target: str, body: bytes = b'', headers: dict[str, str] | None = None) -> Request:
        """Build from a raw request target such as ``/users/ann%20b?x=1``."""
        url = urlsplit(target)
        return cls(
            method=method.upper(),
            path=unquote(url.path) or '/',
            query=dict(parse_qsl(url.query, keep_blank_values=True)),
            headers={key.lower(): value for key, value in (headers or {}).items()},
            body=body,
        )

    @cached_property
    def form(self) -> dict[str, str]:
        """URL-encoded form fields (blank fields are kept)."""
        return dict(parse_qsl(self.body.decode('utf-8', 'replace'), keep_blank_values=True))

    @cached_property
    def cookies(self) -> dict[str, str]:
        jar = SimpleCookie()
        jar.load(self.headers.get('cookie', ''))
        return {name: morsel.value for name, morsel in jar.items()}

    def json(self) -> Any:
        """Parsed JSON body. Raises ``HTTPError(400)`` on malformed input."""
        try:
            return jsonlib.loads(self.body or b'null')
        except ValueError:
            raise HTTPError(400, 'Malformed JSON body') from None


@dataclass
class Response:
    body: bytes = b''
    status: int = 200
    headers: dict[str, str] = field(default_factory=dict)

    @classmethod
    def html(cls, html: str, status: int = 200) -> Response:
        return cls(html.encode(), status, {'Content-Type': HTML})

    @classmethod
    def text(cls, text: str, status: int = 200) -> Response:
        return cls(text.encode(), status, {'Content-Type': TEXT})

    @classmethod
    def json(cls, data: Any, status: int = 200) -> Response:
        return cls(jsonlib.dumps(data).encode(), status, {'Content-Type': JSON})

    @property
    def content_type(self) -> str:
        return self.headers.get('Content-Type', '')

    @property
    def reason(self) -> str:
        try:
            return HTTPStatus(self.status).phrase
        except ValueError:
            return ''


class HTTPError(Exception):
    """Raise from a page, API route or action to stop with an HTTP error."""

    def __init__(self, status: int, message: str | None = None) -> None:
        self.status = status
        self.message = message or _phrase(status)
        super().__init__(f'{status} {self.message}')


class NotFound(HTTPError):
    def __init__(self, message: str | None = None) -> None:
        super().__init__(404, message)


def redirect(location: str, status: int = 303) -> Response:
    """Return this from a page or action to send the browser elsewhere."""
    return Response(status=status, headers={'Location': location})


def _phrase(status: int) -> str:
    try:
        return HTTPStatus(status).phrase
    except ValueError:
        return 'Error'
