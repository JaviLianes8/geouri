"""Command line: print the canonical form of each geo: URI, exit 1 if any is invalid."""

from __future__ import annotations

import argparse
import contextlib
import json
import sys
from collections.abc import Iterable, Sequence
from decimal import Decimal
from typing import Any, TextIO

from . import __version__
from ._android import AndroidGeo, parse_android
from ._cli_io import ClosedReader, Parser, TerminalError, diagnostic, lines, output
from ._errors import GeoURIError
from ._grammar import plain
from ._model import GeoURI
from ._parse import parse


def _parser() -> argparse.ArgumentParser:
    parser = Parser(
        prog="geouri",
        description="Validate geo: URIs (RFC 5870) and print their canonical form. "
        "Reads one URI per line from standard input when none are given. "
        "Exit 1 for invalid records or stream errors; exit 2 for invalid arguments.",
    )
    parser.add_argument("--version", action="version", version=f"geouri {__version__}")
    parser.add_argument("uris", nargs="*", metavar="URI")
    parser.add_argument("--json", action="store_true", help="print one JSON object per URI")
    parser.add_argument(
        "--android", action="store_true", help="read the Android map intent form (prints JSON)"
    )
    return parser


def main(
    argv: Sequence[str] | None = None,
    stdin: TextIO | None = None,
    stdout: TextIO | None = None,
    stderr: TextIO | None = None,
) -> int:
    """Run the command line and return its exit status (0 ok, 1 invalid, 2 usage)."""
    try:
        return _run(argv, stdin, stdout, stderr)
    except ClosedReader:
        return 1
    except TerminalError as error:
        err = sys.stderr if stderr is None else stderr
        if err is not None:
            diagnostic(err, f"geouri: {error}\n")
        return 1


def _run(
    argv: Sequence[str] | None, stdin: TextIO | None, stdout: TextIO | None, stderr: TextIO | None
) -> int:
    out = sys.stdout if stdout is None else stdout
    err = sys.stderr if stderr is None else stderr
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            args = _parser().parse_intermixed_args(argv)
    except SystemExit as stop:
        return int(stop.code or 0)
    uris: Iterable[str] = args.uris or lines(sys.stdin if stdin is None else stdin)
    status = 0
    for uri in uris:
        try:
            if args.android:
                line = _json(_android(parse_android(uri)))
            else:
                parsed = parse(uri)
                line = _json(_fields(parsed)) if args.json else str(parsed)
        except GeoURIError as error:
            if err is not None:
                diagnostic(err, f"invalid ({error.reason})\n")
            status = 1
            continue
        output(out, line + "\n")
    return status


def _fields(uri: GeoURI) -> dict[str, Any]:
    lat, lon, alt, unc = uri._exact
    return {
        "uri": str(uri),
        "lat": lat,
        "lon": lon,
        "alt": alt,
        "uncertainty": unc,
        "crs": uri.crs,
        "params": dict(uri.params),
    }


def _android(geo: AndroidGeo) -> dict[str, Any]:
    return {
        "point": _fields(geo.point),
        "zoom": geo.zoom,
        "query": geo.query,
        "pin": None if geo.pin is None else _fields(geo.pin),
        "label": geo.label,
        "extras": dict(geo.extras),
    }


def _json(value: Any) -> str:
    """JSON with numbers written as their exact decimal text, never rounded or infinite."""
    if isinstance(value, Decimal):
        return plain(value)
    if isinstance(value, dict):
        items = (f"{json.dumps(k, ensure_ascii=True)}: {_json(v)}" for k, v in value.items())
        return "{" + ", ".join(items) + "}"
    return json.dumps(value, ensure_ascii=True)
