import textwrap

from .table import Table, TableRow


def test_empty_table_to_tex(empty_table: Table):
    tex = empty_table.to_tex()
    expected = textwrap.dedent(r"""
    \begin{tabular}{@{} r c c @{}}
    \toprule
    \textbf{Full piece} & \textbf{file1} & \textbf{file2} \\
    \midrule
    \midrule
    \textbf{5th 500m} \\
    \midrule
    \bottomrule
    \end{tabular}
    """)
    assert expected.strip() == tex.strip()


def test_empty_table_row_to_tex():
    row = TableRow(name="500m split (m:ss)", values=[])
    expected = r"500m split (m:ss) \\"
    assert expected == row.to_tex().strip()


def test_single_column_table_row_to_tex():
    row = TableRow(name="500m split (m:ss)", values=["1:24.3"])
    expected = r"500m split (m:ss) & 1:24.3 \\"
    assert expected == row.to_tex().strip()


def test_multiple_columns_table_row_to_tex():
    row = TableRow(name="500m split (m:ss)", values=["1:24.3", "1:26.4", "1:13.0"])
    expected = r"500m split (m:ss) & 1:24.3 & 1:26.4 & 1:13.0 \\"
    assert expected == row.to_tex().strip()


def test_add_full_piece_row(empty_table: Table):
    table = empty_table
    expected_table = Table(
        filenames=["file1", "file2"],
        focus_name="5th 500m",
        full_piece_rows=[
            TableRow("Distance (m)", ["200", "3000"]),
            TableRow("Duration (s)", ["300", "500.6"]),
        ],
    )
    table.add_full_piece_row("Distance (m)", ["200", "3000"])
    table.add_full_piece_row("Duration (s)", ["300", "500.6"])
    assert expected_table == table


def test_add_focus_row(empty_table: Table):
    table = empty_table
    expected_table = Table(
        filenames=["file1", "file2"],
        focus_name="5th 500m",
        focus_rows=[
            TableRow("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"]),
            TableRow("Split (m:ss)", ["2:15.6", "2:10.5"]),
        ],
    )
    table.add_focus_row("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])
    table.add_focus_row("Split (m:ss)", ["2:15.6", "2:10.5"])
    assert expected_table == table


def test_add_full_piece_and_focus_row(empty_table: Table):
    table = empty_table
    expected_table = Table(
        filenames=["file1", "file2"],
        focus_name="5th 500m",
        full_piece_rows=[TableRow("Distance (m)", ["200", "3000"])],
        focus_rows=[TableRow("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])],
    )
    table.add_focus_row("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])
    table.add_full_piece_row("Distance (m)", ["200", "3000"])
    assert expected_table == table
