import dataclasses
from dataclasses import dataclass, field
import textwrap
from typing import ClassVar


@dataclass
class TableRow:
    name: str
    values: list[str]

    def to_tex(self) -> str:
        return " & ".join([self.name] + self.values) + r" \\"


@dataclass
class Table:
    filenames: list[str]
    focus_name: str
    _: dataclasses.KW_ONLY
    full_piece_rows: list[TableRow] = field(default_factory=list)
    focus_rows: list[TableRow] = field(default_factory=list)

    TEMPLATE: ClassVar[str] = textwrap.dedent(r"""
        \begin{{tabular}}{{@{{}} r c c @{{}}}}
        \toprule
        \textbf{{Full piece}} & {formatted_filenames} \\
        \midrule
        {full_piece_rows}
        \midrule
        \textbf{{{focus_name}}} \\
        \midrule
        {focus_rows}
        \bottomrule
        \end{{tabular}}
    """)

    def to_tex(self) -> str:
        """Create a LaTeX string for the table."""
        formatted_filenames = " & ".join([rf"\textbf{{{filename}}}" for filename in self.filenames])
        full_piece_rows = "\n".join(row.to_tex() for row in self.full_piece_rows)
        focus_rows = "\n".join(row.to_tex() for row in self.focus_rows)
        return self.TEMPLATE.format(
            formatted_filenames=formatted_filenames,
            focus_name=self.focus_name,
            full_piece_rows=full_piece_rows,
            focus_rows=focus_rows,
        )

    def add_full_piece_row(self, row_name: str, values: list[str]) -> None:
        """Add a row to the full piece section of the table."""
        self.full_piece_rows.append(TableRow(row_name, values))

    def add_focus_row(self, row_name: str, values: list[str]) -> None:
        """Add a row to the focus section of the table."""
        self.focus_rows.append(TableRow(row_name, values))
