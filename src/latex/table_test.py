import textwrap

from .table import Table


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
