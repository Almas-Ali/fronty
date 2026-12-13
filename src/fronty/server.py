"""Built-in HTTP server (standard library only).

Production mode uses a bounded worker pool, socket timeouts and graceful shutdown on SIGTERM.
It suits small and medium sites; for heavy traffic run the app under any WSGI server
(``waitress-serve mysite:app``, ``gunicorn mysite:app``): ``App`` is a WSGI callable.
"""

from __future__ import annotations

import logging
import os
import signal
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import TYPE_CHECKING, Any, ClassVar

from .reloader import LIVE_RELOAD_PATH, is_child, run_with_reloader

if TYPE_CHECKING:
    from .app import App

logger = logging.getLogger('fronty')


class Handler(BaseHTTPRequestHandler):
    app: ClassVar[App]
    dev: ClassVar[bool] = False

    protocol_version = 'HTTP/1.1'
    server_version = 'Fronty'
    timeout = 30  # seconds; drops idle keep-alive and slow (slowloris) clients

    def _dispatch(self) -> None:
        if self.dev and self.path == LIVE_RELOAD_PATH:
            return self._event_stream()
        try:
            length = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            return self.send_error(400, 'Bad Content-Length')
        if not 0 <= length <= self.app.max_body:
            return self.send_error(413)
        body = self.rfile.read(length) if length else b''
        response = self.app.handle(self.command, self.path, body, dict(self.headers))
        self.send_response(response.status)
        for name, value in response.headers.items():
            self.send_header(name, value)
        self.end_headers()
        if response.body:
            self.wfile.write(response.body)

    do_GET = do_HEAD = do_POST = do_PUT = do_PATCH = do_DELETE = do_OPTIONS = _dispatch

    def _event_stream(self) -> None:
        """Held open until the dev server restarts; the browser reloads when it drops."""
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream')
        self.send_header('Cache-Control', 'no-cache')
        self.end_headers()
        self.close_connection = True
        try:
            while True:
                self.wfile.write(b': ping\n\n')
                self.wfile.flush()
                time.sleep(15)
        except OSError:
            pass

    def version_string(self) -> str:
        return self.server_version  # don't advertise the Python version

    def log_request(self, code: int | str = '-', size: int | str = '-') -> None:
        if self.path != LIVE_RELOAD_PATH:
            logger.info('  %s %s %s', self.command, self.path, int(code) if isinstance(code, int) else code)

    def log_error(self, format: str, *args: Any) -> None:
        # Called before a request line exists (so no self.path); an idle keep-alive timeout is routine.
        if not format.startswith('Request timed out'):
            logger.warning('  ' + format, *args)


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != 'nt'  # on Windows SO_REUSEADDR lets two servers share a port

    def handle_error(self, request: Any, client_address: Any) -> None:
        if isinstance(sys.exc_info()[1], (ConnectionError, TimeoutError)):
            return  # the client went away (closed tab, navigation, network drop): not a server error
        logger.exception('  error serving %s', client_address[0])


class PooledHTTPServer(_Server):
    """Like ThreadingHTTPServer, but with a fixed number of worker threads."""

    def __init__(self, address: tuple[str, int], handler: type[BaseHTTPRequestHandler], workers: int) -> None:
        super().__init__(address, handler)
        self._pool = ThreadPoolExecutor(max_workers=workers, thread_name_prefix='fronty')

    def process_request(self, request: Any, client_address: Any) -> None:
        self._pool.submit(self.process_request_thread, request, client_address)

    def server_close(self) -> None:
        super().server_close()
        self._pool.shutdown(wait=False, cancel_futures=True)


class DevHTTPServer(_Server):
    """One thread per connection: live-reload streams stay open without starving a pool."""


def make_server(app: App, host: str, port: int, *, dev: bool = False, workers: int = 32) -> ThreadingHTTPServer:
    """Create (but don't start) a server. ``port=0`` picks a free port."""
    app.debug = dev
    handler = type('FrontyHandler', (Handler,), {'app': app, 'dev': dev})
    if dev:
        return DevHTTPServer((host, port), handler)
    return PooledHTTPServer((host, port), handler, workers)


def serve(app: App, host: str = '127.0.0.1', port: int = 8000, *, dev: bool = False, workers: int = 32) -> None:
    if dev and not is_child():
        return run_with_reloader()
    server = make_server(app, host, port, dev=dev, workers=workers)
    _stop_on_sigterm(server)
    mode = 'dev mode, auto-reload on' if dev else f'production, {workers} workers'
    logger.info('\n  Fronty running at http://%s:%s  (%s)\n', host or '0.0.0.0', server.server_address[1], mode)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def _stop_on_sigterm(server: ThreadingHTTPServer) -> None:
    """Containers and process managers stop apps with SIGTERM: stop accepting and exit cleanly."""
    if threading.current_thread() is not threading.main_thread():
        return

    def stop(signum: int, frame: Any) -> None:
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
