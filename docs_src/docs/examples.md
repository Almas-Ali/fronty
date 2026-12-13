# Examples

Both examples live in the [examples folder](https://github.com/Almas-Ali/fronty/tree/main/examples) of the repository.
Fronty draws every screen below with its built-in theme: there's no CSS in either project.

## Hello: one file

[`examples/hello.py`](https://github.com/Almas-Ali/fronty/blob/main/examples/hello.py): decorator routes, a `{slug}` page,
server actions (the ♥ button and a contact form) and a JSON API.

```bash
python examples/hello.py
```

=== "Light"
    ![Hello example, light theme](./assets/images/examples/hello-light.png "Hello example, light theme")

=== "Dark"
    ![Hello example, dark theme](./assets/images/examples/hello-dark.png "Hello example, dark theme")

## Field Notes: a file-routed blog

[`examples/blog`](https://github.com/Almas-Ali/fronty/tree/main/examples/blog): `pages/` routing, a dynamic
`pages/posts/[slug].py` route, a custom `accent` colour and a JSON API at `/api/posts`.

```bash
cd examples/blog
fronty dev        # or: fronty build, for a static site in dist/
```

=== "Posts"
    ![Blog example, post list](./assets/images/examples/blog-light.png "Blog example, post list")

=== "Post (dark)"
    ![Blog example, post page in dark mode](./assets/images/examples/blog-post-dark.png "Blog example, post page")

## Your own

```bash
fronty new mysite && cd mysite && fronty dev
```

See the [quick start](quick-start.md) for a tour of the generated project.
