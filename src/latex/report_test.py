from .report import Report


def test_focus_names(report: Report):
    expected_focus_names = ["2.42m--61.8m"]
    assert expected_focus_names == report.focus_names()


def test_names(report: Report):
    expected_names = ["test_extended"]
    assert expected_names == report.names()
