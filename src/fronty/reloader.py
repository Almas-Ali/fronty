"""Dev auto-reload: run the app in a child process and restart it whenever a source file changes."""

from __future__ import annotations

import contextlib
import logging
import os
import subprocess
import sys
import time
from pathlib import Path

logger = logging.getLogger('fronty')

CHILD_ENV = 'FRONTY_RELOADER_CHILD'
LIVE_RELOAD_PATH = '/_fx/reload'
_SUFFIXES = ('.py', '.css', '.js', '.html', '.md', '.json', '.toml')
_SKIP_DIRS = frozenset({'__pycache__', 'node_modules', 'venv', 'env', 'dist', 'build', 'site-packages', 'htmlcov'})


def is_child() -> bool:
    return os.environ.get(CHILD_ENV) == '1'


def snapshot(root: Path) -> dict[str, float]:
    """Modification times of watched files under ``root`` (hidden and tool folders skipped)."""
    mtimes: dict[str, float] = {}
    for folder, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in _SKIP_DIRS]
        for name in files:
            if name.endswith(_SUFFIXES):
                path = os.path.join(folder, name)
                with contextlib.suppress(OSError):  # deleted between listing and stat
                    mtimes[path] = os.stat(path).st_mtime
    return mtimes


def run_with_reloader(root: Path | None = None, interval: float = 0.5) -> None:  # pragma: no cover - process loop
    root = root or Path.cwd()
    command = [sys.executable, *sys.orig_argv[1:]]
    env = {**os.environ, CHILD_ENV: '1'}
    while True:
        before = snapshot(root)
        child = subprocess.Popen(command, env=env)
        try:
            while snapshot(root) == before:
                time.sleep(interval)
        except KeyboardInterrupt:
            _stop(child)
            return
        logger.info('  Change detected, reloading...')
        _stop(child)


def _stop(child: subprocess.Popen[bytes]) -> None:  # pragma: no cover
    child.terminate()
    try:
        child.wait(timeout=5)
    except subprocess.TimeoutExpired:
        child.kill()
        child.wait()
