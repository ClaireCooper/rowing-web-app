import textwrap

from .table import Table, TableRow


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


def test_table_row_to_tex_replaces_nan_with_question_mark():
    row = TableRow(name="500m split (m:ss)", values=["1:24.3", "NaN", "nan", "Man"])
    expected = r"500m split (m:ss) & 1:24.3 & ??? & ??? & Man \\"
    assert expected == row.to_tex().strip()


def test_add_full_piece_rows(empty_table: Table):
    table = empty_table
    expected_table = Table(
        names=["file1", "file2"],
        focus_names=["5th 500m", "5th 500m"],
        full_piece_rows=[
            TableRow("Distance (m)", ["200", "3000"]),
            TableRow("Duration (s)", ["300", "500.6"]),
        ],
    )
    table.add_full_piece_row("Distance (m)", ["200", "3000"])
    table.add_full_piece_row("Duration (s)", ["300", "500.6"])
    assert expected_table == table


def test_add_focus_rows(empty_table: Table):
    table = empty_table
    expected_table = Table(
        names=["file1", "file2"],
        focus_names=["5th 500m", "5th 500m"],
        focus_rows=[
            TableRow("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"]),
            TableRow("Split (m:ss)", ["2:15.6", "2:10.5"]),
        ],
    )
    table.add_focus_row("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])
    table.add_focus_row("Split (m:ss)", ["2:15.6", "2:10.5"])
    assert expected_table == table


def test_add_full_piece_and_focus_rows(empty_table: Table):
    table = empty_table
    expected_table = Table(
        names=["file1", "file2"],
        focus_names=["5th 500m", "5th 500m"],
        full_piece_rows=[TableRow("Distance (m)", ["200", "3000"])],
        focus_rows=[TableRow("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])],
    )
    table.add_focus_row("Drive time crew range (s)", ["0.87-0.99", "0.84-0.92"])
    table.add_full_piece_row("Distance (m)", ["200", "3000"])
    assert expected_table == table


def test_empty_table_to_tex(empty_table: Table):
    tex = empty_table.to_tex()
    expected = textwrap.dedent(r"""
        \begin{tabular}{@{} r P{0.25\linewidth} P{0.25\linewidth} @{}}
        \toprule
        \textbf{Full piece} & \textbf{file1} & \textbf{file2} \\
        \midrule

        \midrule
        \textbf{Focus} & \textbf{5th 500m} & \textbf{5th 500m} \\
        \midrule

        \bottomrule
        \end{tabular}
    """)
    assert expected.strip() == tex


def test_piece_only_table_to_tex(piece_only_table: Table):
    tex = piece_only_table.to_tex()
    expected = textwrap.dedent(r"""
        \begin{tabular}{@{} r P{0.25\linewidth} P{0.25\linewidth} @{}}
        \toprule
        \textbf{Full piece} & \textbf{file1} & \textbf{file2} \\
        \midrule
        Distance (m) & 200 & 3000 \\
        Duration (s) & 300 & 500.6 \\
        \midrule
        \textbf{Focus} & \textbf{5th 500m} & \textbf{5th 500m} \\
        \midrule

        \bottomrule
        \end{tabular}
    """)
    assert expected.strip() == tex


def test_focus_only_table_to_tex(focus_only_table: Table):
    tex = focus_only_table.to_tex()
    expected = textwrap.dedent(r"""
        \begin{tabular}{@{} r P{0.25\linewidth} P{0.25\linewidth} @{}}
        \toprule
        \textbf{Full piece} & \textbf{file1} & \textbf{file2} \\
        \midrule

        \midrule
        \textbf{Focus} & \textbf{5th 500m} & \textbf{5th 500m} \\
        \midrule
        Drive time crew range (s) & 0.87-0.99 & 0.84-0.92 \\
        Split (m:ss) & 2:15.6 & 2:10.5 \\
        \bottomrule
        \end{tabular}
    """)
    assert expected.strip() == tex


def test_piece_and_focus_table_to_tex(piece_and_focus_table: Table):
    tex = piece_and_focus_table.to_tex()
    expected = textwrap.dedent(r"""
        \begin{tabular}{@{} r P{0.25\linewidth} P{0.25\linewidth} @{}}
        \toprule
        \textbf{Full piece} & \textbf{file1} & \textbf{file2} \\
        \midrule
        Distance (m) & 200 & 3000 \\
        \midrule
        \textbf{Focus} & \textbf{5th 500m} & \textbf{5th 500m} \\
        \midrule
        Drive time crew range (s) & 0.87-0.99 & 0.84-0.92 \\
        \bottomrule
        \end{tabular}
    """)
    assert expected.strip() == tex
