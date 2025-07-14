import textwrap

from .table import Table, TableRow


def test_empty_table_to_tex():
    table = Table(filenames=["file1", "file2"], focus_name="5th 500m")
    tex = table.to_tex()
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
