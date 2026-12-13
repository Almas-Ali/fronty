"""Command line: ``fronty new | dev | start | build``."""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

from . import __version__
from .build import BuildError
from .project import ProjectError, create_project, load_project
from .reloader import is_child, run_with_reloader


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='fronty', description='Build websites in pure Python.')
    parser.add_argument('--version', action='version', version=f'fronty {__version__}')
    sub = parser.add_subparsers(dest='command', required=True)

    new = sub.add_parser('new', help='create a project')
    new.add_argument('name')

    default_port = int(os.environ.get('PORT', 8000))
    dev = sub.add_parser('dev', help='run with auto-reload and live refresh')
    start = sub.add_parser('start', help='run in production mode')
    for command in (dev, start):
        command.add_argument('--host', default='127.0.0.1', help='use 0.0.0.0 to accept outside connections')
        command.add_argument('--port', type=int, default=default_port, help='default: $PORT or 8000')
    start.add_argument('--workers', type=int, default=32, help='worker threads (default: 32)')

    build = sub.add_parser('build', help='export static HTML')
    build.add_argument('--out', default='dist')
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    root = Path.cwd()
    try:
        if args.command == 'new':
            create_project(root / args.name)
            print(f'Created {args.name}/\n\n  cd {args.name}\n  fronty dev\n')
        elif args.command == 'build':
            files = load_project(root).build(root / args.out)
            print(f'Exported {len(files)} pages to {args.out}/')
        elif args.command == 'dev' and not is_child():
            run_with_reloader(root)  # the watcher never imports user code, so a typo can't kill it
        else:
            app = load_project(root)
            app.run(args.host, args.port, dev=args.command == 'dev', workers=getattr(args, 'workers', 32))
    except (ProjectError, BuildError) as exc:
        print(f'fronty: error: {exc}', file=sys.stderr)
        return 1
    return 0
