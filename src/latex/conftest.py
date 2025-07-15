from matplotlib.figure import Figure
import pytest

from ..avg_stroke import AvgStroke
from ..report_info import ReportInfo
from .report import Report
from .table import Table


@pytest.fixture
def empty_table() -> Table:
    return Table(filenames=["file1", "file2"], focus_names=["5th 500m", "5th 500m"])


@pytest.fixture
def piece_only_table(empty_table: Table) -> Table:
    table = empty_table
    table.add_full_piece_row("Distance (m)", ["200", "3000"])
    table.add_full_piece_row("Duration (s)", ["300", "500.6"])
    return table


@pytest.fixture
def focus_only_table(empty_table: Table) -> Table:
    table = empty_table
    table.add_focus_row("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])
    table.add_focus_row("Split (m:ss)", ["2:15.6", "2:10.5"])
    return table


@pytest.fixture
def piece_and_focus_table(empty_table: Table) -> Table:
    table = empty_table
    table.add_focus_row("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])
    table.add_full_piece_row("Distance (m)", ["200", "3000"])
    return table


@pytest.fixture
def figure(avg_stroke: AvgStroke) -> Figure:
    return AvgStroke.generate_report_figure([avg_stroke])


@pytest.fixture
def report(report_info: ReportInfo) -> Report:
    return Report([report_info])
