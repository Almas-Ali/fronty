import pytest

from fronty.build import MARKER, BuildError


def test_build_fails_on_non_200_pages(app, tmp_path):
    with pytest.raises(BuildError, match='/old returned 303'):
        app.build(tmp_path / 'dist')


def test_export_contents(tmp_path):
    from fronty import App, ui

    site = App('S', public=tmp_path / 'public')
    (tmp_path / 'public').mkdir()
    (tmp_path / 'public' / 'robots.txt').write_text('ok')
    site.page('/')(lambda: ui.h1('Home'))
    site.page('/p/{id}', paths=lambda: [{'id': 'a b'}])(lambda id: ui.p(id))
    site.page('/skip/{id}')(lambda id: id)  # dynamic without paths: skipped with a warning

    out = tmp_path / 'dist'
    files = {f.relative_to(out).as_posix() for f in site.build(out)}
    assert files == {'index.html', 'p/a b/index.html', '404.html'}
    assert (out / 'robots.txt').read_text() == 'ok'
    assert (out / '_fx' / 'assets' / 'fronty.css').exists()
    assert b'<p>a b</p>' in (out / 'p' / 'a b' / 'index.html').read_bytes()
    assert (out / MARKER).exists()
    site.build(out)  # rebuilding over a previous build is allowed


def test_refuses_to_delete_foreign_folders(tmp_path):
    from fronty import App

    project = tmp_path / 'project'
    project.mkdir()
    (project / 'important.py').write_text('keep me')
    with pytest.raises(BuildError, match='refusing'):
        App(public=tmp_path / 'none').build(project)
    assert (project / 'important.py').exists()


@pytest.mark.parametrize('bad', ['..', '.', ''])
def test_rejects_traversal_params(tmp_path, bad):
    from fronty import App

    site = App(public=tmp_path / 'none')
    site.page('/p/{id}', paths=lambda: [{'id': bad}])(lambda id: id)
    with pytest.raises(BuildError, match='invalid path parameter'):
        site.build(tmp_path / 'dist')
