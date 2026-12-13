from posts import POSTS

from fronty import NotFound, ui


def paths():
    """Which posts `fronty build` exports."""
    return [{'slug': slug} for slug in POSTS]


def page(slug):
    post = POSTS.get(slug)
    if post is None:
        raise NotFound
    return ui.article(
        ui.badge(post['date']),
        ui.h1(post['title']),
        ui.p(post['body']),
        ui.a('← All posts', href='/'),
    )
