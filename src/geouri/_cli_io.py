"""Terminal output and bounded line reads for the command-line interface."""

from __future__ import annotations

import argparse
import errno
import io
import os
import stat
import sys
from collections.abc import Iterator
from typing import NoReturn, Protocol, TextIO, cast

from ._grammar import URI_LIMIT


class _Writer(Protocol):
    def write(self, text: str, /) -> object: ...


class ClosedReader(Exception):
    pass


class TerminalError(Exception):
    pass


def output(stream: TextIO | None, text: str) -> None:
    if stream is None:
        raise TerminalError("cannot write to stdout")
    try:
        stream.write(text)
        stream.flush()
    except (OSError, ValueError) as error:
        fd = None
        try:
            fd = stream.fileno()
            pipe = stat.S_ISFIFO(os.fstat(fd).st_mode)
        except (OSError, ValueError, AttributeError):
            pipe = False
        closed = isinstance(error, BrokenPipeError) or (
            os.name == "nt" and isinstance(error, OSError) and error.errno == errno.EINVAL and pipe
        )
        if stream is sys.__stdout__ and fd == 1:
            # At shutdown Python would otherwise retry the same buffered write.
            with open(os.devnull, "wb") as sink:
                os.dup2(sink.fileno(), fd)
        if closed:
            raise ClosedReader from error
        if stream is sys.__stdout__:
            raise TerminalError("cannot write to stdout") from error
        raise


def diagnostic(stream: TextIO | None, text: str) -> None:
    if stream is None:
        return
    try:
        stream.write(text)
        stream.flush()
    except (OSError, ValueError):
        if not isinstance(stream, io.TextIOWrapper) or stream is not sys.__stderr__:
            raise
        # Do not retry an undeliverable process diagnostic during interpreter shutdown.
        try:
            if stream.fileno() == 2:
                with open(os.devnull, "wb") as sink:
                    os.dup2(sink.fileno(), 2)
        except (OSError, ValueError):
            pass


class Parser(argparse.ArgumentParser):
    def _print_message(self, message: str, file: _Writer | None = None) -> None:
        if message:
            if file is sys.stdout:
                output(cast("TextIO | None", file), message)
            else:
                (sys.stderr if file is None else file).write(message)

    def error(self, message: str) -> NoReturn:
        if sys.stderr is not None:
            diagnostic(sys.stderr, self.format_usage() + "geouri: invalid arguments; see --help\n")
        raise SystemExit(2)


def lines(stream: TextIO | None) -> Iterator[str]:
    if stream is None:
        raise TerminalError("cannot read from stdin")
    try:
        if isinstance(stream, io.TextIOWrapper) and stream is sys.__stdin__:
            stream.reconfigure(encoding="utf-8", errors="strict")
        while piece := stream.readline(URI_LIMIT + 2):
            text = piece.removesuffix("\n").removesuffix("\r")
            if len(text) > URI_LIMIT:
                while not piece.endswith("\n"):
                    piece = stream.readline(URI_LIMIT + 2)
                    if not piece:
                        break
                yield " " * (URI_LIMIT + 1)
            elif text:
                yield text
    except (OSError, ValueError) as error:
        if stream is sys.__stdin__:
            raise TerminalError("cannot read from stdin") from error
        raise
