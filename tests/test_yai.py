"""Tests for yai's file tools and transport error handling (stdlib + pytest)."""
import importlib.machinery
import importlib.util
import os
import socket
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def yai():
    loader = importlib.machinery.SourceFileLoader("yai_mod", str(ROOT / "yai"))
    spec = importlib.util.spec_from_loader("yai_mod", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


def test_write_creates_parent_dirs(yai, tmp_path):
    target = tmp_path / "a" / "b" / "f.txt"
    yai.tool_write_file(str(target), "hello")
    assert target.read_text(encoding="utf-8") == "hello"


def test_edit_exact_single_match(yai, tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("one\ntwo\nthree\n", encoding="utf-8")
    msg = yai.tool_edit_file(str(f), "two", "2")
    assert "replaced 1 occurrence" in msg
    assert f.read_text(encoding="utf-8") == "one\n2\nthree\n"


def test_edit_whitespace_tolerant(yai, tmp_path):
    f = tmp_path / "f.py"
    f.write_text("def f():\n    return 1\n", encoding="utf-8")
    # search has no indentation, so the exact-substring path cannot match it
    msg = yai.tool_edit_file(str(f), "def f():\nreturn 1", "def f():\n    return 2")
    assert "whitespace-tolerant" in msg
    assert f.read_text(encoding="utf-8") == "def f():\n    return 2\n"


def test_edit_ambiguous_refuses(yai, tmp_path):
    f = tmp_path / "f.txt"
    f.write_text("x\nx\n", encoding="utf-8")
    assert yai.tool_edit_file(str(f), "x", "y").startswith("error:")
    assert f.read_text(encoding="utf-8") == "x\nx\n"


def test_failed_write_keeps_original_and_leaves_no_temp(yai, tmp_path, monkeypatch):
    f = tmp_path / "keep.txt"
    f.write_text("precious", encoding="utf-8")

    def boom(*a, **k):
        raise OSError("disk full")

    monkeypatch.setattr(yai.os, "replace", boom)
    with pytest.raises(OSError):
        yai.tool_write_file(str(f), "new content")
    assert f.read_text(encoding="utf-8") == "precious"
    assert [p.name for p in tmp_path.iterdir()] == ["keep.txt"]


def test_atomic_write_preserves_mode(yai, tmp_path):
    f = tmp_path / "run.sh"
    f.write_text("#!/bin/sh\n", encoding="utf-8")
    os.chmod(f, 0o755)
    yai.tool_write_file(str(f), "#!/bin/sh\necho hi\n")
    assert os.stat(f).st_mode & 0o777 == 0o755


def test_stream_chat_survives_socket_timeout(yai, monkeypatch):
    def timeout(*a, **k):
        raise socket.timeout("read timed out")
    monkeypatch.setattr(yai, "chat_once", timeout)
    assert yai.stream_chat({}, []) == ""


def test_agent_turn_survives_bad_json(yai, monkeypatch):
    def bad(*a, **k):
        raise ValueError("Expecting value")
    monkeypatch.setattr(yai, "chat_once", bad)
    assert yai.agent_turn({"max_history": 24}, []) == ""
