#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator, TextIO
from pathlib import Path
import os
import re
import gzip
import bz2
import argparse
import argcomplete
from textwrap import dedent
from io import StringIO


def iter_path(top: Path, path_pat: str) -> Iterator[Path]:
    for dirpath, dirnames, filenames in os.walk(top):
        for name in filenames:
            if re.search(path_pat, name):
                yield Path(os.path.join(dirpath, name))


def iter_open(paths: Iterator[Path]) -> Iterator[TextIO]:
    for path in paths:
        if path.suffix == ".gz":
            f = gzip.open(path, "rt")
        elif path.suffix == ".bz2":
            f = bz2.open(path, "rt")
        else:
            f = open(path, "rt")
        with f:
            yield f


def iter_line(files: Iterator[TextIO]) -> Iterator[str]:
    for file in files:
        yield from file


def iter_pat(lines: Iterator[str], pat: str) -> Iterator[str]:
    for line in lines:
        if re.search(pat, line):
            yield line


parser = argparse.ArgumentParser(
    description="datapipe", formatter_class=argparse.ArgumentDefaultsHelpFormatter
)
parser.add_argument("--top-dir", default="www", help="Top dir")
parser.add_argument("--path-pat", default=".*", help="Regex pattern for path")
parser.add_argument("--line-pat", default=".*", help="Regex pattern for line")

argcomplete.autocomplete(parser)


def datapipe(args: argparse.Namespace) -> Iterator[str]:
    yield from iter_pat(
        iter_line(
            iter_open(
                iter_path(
                    args.top_dir,
                    args.path_pat,
                ),
            ),
        ),
        args.line_pat,
    )


def test_datapipe_count_bytes():
    args = parser.parse_args([])

    def cnt(line):
        try:
            return float(line.rsplit(None, 1)[1])
        except ValueError:
            return 0

    total = sum(cnt(line) for line in datapipe(args))
    assert total == 1615192810.0


def test_datapipe_count_bytes_IEH():
    args = parser.parse_args(["--line-pat", "IEH", "--path-pat", "IEH"])

    # >>> ss.rsplit(None, 1)[1]
    # '133'
    def cnt(line):
        try:
            return float(line.rsplit(None, 1)[1])
        except ValueError:
            return 0

    total = sum(cnt(line) for line in datapipe(args))
    assert total == 99542.0


def test_datapipe_IEH(capsys):
    args = parser.parse_args(["--line-pat", "IEH", "--path-pat", "IEH"])
    for line in datapipe(args):
        print(line, end="")
    assert capsys.readouterr().out == dedent(
        """\
86.132.71.214 - - [24/Feb/2008:00:37:55 -0600] "IEHGET /images/NerdRanchEurope.jpg HTTP/1.1" 200 99542
122.117.168.219 - - [24/Feb/2008:02:15:11 -0600] "IEHGET /ply/example.html HTTP/1.1" 304 -
122.117.168.219 - - [24/Feb/2008:02:22:06 -0600] "GET /ply/ IEHHTTP/1.1" 304 -
"""
    )


def test_datapipe_total(capsys):
    args = parser.parse_args([])
    for line in iter_pat(
        iter_line(
            iter_open(
                iter_path(
                    args.top_dir,
                    args.path_pat,
                ),
            ),
        ),
        args.line_pat,
    ):
        print(line, end="")

    def count_lines(buf):
        return sum(1 for _ in StringIO(buf).readlines())

    assert count_lines(capsys.readouterr().out) == 51086


if __name__ == "__main__":
    # argcomplete.autocomplete(parser)
    args = parser.parse_args()
    for line in iter_pat(
        iter_line(
            iter_open(
                iter_path(
                    args.top_dir,
                    args.path_pat,
                ),
            ),
        ),
        args.line_pat,
    ):
        print(line, end="")
