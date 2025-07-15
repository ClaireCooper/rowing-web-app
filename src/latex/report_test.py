from .report import Report


def test_focus_names(report: Report):
    expected_focus_names = ["2.42m--61.8m"]
    assert expected_focus_names == report.focus_names()
