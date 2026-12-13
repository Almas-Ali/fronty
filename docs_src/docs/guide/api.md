# API routes

```python
@app.api('/api/posts')
def list_posts():
    return [{'slug': 'hello', 'title': 'Hello'}]       # sent as JSON


@app.api('/api/posts', methods=('POST',))
def create_post(request):
    data = request.json()                               # 400 on malformed JSON
    return Response.json(save(data), status=201)


@app.api('/api/posts/{slug}', methods=('GET', 'DELETE'))
def post(slug, request):
    if request.method == 'DELETE':
        ...
```

Errors from API routes are JSON: `{"error": "..."}` with the matching status code.
Wrong methods get `405` with an `Allow` header.

## The request object

| Attribute | Contents |
|---|---|
| `request.method`, `request.path` | `'GET'`, `'/api/posts'` |
| `request.query` | query string as a dict |
| `request.form` | URL-encoded form fields |
| `request.json()` | parsed JSON body |
| `request.cookies` | cookies as a dict |
| `request.headers` | headers (lower-case names) |
| `request.body` | raw bytes |
