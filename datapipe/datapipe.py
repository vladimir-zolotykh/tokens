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
