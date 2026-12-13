"""Browser tests for the JavaScript runtime: SPA navigation and server actions.

Run: pip install -e .[e2e] && playwright install chromium && pytest -m e2e
Set FRONTY_E2E_CHANNEL=msedge (or chrome) to use an installed browser instead.
"""

import os
import threading
from types import SimpleNamespace

import pytest

sync_api = pytest.importorskip('playwright.sync_api')

import fronty.server  # noqa: E402
from fronty import App, action, ui  # noqa: E402
from fronty.server import make_server  # noqa: E402

pytestmark = pytest.mark.e2e

clicks = 0


@action
def click():
    global clicks
    clicks += 1
    return counter()


def counter():
    return ui.button(f'clicks {clicks}', on_click=click, id='counter')


@action
def send(email, message):
    return ui.alert(f'sent {email} {message!r}', kind='success')


def build_app(tmp_path):
    site = App('E2E', nav={'Home': '/', 'Two': '/two', 'Form': '/form'}, public=tmp_path)
    site.page('/')(lambda: [ui.h1('One'), counter(), ui.a('json', href='/api/x', id='json')])
    site.page('/two', title='Two')(lambda: ui.h1('Two'))
    site.page('/form', title='Form')(
        lambda: ui.form(
            ui.field('Email', 'email'), ui.field('Message', 'message', type='textarea'), ui.button('Go'), action=send
        )
    )
    site.api('/api/x')(lambda: {'ok': True})
    return site


@pytest.fixture
def page(tmp_path, request):
    dev = getattr(request, 'param', False)  # parametrize indirectly with True for a dev server
    server = make_server(build_app(tmp_path), '127.0.0.1', 0, dev=dev)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    with sync_api.sync_playwright() as pw:
        try:
            browser = pw.chromium.launch(channel=os.environ.get('FRONTY_E2E_CHANNEL'))
        except Exception as exc:  # no browser available on this machine
            pytest.skip(f'browser not available: {exc}')
        tab = browser.new_page()
        errors = []
        tab.on('pageerror', lambda err: errors.append(err))
        tab.base = f'http://127.0.0.1:{server.server_address[1]}'
        yield tab
        browser.close()
        assert errors == []
    server.shutdown()
    server.server_close()


def test_navigation_without_reload(page):
    page.goto(page.base + '/')
    page.evaluate('window.__alive = true')
    page.hover('nav >> text=Two')
    page.click('nav >> text=Two')
    page.wait_for_url('**/two')
    assert page.evaluate('window.__alive') is True
    assert page.title() == 'Two · E2E'
    assert page.inner_text('[aria-current=page]') == 'Two'
    page.go_back()  # the URL changes at once; the content swaps in after the fetch, so wait for it
    sync_api.expect(page.locator('h1')).to_have_text('One')
    assert page.evaluate('window.__alive') is True


def test_actions_survive_navigation(page):
    page.goto(page.base + '/two')
    page.click('nav >> text=Home')
    page.wait_for_url(page.base + '/')
    before = page.inner_text('#counter')
    page.click('#counter')
    page.wait_for_function(f"document.querySelector('#counter').innerText !== {before!r}")

    page.click('nav >> text=Form')
    page.wait_for_url('**/form')
    page.fill('#email', 'a@b.c')
    page.click('text=Go')
    assert page.inner_text('.fx-alert') == "sent a@b.c ''"  # blank textarea still arrives


def test_non_html_links_fall_back_to_full_load(page):
    page.goto(page.base + '/')
    page.evaluate('window.__alive = true')
    page.click('#json')
    page.wait_for_url('**/api/x')
    assert page.evaluate('window.__alive') is None


@pytest.mark.parametrize('page', [True], indirect=True)
def test_livereload_backs_off_while_server_is_down_then_reloads(page, monkeypatch):
    down = threading.Event()

    def stream_sleep(seconds):
        if down.wait(seconds):
            raise OSError('server going down')  # ends the open live-reload stream

    monkeypatch.setattr(fronty.server, 'time', SimpleNamespace(sleep=stream_sleep))
    page.goto(page.base + '/')
    page.evaluate('window.__alive = true')
    hits = []
    page.on('request', lambda r: hits.append(r.url.removeprefix(page.base)))

    page.route('**/_fx/reload', lambda route: route.abort())  # reconnects fail while "down"
    down.set()
    page.wait_for_timeout(5000)
    assert hits.count('/') == 0  # no polling of the page itself
    assert 1 <= hits.count('/_fx/reload') <= 7  # retries with backoff, not every 400 ms

    down.clear()
    page.unroute('**/_fx/reload')  # back up: the next reconnect reloads the page
    page.wait_for_function('window.__alive === undefined', timeout=15000)
