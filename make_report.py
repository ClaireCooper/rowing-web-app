import argparse
import webbrowser

from debug import dbg

from backend import make_report
from backend.piece_input import PieceInput


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.register("type", "piece input", PieceInput.from_str)
    parser.add_argument("pieces", nargs="+", type="piece input", metavar="PIECES")
    parser.add_argument("--display", action="store_true")
    return parser.parse_args()


def main(args: argparse.Namespace) -> None:
    piece_inputs: list[PieceInput] = args.pieces
    display: bool = args.display
    report_filename = make_report(piece_inputs)
    dbg([report_filename, *range(100)])
    print(repr(report_filename))
    if display:
        webbrowser.open(report_filename)


if __name__ == "__main__":
    args = parse_args()
    main(args)
