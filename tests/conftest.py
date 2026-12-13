from __future__ import annotations

from pathlib import Path

import pytest

from fronty import App, NotFound, Response, redirect, ui


@pytest.fixture
def app(tmp_path: Path) -> App:
    """A small site that exercises pages, params, errors, redirects and an API route."""
    site = App('Site', nav={'Home': '/'}, public=tmp_path / 'public')

    @site.page('/')
    def home():
        return ui.h1('Home')

    @site.page('/users/{name}', title='User', paths=lambda: [{'name': 'ann'}, {'name': 'bob'}])
    def user(name, request):
        if name == 'ghost':
            raise NotFound
        return ui.p(name, request.query.get('x'))

    @site.page('/old')
    def old():
        return redirect('/')

    @site.page('/teapot')
    def teapot():
        return Response.text('short and stout', 418)

    @site.api('/api/sum', methods=('POST',))
    def total(request):
        return {'sum': sum(request.json())}

    return site
