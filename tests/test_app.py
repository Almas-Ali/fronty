"""Request dispatch through App.handle: pages, errors, API, actions, static files, headers."""

import gzip
import json

import pytest

from fronty import App, HTTPError, action, ui


def test_page_with_params_query_and_default_layout(app):
    res = app.handle('GET', '/users/ann%20b?x=1')
    body = res.body.decode()
    assert res.status == 200
    assert '<p>ann b1</p>' in body
    assert '<title>User · Site</title>' in body
    assert 'class="fx-nav"' in body
    assert '/_fx/assets/fronty.css?v=' in body
    assert '/_fx/assets/fronty.js?v=' in body
    assert 'livereload' not in body  # dev only


def test_trailing_slash_and_head(app):
    assert app.handle('GET', '/users/ann/').status == 200
    res = app.handle('HEAD', '/')
    assert res.status == 200
    assert res.body == b''
    assert int(res.headers['Content-Length']) > 0


def test_not_found_and_server_error(app):
    @app.page('/boom')
    def boom():
        raise RuntimeError('secret detail')

    assert app.handle('GET', '/nope').status == 404
    assert app.handle('GET', '/users/ghost').status == 404
    res = app.handle('GET', '/boom')
    assert res.status == 500
    assert b'secret detail' not in res.body  # no traceback outside debug
    app.debug = True
    assert b'secret detail' in app.handle('GET', '/boom').body


def test_custom_error_page_and_broken_error_page(app):
    @app.error(404)
    def missing(request):
        return ui.h1(f'Lost: {request.path}')

    assert b'<h1>Lost: /nope</h1>' in app.handle('GET', '/nope').body

    @app.error(404)
    def broken():
        raise RuntimeError

    res = app.handle('GET', '/nope')
    assert res.status == 404
    assert res.body == b'Not Found'


def test_responses_and_redirects_pass_through(app):
    res = app.handle('GET', '/old')
    assert res.status == 303
    assert res.headers['Location'] == '/'
    assert app.handle('GET', '/teapot').status == 418


def test_api_json_errors_and_method_not_allowed(app):
    res = app.handle('POST', '/api/sum', b'[1, 2]')
    assert json.loads(res.body) == {'sum': 3}
    assert res.content_type == 'application/json'
    bad = app.handle('POST', '/api/sum', b'{oops')
    assert bad.status == 400
    assert json.loads(bad.body) == {'error': 'Malformed JSON body'}
    res = app.handle('GET', '/api/sum')
    assert res.status == 405
    assert res.headers['Allow'] == 'POST'


def test_route_conflicts_are_rejected(app):
    with pytest.raises(ValueError, match='conflict'):
        app.page('/')(lambda: None)


@action
def greet(name, request):
    if name == 'admin':
        raise HTTPError(403, 'nope')
    return ui.b(f'hi {name} via {request.method}')


ACTION = '/_fx/action/test_app.greet'
OK = {'X-Fronty': '1'}


def test_action_call_and_escaping(app):
    assert app.handle('POST', ACTION, b'name=<x>', OK).body == b'<b>hi &lt;x&gt; via POST</b>'
    assert app.handle('POST', ACTION, b'name=', OK).body == b'<b>hi  via POST</b>'  # blank fields kept


def test_action_security(app):
    assert app.handle('POST', ACTION, b'name=x').status == 403  # no header: cross-site form post
    evil = {**OK, 'Origin': 'https://evil.example', 'Host': 'mysite.com'}
    assert app.handle('POST', ACTION, b'name=x', evil).status == 403
    same = {**OK, 'Origin': 'https://mysite.com', 'Host': 'mysite.com'}
    assert app.handle('POST', ACTION, b'name=x', same).status == 200
    assert app.handle('GET', ACTION).status == 405
    assert app.handle('POST', '/_fx/action/os.system', b'', OK).status == 404  # only @action functions


def test_action_errors_are_plain_text(app):
    assert app.handle('POST', ACTION, b'', OK).body == b'Missing field: name'
    res = app.handle('POST', ACTION, b'name=admin', OK)
    assert res.status == 403
    assert res.body == b'nope'


def test_static_files_etag_and_traversal(app, tmp_path):
    (tmp_path / 'public').mkdir()
    (tmp_path / 'public' / 'hi.txt').write_text('hello')
    (tmp_path / 'secret.txt').write_text('no')
    res = app.handle('GET', '/hi.txt')
    assert res.body == b'hello'
    assert res.content_type == 'text/plain; charset=utf-8'
    assert app.handle('GET', '/hi.txt', headers={'If-None-Match': res.headers['ETag']}).status == 304
    for path in ('/../secret.txt', '/%2e%2e/secret.txt', '/%00'):
        assert app.handle('GET', path).status == 404
    assert app.handle('POST', '/hi.txt').status == 404


def test_built_in_assets_are_cached_forever(app):
    css_url = app.handle('GET', '/').body.decode().split('rel="stylesheet" href="')[1].split('"')[0]
    res = app.handle('GET', css_url)
    assert res.status == 200
    assert 'immutable' in res.headers['Cache-Control']
    assert app.handle('GET', css_url, headers={'If-None-Match': res.headers['ETag']}).status == 304
    assert app.handle('GET', '/_fx/assets/fronty.css').headers['Cache-Control'] == 'no-cache'
    assert app.handle('GET', '/_fx/assets/../app.py').status == 404


def test_security_headers_and_gzip(app):
    app.page('/big')(lambda: ui.p('x' * 2000))
    res = app.handle('GET', '/big', headers={'Accept-Encoding': 'gzip, br'})
    assert res.headers['X-Content-Type-Options'] == 'nosniff'
    assert res.headers['Content-Encoding'] == 'gzip'
    assert b'x' * 2000 in gzip.decompress(res.body)
    assert 'Content-Encoding' not in app.handle('GET', '/big').headers  # client didn't ask
    assert 'Content-Encoding' not in app.handle('GET', '/', headers={'Accept-Encoding': 'gzip'}).headers  # tiny


def test_custom_layout_head_and_accent(tmp_path):
    site = App('S', accent='#e11d48', public=tmp_path)
    site.head.append(ui.link(rel='icon', href='/i.png'))
    site.layout(lambda content: ui.div(content, id='shell'))
    site.page('/')(lambda: 'hi')
    body = site.handle('GET', '/').body.decode()
    assert '<div id="shell">hi</div>' in body
    assert '--fx-accent:#e11d48' in body
    assert 'href="/i.png"' in body
    with pytest.raises(ValueError, match='accent'):
        App(accent='red}</style><script>')
