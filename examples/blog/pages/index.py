from posts import POSTS

from fronty import ui

title = 'Posts'


def page():
    return ui.stack(
        ui.h1('Field Notes'),
        ui.p('Short posts about building for the web with Python.', class_='fx-muted'),
        *(
            ui.card(
                ui.p(post['date'], class_='fx-muted'),
                ui.p(post['body']),
                title=ui.a(post['title'], href=f'/posts/{slug}'),
            )
            for slug, post in POSTS.items()
        ),
    )
