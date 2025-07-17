import argparse
import webbrowser

from backend.latex.report import Report
from backend.piece_input import PieceInput
from backend.report_info import ReportInfo


def make_report(piece_inputs: list[PieceInput]) -> str:
    report_infos = [ReportInfo.load_xlsx(piece_input) for piece_input in piece_inputs]
    print(report_infos)
    report = Report(report_infos)
    report_filename = report.generate_pdf()
    return report_filename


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
    print(repr(report_filename))
    if display:
        webbrowser.open(report_filename)


if __name__ == "__main__":
    args = parse_args()
    main(args)
