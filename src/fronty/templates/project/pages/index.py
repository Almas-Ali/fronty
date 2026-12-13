from fronty import action, ui

title = 'Home'
likes = 0


@action
def like():
    global likes
    likes += 1
    return like_button()


def like_button():
    return ui.button(f'♥ {likes}', on_click=like, class_='secondary')


def page():
    return [
        ui.hero(
            'Welcome to {{name}}',
            'Edit pages/index.py and save. The browser reloads by itself.',
            ui.link_button('About', '/about'),
            like_button(),
        ),
        ui.grid(
            ui.card(ui.p('Every file in pages/ is a route.'), title='File routing'),
            ui.card(ui.p('Python functions run on click. No JavaScript.'), title='Server actions'),
            ui.card(ui.p('Light and dark themes out of the box.'), title='Built-in design'),
        ),
    ]
