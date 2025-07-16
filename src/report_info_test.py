from .piece_input import PieceInput
from .report_info import ReportInfo


def test_load_xlsx(
    extended_test_path: str,
    report_info: ReportInfo,
):
    expected_report_info = report_info

    start_distance = 2.42
    end_distance = 61.80

    piece_input = PieceInput(
        extended_test_path, start_distance=start_distance, end_distance=end_distance
    )
    report_info = ReportInfo.load_xlsx(piece_input)

    ReportInfo.assert_equal(expected_report_info, report_info)
