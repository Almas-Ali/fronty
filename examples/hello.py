"""A small website in one file.  Run:  python examples/hello.py  -> http://127.0.0.1:8000"""

from fronty import App, NotFound, action, ui

app = App('Acme', nav={'Home': '/', 'Blog': '/blog', 'Contact': '/contact'})

POSTS = {
    'hello-world': ('Hello, world', 'Fronty turns Python functions into pages.'),
    'zero-deps': ('Zero dependencies', 'Only Python. No Node, no npm, no build step.'),
}
likes = 0  # shared by everyone: fine for a demo, use a database for real data


@action
def like():
    global likes
    likes += 1
    return like_button()


def like_button():
    return ui.button(f'♥ {likes}', on_click=like, class_='secondary')


@app.page('/')
def home():
    return [
        ui.hero(
            'Websites in pure Python',
            'Pages, layouts, server actions and a clean design. Nothing to install but Python.',
            ui.link_button('Read the blog', '/blog'),
            like_button(),
        ),
        ui.grid(
            ui.card(ui.p('Each @app.page is a route.'), title='Routing'),
            ui.card(ui.p('Buttons call Python. No JavaScript.'), title='Actions'),
            ui.card(ui.p('Light and dark themes built in.'), title='Design'),
        ),
    ]


@app.page('/blog', title='Blog')
def blog():
    return ui.stack(
        ui.h1('Blog'),
        *(ui.card(ui.p(text), title=ui.a(name, href=f'/blog/{slug}')) for slug, (name, text) in POSTS.items()),
    )


@app.page('/blog/{slug}')
def post(slug):
    if slug not in POSTS:
        raise NotFound
    name, text = POSTS[slug]
    return ui.stack(ui.badge('Post'), ui.h1(name), ui.p(text), ui.a('← All posts', href='/blog'))


@action
def send(email, message):
    return ui.alert(f'Thanks! We will reply to {email}.', kind='success')


@app.page('/contact', title='Contact')
def contact():
    return ui.card(
        ui.form(
            ui.field('Email', 'email', type='email', required=True),
            ui.field('Message', 'message', type='textarea'),
            ui.button('Send'),
            action=send,
        ),
        title='Say hi',
    )


@app.api('/api/posts')
def posts_api():
    return [{'slug': slug, 'title': name} for slug, (name, _) in POSTS.items()]


if __name__ == '__main__':
    app.run()
