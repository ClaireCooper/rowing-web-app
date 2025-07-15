import os.path

from .avg_stroke import AvgStroke
from .piece_stats import PieceStats
from .report_info import ReportInfo


def test_load_xlsx(
    piece_stats: PieceStats,
    avg_stroke: AvgStroke,
    extended_piece_stats: PieceStats,
    extended_test_path: str,
):
    start_distance = 2.42
    end_distance = 61.80
    report_info = ReportInfo.load_xlsx(
        filename=extended_test_path, start_distance=start_distance, end_distance=end_distance
    )

    expected_report_info = ReportInfo(
        full_piece_stats=extended_piece_stats, focus_stats=piece_stats, focus_stroke=avg_stroke
    )
    expected_report_info.focus_stroke.filename = os.path.basename(extended_test_path)

    ReportInfo.assert_equal(expected_report_info, report_info)
