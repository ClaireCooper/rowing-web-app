from dataclasses import dataclass
import itertools
import textwrap
from typing import Any, ClassVar


@dataclass
class TableRow:
    name: str
    values: list[Any]

    def to_tex(self) -> str:
        columns = [str(column) for column in itertools.chain([self.name], self.values)]
        return " & ".join(columns) + r" \\"


@dataclass
class Table:
    filenames: list[str]
    focus_name: str
    full_piece_rows: list[TableRow]
    focus_rows: list[TableRow]

    TEMPLATE: ClassVar[str] = textwrap.dedent(r"""
        \begin{{tabular}}{{@{{}} r c c @{{}}}}
        \toprule
        \textbf{{Full piece}} & {formatted_filenames} \\
        \midrule
        \midrule
        \textbf{{{focus_name}}} \\
        \midrule
        \bottomrule
        \end{{tabular}}
    """)

    def __init__(self, filenames: list[str], focus_name: str) -> None:
        self.filenames = filenames
        self.focus_name = focus_name
        self.full_piece_rows = []
        self.focus_rows = []

    def to_tex(self) -> str:
        formatted_filenames = " & ".join([rf"\textbf{{{filename}}}" for filename in self.filenames])
        return self.TEMPLATE.format(
            formatted_filenames=formatted_filenames, focus_name=self.focus_name
        )
