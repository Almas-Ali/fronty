from pathlib import Path

import pytest

from fronty.cli import main
from fronty.reloader import snapshot


def test_new_then_build(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(['new', 'site']) == 0
    assert main(['new', 'site']) == 1  # already exists
    assert 'already exists' in capsys.readouterr().err

    monkeypatch.chdir(tmp_path / 'site')
    assert main(['build']) == 0
    html = (tmp_path / 'site' / 'dist' / 'index.html').read_text(encoding='utf-8')
    assert 'Welcome to site' in html
    assert (tmp_path / 'site' / 'dist' / 'about' / 'index.html').exists()
    assert (tmp_path / 'site' / 'dist' / 'robots.txt').exists()


def test_errors_are_reported_not_raised(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(['build']) == 1
    assert 'no app.py or pages/' in capsys.readouterr().err
    (tmp_path / 'app.py').write_text('app = 1')
    assert main(['build']) == 1
    assert 'must define `app = App(...)`' in capsys.readouterr().err


def test_version(capsys):
    with pytest.raises(SystemExit):
        main(['--version'])
    assert capsys.readouterr().out.startswith('fronty ')


def test_reloader_snapshot_watches_sources_only(tmp_path):
    (tmp_path / 'a.py').write_text('x')
    (tmp_path / '.venv').mkdir()
    (tmp_path / '.venv' / 'b.py').write_text('x')
    (tmp_path / 'image.png').write_bytes(b'')
    assert [Path(p).name for p in snapshot(tmp_path)] == ['a.py']
