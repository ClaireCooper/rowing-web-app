from . import config
from .latex.report import Report
from .piece_input import PieceInput
from .report_info import ReportInfo


def make_report(piece_inputs: list[PieceInput]) -> str:
    """Generate PDF report by processing piece inputs.
    Returns the filepath of the generated PDF."""
    report_infos = [ReportInfo.load_piece_input(piece_input) for piece_input in piece_inputs]
    report = Report(report_infos)
    report_filename = report.generate_pdf()
    return report_filename


__all__ = ["make_report", "PieceInput", "config"]
