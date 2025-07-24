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
        id=extended_test_path,
        name="test_extended",
        start_distance=start_distance,
        end_distance=end_distance,
        input_type="file",
    )
    report_info = ReportInfo.load_piece_input(piece_input)

    ReportInfo.assert_equal(expected_report_info, report_info)


def test_load_xlsx_with_name(
    extended_test_path: str,
    report_info: ReportInfo,
):
    expected_report_info = report_info
    expected_report_info.name = "Bob"
    expected_report_info.focus_stroke.name = expected_report_info.focus_stroke.name.replace(
        "test_extended", "Bob"
    )

    start_distance = 2.42
    end_distance = 61.80

    piece_input = PieceInput(
        id=extended_test_path,
        name="Bob",
        start_distance=start_distance,
        end_distance=end_distance,
        input_type="file",
    )
    report_info = ReportInfo.load_piece_input(piece_input)

    ReportInfo.assert_equal(expected_report_info, report_info)
