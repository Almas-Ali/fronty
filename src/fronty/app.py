"""The application: route registration, request dispatch, page rendering and the WSGI entry point.

``App.handle()`` is pure (request in, response out). The built-in server, the WSGI adapter,
the static exporter and the tests all go through it.
"""

from __future__ import annotations

import gzip
import inspect
import logging
import re
import traceback
from collections.abc import Callable, Iterable
from functools import cache
from pathlib import Path
from typing import Any, TypeVar
from urllib.parse import quote, urlsplit

from . import actions, assets, components
from .html import Element, el, render
from .http import HTTPError, Request, Response
from .routing import Route, Router, discover_pages
from .static import serve_file

logger = logging.getLogger('fronty')

F = TypeVar('F', bound=Callable[..., Any])

ACTION_PREFIX = '/_fx/action/'
_COLOR = re.compile(r'^[#\w(),.%\s-]+$')
_COMPRESSIBLE = ('text/', 'application/json', 'application/javascript', 'image/svg+xml')
_SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'X-Frame-Options': 'SAMEORIGIN',
}


class App:
    """A Fronty website.

    >>> app = App('My Site', nav={'Home': '/'})
    >>> @app.page('/')
    ... def home():
    ...     return ui.h1('Hello')
    """

    def __init__(
        self,
        title: str = 'Fronty',
        *,
        nav: dict[str, str] | None = None,
        accent: str | None = None,
        public: str | Path = 'public',
        lang: str = 'en',
        max_body: int = 10 * 1024 * 1024,
        debug: bool = False,
    ) -> None:
        if accent is not None and not _COLOR.match(accent):
            raise ValueError(f'invalid accent colour: {accent!r}')
        self.title = title
        self.nav = nav or {}
        self.accent = accent
        self.public = Path(public)
        self.lang = lang
        self.max_body = max_body
        self.debug = debug
        self.head: list[Any] = []  # extra <head> elements, e.g. ui.link(rel='icon', href='/icon.png')
        self.router = Router()
        self._layout: Callable[..., Any] | None = None
        self._error_pages: dict[int, Callable[..., Any]] = {}

    # ------------------------------------------------------------------ registration

    def page(
        self, path: str, *, title: str | None = None, paths: Callable[[], Iterable[dict[str, Any]]] | None = None
    ) -> Callable[[F], F]:
        """Register a page. ``{name}`` segments become arguments; declare ``request`` to get the request.

        ``paths`` lists the parameter sets of a dynamic page for ``fronty build``.
        """

        def register(fn: F) -> F:
            self.router.add(Route(path, fn, frozenset({'GET'}), 'page', title, paths))
            return fn

        return register

    def api(self, path: str, *, methods: Iterable[str] = ('GET',)) -> Callable[[F], F]:
        """Register a JSON endpoint. Return any JSON-serialisable value, or a Response."""

        def register(fn: F) -> F:
            self.router.add(Route(path, fn, frozenset(m.upper() for m in methods), 'api'))
            return fn

        return register

    def layout(self, fn: F) -> F:
        """Wrap every page: ``def layout(content): return [ui.navbar(...), ui.main(content)]``."""
        self._layout = fn
        return fn

    def error(self, status: int) -> Callable[[F], F]:
        """Custom error page: ``@app.error(404)`` with ``def not_found(): return ...``."""

        def register(fn: F) -> F:
            self._error_pages[status] = fn
            return fn

        return register

    def load_pages(self, folder: str | Path = 'pages') -> App:
        """Register every page in ``folder`` (file-based routing, see :func:`routing.discover_pages`).

        Each file defines ``page()`` and may set ``title`` and ``paths``.
        """
        for path, module in discover_pages(Path(folder)):
            if path is None:
                self.layout(module.layout)
            else:
                self.page(path, title=getattr(module, 'title', None), paths=getattr(module, 'paths', None))(module.page)
        return self

    # ------------------------------------------------------------------ request handling

    def handle(self, method: str, target: str, body: bytes = b'', headers: dict[str, str] | None = None) -> Response:
        """Handle one request. ``target`` is the raw path plus query, e.g. ``/blog/hi?x=1``."""
        request = Request.from_target(method, target, body, headers)
        try:
            response = self._dispatch(request)
        except HTTPError as exc:
            response = self._error_response(request, exc.status, exc.message)
        except Exception:
            logger.exception('error handling %s %s', request.method, request.path)
            detail = traceback.format_exc() if self.debug else 'Internal Server Error'
            response = self._error_response(request, 500, detail)
        return self._finalize(request, response)

    def __call__(self, environ: dict[str, Any], start_response: Callable[..., Any]) -> list[bytes]:
        """WSGI entry point: ``gunicorn mysite:app`` or ``waitress-serve mysite:app``."""
        try:
            length = int(environ.get('CONTENT_LENGTH') or 0)
        except ValueError:
            length = -1
        if not 0 <= length <= self.max_body:
            response = self._finalize(Request('POST', '/'), Response.text('Payload Too Large', 413))
        else:
            # PEP 3333 hands PATH_INFO over as latin-1 decoded bytes.
            path = environ.get('PATH_INFO', '/').encode('latin-1').decode('utf-8', 'replace')
            query = environ.get('QUERY_STRING', '')
            headers = {key[5:].replace('_', '-'): value for key, value in environ.items() if key.startswith('HTTP_')}
            if environ.get('CONTENT_TYPE'):
                headers['Content-Type'] = environ['CONTENT_TYPE']
            body = environ['wsgi.input'].read(length) if length else b''
            target = quote(path) + (f'?{query}' if query else '')
            response = self.handle(environ['REQUEST_METHOD'], target, body, headers)
        start_response(f'{response.status} {response.reason}', list(response.headers.items()))
        return [response.body]

    def _dispatch(self, request: Request) -> Response:
        if request.path.startswith(ACTION_PREFIX):
            request.kind = 'action'
            return self._action(request)
        if request.path.startswith(assets.PREFIX):
            asset = assets.get(request.path.removeprefix(assets.PREFIX))
            if asset is None:
                raise HTTPError(404)
            request.kind = 'static'
            return asset.response(request)

        route, params, allowed = self.router.match(request.method, request.path)
        if route is None:
            if allowed:
                response = Response.text('Method Not Allowed', 405)
                response.headers['Allow'] = ', '.join(sorted(allowed))
                return response
            static = serve_file(self.public, request)
            if static is None:
                raise HTTPError(404)
            request.kind = 'static'
            return static

        request.kind = route.kind
        result = _call(route.handler, request, params)
        if isinstance(result, Response):
            return result
        if route.kind == 'api':
            return Response.json(result)
        return self.render(result, request, route.title)

    def _action(self, request: Request) -> Response:
        if request.method != 'POST':
            raise HTTPError(405)
        # A custom header can't be sent cross-site without CORS, which blocks CSRF; Origin is checked too.
        if request.headers.get('x-fronty') != '1' or not _same_origin(request):
            raise HTTPError(403)
        fn = actions.resolve(request.path.removeprefix(ACTION_PREFIX))
        if fn is None:
            raise HTTPError(404, 'Unknown action')
        result = _call(fn, request, request.form)
        return result if isinstance(result, Response) else Response.html(render(result))

    def _error_response(self, request: Request, status: int, message: str) -> Response:
        if request.kind == 'api':
            return Response.json({'error': message}, status)
        if request.kind in ('action', 'static'):
            return Response.text(message, status)
        try:
            return self.render(self._error_content(request, status, message), request, _title(status), status)
        except Exception:  # a broken custom error page must not hide the original error
            logger.exception('error page for %s failed', status)
            return Response.text(message, status)

    def _error_content(self, request: Request, status: int, message: str) -> Any:
        if status in self._error_pages:
            return _call(self._error_pages[status], request, {'status': status, 'message': message})
        if status == 404:
            return components.hero('404', 'This page could not be found.', components.link_button('Go home', '/'))
        body = el('pre', message) if self.debug and status == 500 else el('p', message)
        return [el('h1', f'{status} · {_title(status)}'), body]

    def _finalize(self, request: Request, response: Response) -> Response:
        headers = response.headers
        for name, value in _SECURITY_HEADERS.items():
            headers.setdefault(name, value)
        body = response.body
        if (
            len(body) > 1024
            and 'gzip' in request.headers.get('accept-encoding', '')
            and 'Content-Encoding' not in headers
            and headers.get('Content-Type', '').startswith(_COMPRESSIBLE)
        ):
            body = gzip.compress(body, compresslevel=6, mtime=0)
            headers['Content-Encoding'] = 'gzip'
            headers['Vary'] = 'Accept-Encoding'
        headers['Content-Length'] = str(len(body))
        response.body = b'' if request.method == 'HEAD' else body
        return response

    # ------------------------------------------------------------------ rendering

    def render(self, content: Any, request: Request, title: str | None = None, status: int = 200) -> Response:
        """Wrap page content in the layout and the HTML document."""
        if self._layout is not None:
            body = _call(self._layout, request, {'content': content})
        else:
            body = [
                components.navbar(self.title, self.nav, current=request.path),
                el('main', content, class_='fx-main', id='main'),
            ]
        css, js = assets.get('fronty.css'), assets.get('fronty.js')
        assert css is not None
        assert js is not None
        head: list[Any] = [
            el('meta', charset='utf-8'),
            el('meta', name='viewport', content='width=device-width, initial-scale=1'),
            el('title', f'{title} · {self.title}' if title else self.title),
            el('link', rel='stylesheet', href=css.url),
            el('style', f':root{{--fx-accent:{self.accent}}}') if self.accent else None,
            el('script', src=js.url, defer=True),
            _livereload() if self.debug else None,
            *self.head,
        ]
        document = el('html', el('head', *head), el('body', body), lang=self.lang)
        return Response.html(f'<!doctype html>{render(document)}', status)

    # ------------------------------------------------------------------ run & build

    def run(self, host: str = '127.0.0.1', port: int = 8000, *, dev: bool = True, workers: int = 32) -> None:
        """Serve the app. ``dev`` adds auto-reload, live browser refresh and error tracebacks."""
        from .server import serve

        if not logging.getLogger().handlers:
            logging.basicConfig(level=logging.INFO, format='%(message)s')
        serve(self, host, port, dev=dev, workers=workers)

    def build(self, out: str | Path = 'dist') -> list[Path]:
        """Export pages as static HTML. See :func:`fronty.build.export`."""
        from .build import export

        return export(self, Path(out))

    def error_page(self, status: int) -> Response:
        """Render the error page for ``status`` outside a request (used by static export)."""
        request = Request('GET', f'/__{status}__')
        return self._finalize(request, self._error_response(request, status, _title(status)))


@cache
def _signature(fn: Callable[..., Any]) -> inspect.Signature:
    return inspect.signature(fn)


def _call(fn: Callable[..., Any], request: Request, values: dict[str, Any]) -> Any:
    """Call ``fn`` with the values it declares by name; ``request`` is always available."""
    params = _signature(fn).parameters
    available = {**values, 'request': request}
    if any(p.kind is p.VAR_KEYWORD for p in params.values()):
        return fn(**available)
    for name, param in params.items():
        if name not in available and param.default is param.empty and param.kind is not param.VAR_POSITIONAL:
            raise HTTPError(400, f'Missing field: {name}')
    return fn(**{name: available[name] for name in params if name in available})


def _same_origin(request: Request) -> bool:
    origin = request.headers.get('origin')
    if not origin:
        return True
    host = request.headers.get('x-forwarded-host') or request.headers.get('host')
    return urlsplit(origin).netloc == host


def _title(status: int) -> str:
    return 'Not found' if status == 404 else HTTPError(status).message


def _livereload() -> Element:
    asset = assets.get('livereload.js')
    assert asset is not None
    return el('script', src=asset.url, defer=True)
