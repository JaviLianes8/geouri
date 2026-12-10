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
