# Deployment

## Built-in server

```bash
fronty start --host 0.0.0.0 --port 8000 --workers 32
```

The built-in server uses only the standard library. It has a fixed worker pool, 30-second socket timeouts,
gzip compression, security headers, a request body limit (`App(max_body=...)`, 10 MB by default) and clean shutdown on
`SIGTERM`. It suits small and medium sites. If `--port` is omitted, it uses `$PORT` (Render, Railway, Heroku).

## Any WSGI server

`App` is a standard WSGI application, so for heavy traffic run it under a dedicated server:

```bash
pip install waitress   && waitress-serve --port 8000 app:app      # pure Python, works on Windows
pip install gunicorn   && gunicorn -w 4 -b 0.0.0.0:8000 app:app   # Linux/macOS
```

For a file-routed project, expose the loaded app in a small `wsgi.py`:

```python
from pathlib import Path
from fronty.project import load_project

app = load_project(Path(__file__).parent)
```

## Behind a reverse proxy

Put nginx or Caddy in front for TLS. Keep the `Host` header (`proxy_set_header Host $host;`), or set
`X-Forwarded-Host`, because server actions check that requests come from the same origin.

## Docker

```dockerfile
FROM python:3.13-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir fronty
EXPOSE 8000
CMD ["fronty", "start", "--host", "0.0.0.0", "--port", "8000"]
```

## Static export

```bash
fronty build            # writes dist/
```

Every page becomes `dist/<path>/index.html`, plus `404.html`, the built-in assets and `public/`.
Upload `dist/` to GitHub Pages, Netlify, Cloudflare Pages or S3.

Dynamic pages are exported for each parameter set returned by `paths`:

```python
@app.page('/blog/{slug}', paths=lambda: [{'slug': s} for s in POSTS])
def post(slug): ...
```

In a file route, define `def paths(): ...` next to `page()`.
Server actions and API routes need a running server, so they don't work in a static export.
`fronty build` only deletes an output folder that an earlier build created.
