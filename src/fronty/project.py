"""Project conventions: ``app.py`` (optional config), ``pages/`` (file routes), ``public/`` (static files)."""

from __future__ import annotations

import sys
from pathlib import Path

from .app import App
from .routing import import_file

TEMPLATE = Path(__file__).parent / 'templates' / 'project'


class ProjectError(Exception):
    pass


def load_project(root: Path) -> App:
    """Load the app from ``root/app.py`` (variable ``app``) and register ``root/pages``."""
    root = root.resolve()
    app_file, pages = root / 'app.py', root / 'pages'
    if not app_file.is_file() and not pages.is_dir():
        raise ProjectError(f'no app.py or pages/ folder in {root}')
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))  # lets pages import the project's own modules
    app = App(root.name)
    if app_file.is_file():
        found = getattr(import_file(app_file, 'app'), 'app', None)
        if not isinstance(found, App):
            raise ProjectError(f'{app_file} must define `app = App(...)`')
        app = found
    if pages.is_dir():
        app.load_pages(pages)
    if not app.public.is_absolute():
        app.public = root / app.public
    return app


def create_project(target: Path) -> list[Path]:
    """Copy the starter template to ``target`` (must not exist)."""
    if target.exists():
        raise ProjectError(f'{target} already exists')
    created = []
    for source in sorted(TEMPLATE.rglob('*')):
        if source.is_dir() or '__pycache__' in source.parts:
            continue
        dest = target / source.relative_to(TEMPLATE)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(source.read_text(encoding='utf-8').replace('{{name}}', target.name), encoding='utf-8')
        created.append(dest)
    return created
