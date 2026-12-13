"""Serving files from the project's ``public/`` folder."""

from __future__ import annotations

import mimetypes
from pathlib import Path

from .http import Request, Response


def serve_file(root: Path, request: Request) -> Response | None:
    """Return the file at ``request.path`` under ``root``, or None. Blocks ``..`` traversal."""
    if request.method not in ('GET', 'HEAD') or not root.is_dir():
        return None
    root = root.resolve()
    try:
        file = (root / request.path.lstrip('/')).resolve()
    except (OSError, ValueError):  # e.g. NUL bytes in the path
        return None
    if not file.is_relative_to(root) or not file.is_file():
        return None
    stat = file.stat()
    etag = f'"{stat.st_mtime_ns:x}-{stat.st_size:x}"'
    headers = {'ETag': etag, 'Cache-Control': 'no-cache'}  # always revalidate; cheap 304 when unchanged
    if request.headers.get('if-none-match') == etag:
        return Response(status=304, headers=headers)
    content_type = mimetypes.guess_type(file.name)[0] or 'application/octet-stream'
    if content_type.startswith('text/') or content_type in ('application/javascript', 'image/svg+xml'):
        content_type += '; charset=utf-8'
    # shortcut: whole file is read into memory; fine for site assets, put large media on a CDN.
    return Response(file.read_bytes(), headers={'Content-Type': content_type, **headers})
