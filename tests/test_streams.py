"""Subprocess exit status and diagnostics across standard stream boundaries."""

from __future__ import annotations

import io
import os
import subprocess
import sys
from pathlib import Path

import pytest

import geouri
from geouri._cli import main

PACKAGE_ROOT = str(Path(geouri.__file__).resolve().parents[1])


@pytest.mark.parametrize("args", [["geo:1,2"], ["--json", "geo:1,2"], ["--help"], ["--version"]])
@pytest.mark.parametrize("immediate", [False, True])
def test_reader_closes_before_stdout(args: list[str], immediate: bool) -> None:
    r, w = os.pipe()
    os.close(r)
    try:
        proc = subprocess.run(
            [sys.executable, *(["-u"] if immediate else []), "-m", "geouri", *args],
            stdout=w,
            stderr=subprocess.PIPE,
            timeout=20,
            env={**os.environ, "PYTHONPATH": PACKAGE_ROOT},
        )
    finally:
        os.close(w)
    assert (proc.returncode, proc.stderr) == (1, b"")


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="requires POSIX /dev/full")
@pytest.mark.parametrize("args", [["geo:1,2"], ["--help"], ["--version"]])
def test_full_device_reports_error_once(args: list[str]) -> None:
    with open("/dev/full", "wb") as stream:
        result = subprocess.run(
            [sys.executable, "-m", "geouri", *args],
            stdout=stream,
            stderr=subprocess.PIPE,
            env={**os.environ, "PYTHONPATH": PACKAGE_ROOT},
            timeout=20,
        )
    assert result.returncode == 1
    assert result.stderr.splitlines() == [b"geouri: cannot write to stdout"]


def test_interleaved_options_preserve_both_arguments() -> None:
    out, err = io.StringIO(), io.StringIO()
    assert main(["geo:1,2", "--json", "geo:3,4"], stdout=out, stderr=err) == 0
    assert len(out.getvalue().splitlines()) == 2
    assert err.getvalue() == ""


def test_missing_input(monkeypatch: pytest.MonkeyPatch) -> None:
    err = io.StringIO()
    monkeypatch.setattr(sys, "stdin", None)
    assert main([], stderr=err) == 1
    assert err.getvalue() == "geouri: cannot read from stdin\n"


def test_invalid_arguments_without_stderr_do_not_print_usage(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    out = io.StringIO()
    monkeypatch.setattr(sys, "stderr", None)
    assert main(["--not-an-option"], stdout=out) == 2
    assert out.getvalue() == ""


def test_process_stdin_decodes_utf8_despite_a_legacy_default() -> None:
    proc = subprocess.run(
        [sys.executable, "-m", "geouri", "--android"],
        input="geo:0,0?q=caf\u00e9\n".encode(),
        capture_output=True,
        timeout=20,
        env={**os.environ, "PYTHONPATH": PACKAGE_ROOT, "PYTHONIOENCODING": "cp1252"},
    )
    assert proc.returncode == 0, proc.stderr
    assert b'"query": "caf\\u00e9"' in proc.stdout


@pytest.mark.parametrize(("argument", "status"), [("--unknown", 2), ("geo:invalid", 1)])
@pytest.mark.parametrize("immediate", [False, True])
@pytest.mark.parametrize("sink", ["closed pipe", "full device"])
def test_failed_stderr_preserves_the_original_exit_status(
    argument: str, status: int, immediate: bool, sink: str
) -> None:
    if sink == "full device":
        if not Path("/dev/full").exists():
            pytest.skip("requires POSIX /dev/full")
        fd = os.open("/dev/full", os.O_WRONLY)
    else:
        reader, fd = os.pipe()
        os.close(reader)
    try:
        proc = subprocess.run(
            [sys.executable, *(["-u"] if immediate else []), "-m", "geouri", argument],
            stdout=subprocess.PIPE,
            stderr=fd,
            timeout=20,
            env={**os.environ, "PYTHONPATH": PACKAGE_ROOT},
        )
    finally:
        os.close(fd)
    assert (proc.returncode, proc.stdout) == (status, b"")
