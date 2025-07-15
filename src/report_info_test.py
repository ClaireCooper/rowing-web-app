from .avg_stroke import AvgStroke
from .piece_stats import PieceStats
from .report_info import ReportInfo


def test_load_xlsx(
    piece_stats: PieceStats,
    avg_stroke: AvgStroke,
    extended_piece_stats: PieceStats,
    extended_test_path: str,
    report_info: ReportInfo,
):
    expected_report_info = report_info

    start_distance = 2.42
    end_distance = 61.80
    report_info = ReportInfo.load_xlsx(
        filename=extended_test_path, start_distance=start_distance, end_distance=end_distance
    )

    ReportInfo.assert_equal(expected_report_info, report_info)
