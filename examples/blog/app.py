"""File-routed project.  Run from this folder:  fronty dev   (or: fronty build)"""

from fronty import App

app = App('Field Notes', nav={'Posts': '/', 'About': '/about'}, accent='#0d9488')


@app.api('/api/posts')
def posts_api():
    from posts import POSTS

    return [{'slug': slug, 'title': post['title']} for slug, post in POSTS.items()]
