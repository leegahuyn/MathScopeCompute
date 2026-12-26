"""Exercise download failures without contacting the distribution servers."""
import hashlib
import subprocess

import pytest

from tools import prepare_pari as pari


@pytest.fixture
def source(monkeypatch):
    data = b"pinned archive"
    monkeypatch.setattr(pari, "SIZE", len(data))
    monkeypatch.setattr(pari, "SHA256", hashlib.sha256(data).hexdigest())
    monkeypatch.setattr(pari.time, "sleep", lambda _: None)
    return data


def test_timeout_then_snapshot_then_offline_cache(tmp_path, monkeypatch, source):
    calls = []

    def fetch(url, path):
        calls.append(url)
        assert not path.exists()
        if url == pari.PINS["SOURCE_URL"]:
            path.write_bytes(source[:3])
            raise subprocess.TimeoutExpired("curl", 40)
        path.write_bytes(source)

    monkeypatch.setattr(pari, "download", fetch)
    archive = pari.prepare(tmp_path)
    assert archive.read_bytes() == source
    assert pari.prepare(tmp_path) == archive
    assert calls == [pari.PINS["SOURCE_URL"], pari.SNAPSHOT]
    assert list(archive.parent.iterdir()) == [archive]


def test_bad_cache_and_two_bad_downloads_then_recovery(tmp_path, monkeypatch, source):
    corrupt = b"x" * len(source)
    cache = tmp_path / "mathscope-pari"
    cache.mkdir()
    (cache / f"{pari.SHA256}.tar.gz").write_bytes(corrupt)
    attempts = iter([source[:-1], corrupt, source])
    monkeypatch.setattr(pari, "download", lambda _, path: path.write_bytes(next(attempts)))
    assert pari.prepare(tmp_path).read_bytes() == source


def test_no_verified_source_fails_without_publishing(tmp_path, monkeypatch, source):
    calls = []

    def fetch(url, path):
        calls.append(url)
        path.write_bytes(source + b"extra")

    monkeypatch.setattr(pari, "download", fetch)
    with pytest.raises(RuntimeError, match="SHA-256"):
        pari.prepare(tmp_path)
    assert calls == list(pari.SOURCES) * 2
    assert list((tmp_path / "mathscope-pari").iterdir()) == []
