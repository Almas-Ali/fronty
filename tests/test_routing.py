from fronty import App
from fronty.routing import Route, Router


def handler():
    return None


def test_static_routes_win_over_dynamic():
    router = Router()
    router.add(Route('/blog/{slug}', handler, frozenset({'GET'})))
    static = router.add(Route('/blog/new', handler, frozenset({'GET'})))
    route, params, _ = router.match('GET', '/blog/new')
    assert route is static
    assert params == {}
    route, params, _ = router.match('GET', '/blog/hello')
    assert params == {'slug': 'hello'}


def test_methods_and_allowed():
    router = Router()
    router.add(Route('/x', handler, frozenset({'GET'})))
    router.add(Route('/x', handler, frozenset({'POST'}), 'api'))
    assert router.match('HEAD', '/x')[0] is not None  # GET implies HEAD
    route, _, allowed = router.match('DELETE', '/x')
    assert route is None
    assert allowed == {'GET', 'HEAD', 'POST'}


def test_special_characters_in_paths_are_literal():
    router = Router()
    router.add(Route('/a.b/{id}', handler, frozenset({'GET'})))
    assert router.match('GET', '/a.b/1')[0] is not None
    assert router.match('GET', '/aXb/1')[0] is None


def test_file_based_pages(tmp_path):
    pages = tmp_path / 'pages'
    (pages / 'blog').mkdir(parents=True)
    (pages / '_private').mkdir()
    (pages / 'index.py').write_text("title = 'Home'\ndef page(): return 'home'")
    (pages / 'blog' / '[slug].py').write_text('def page(slug): return slug\ndef paths(): return [{"slug": "a"}]')
    (pages / 'layout.py').write_text("from fronty import ui\ndef layout(content): return ui.main(content, id='L')")
    (pages / '_private' / 'x.py').write_text('raise SystemExit')
    (pages / '_helpers.py').write_text('raise SystemExit')

    app = App(public=tmp_path).load_pages(pages)
    assert sorted(r.path for r in app.router) == ['/', '/blog/{slug}']
    body = app.handle('GET', '/blog/post-1').body.decode()
    assert '<main id="L">post-1</main>' in body
    assert '<title>Home · Fronty</title>' in app.handle('GET', '/').body.decode()
