"""The real HTTP stack: built-in server over a socket, and the WSGI adapter."""

import http.client
import io
import logging
import socket
import struct
import threading
import time
from wsgiref.validate import validator

import pytest

from fronty.server import make_server


@pytest.fixture(params=[False, True], ids=['production', 'dev'])
def server(app, request):
    srv = make_server(app, '127.0.0.1', 0, dev=request.param, workers=4)
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    yield srv
    srv.shutdown()
    srv.server_close()


def fetch(server, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection(*server.server_address, timeout=5)
    conn.request(method, path, body=body, headers=headers or {})
    res = conn.getresponse()
    data = res.read()
    conn.close()
    return res, data


def test_pages_over_http(server):
    res, body = fetch(server, 'GET', '/users/ann')
    assert res.status == 200
    assert res.getheader('Server') == 'Fronty'  # no Python version leaked
    assert b'<p>ann</p>' in body


def test_api_post_and_head_over_http(server):
    res, body = fetch(server, 'POST', '/api/sum', body=b'[2, 3]')
    assert body == b'{"sum": 5}'
    res, body = fetch(server, 'HEAD', '/')
    assert res.status == 200
    assert body == b''


def test_keep_alive_reuses_connection(server):
    conn = http.client.HTTPConnection(*server.server_address, timeout=5)
    for _ in range(3):
        conn.request('GET', '/')
        assert conn.getresponse().read()
    conn.close()


def test_body_limits_over_http(server, app):
    app.max_body = 10
    res, _ = fetch(server, 'POST', '/api/sum', body=b'[' + b'1,' * 20 + b'1]')
    assert res.status == 413
    res, _ = fetch(server, 'POST', '/api/sum', headers={'Content-Length': 'abc'})
    assert res.status == 400


def test_idle_and_aborted_connections_are_silent(server, capsys, caplog):
    server.RequestHandlerClass.timeout = 0.2
    idle = socket.create_connection(server.server_address)  # keep-alive client that never sends
    aborted = socket.create_connection(server.server_address)
    aborted.sendall(b'GET / HT')  # half a request, then a hard reset (what browsers do on navigation)
    aborted.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack('ii', 1, 0))
    aborted.close()
    time.sleep(0.6)
    idle.close()
    assert 'Traceback' not in capsys.readouterr().err
    assert not [r for r in caplog.records if r.levelno >= logging.WARNING]


def call_wsgi(app, method, path, query='', body=b'', **extra):
    environ = {
        'REQUEST_METHOD': method,
        'SCRIPT_NAME': '',
        'PATH_INFO': path.encode().decode('latin-1'),
        'QUERY_STRING': query,
        'SERVER_NAME': 'test',
        'SERVER_PORT': '80',
        'SERVER_PROTOCOL': 'HTTP/1.1',
        'CONTENT_LENGTH': str(len(body)),
        'wsgi.version': (1, 0),
        'wsgi.url_scheme': 'http',
        'wsgi.input': io.BytesIO(body),
        'wsgi.errors': io.StringIO(),
        'wsgi.multithread': True,
        'wsgi.multiprocess': False,
        'wsgi.run_once': False,
        **extra,
    }
    captured = {}

    def start_response(status, headers, exc_info=None):
        captured['status'], captured['headers'] = status, dict(headers)
        return lambda data: None

    result = validator(app)(environ, start_response)  # PEP 3333 compliance checks
    body = b''.join(result)
    result.close()
    return captured['status'], captured['headers'], body


def test_wsgi_adapter(app):
    status, _headers, body = call_wsgi(app, 'GET', '/users/zoë', 'x=1')
    assert status == '200 OK'
    assert '<p>zoë1</p>' in body.decode()
    status, _, body = call_wsgi(app, 'POST', '/api/sum', body=b'[1]', CONTENT_TYPE='application/json')
    assert body == b'{"sum": 1}'
    status, _, _ = call_wsgi(app, 'GET', '/missing')
    assert status == '404 Not Found'


def test_wsgi_body_limit(app):
    app.max_body = 2
    status, _, _ = call_wsgi(app, 'POST', '/api/sum', body=b'[1, 2]')
    assert status.startswith('413 ')
