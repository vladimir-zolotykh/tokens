from typing import Iterator
from textwrap import dedent
from io import StringIO
import argparse
from datapipe.datapipe import parser, iter_pat, iter_line, iter_open, iter_path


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


def _cnt(line):
    try:
        return float(line.rsplit(None, 1)[1])
    except ValueError:
        return 0


def test_datapipe_count_bytes():
    args = parser.parse_args([])
    total = sum(_cnt(line) for line in datapipe(args))
    assert total == 1615192810.0


def test_datapipe_count_bytes_IEH():
    args = parser.parse_args(["--line-pat", "IEH", "--path-pat", "IEH"])
    total = sum(_cnt(line) for line in datapipe(args))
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
