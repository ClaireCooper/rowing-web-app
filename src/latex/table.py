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
    names: list[str]
    focus_names: list[str]
    _: dataclasses.KW_ONLY
    full_piece_rows: list[TableRow] = field(default_factory=list)
    focus_rows: list[TableRow] = field(default_factory=list)

    TEMPLATE: ClassVar[str] = textwrap.dedent(r"""
        \begin{{tabular}}{{@{{}} r c c @{{}}}}
        \toprule
        \textbf{{Full piece}} & {formatted_names} \\
        \midrule
        {full_piece_rows}
        \midrule
        \textbf{{Focus}} & {formatted_focus_names} \\
        \midrule
        {focus_rows}
        \bottomrule
        \end{{tabular}}
    """)

    def to_tex(self) -> str:
        """Create a LaTeX string for the table."""
        formatted_names = " & ".join([rf"\textbf{{{name}}}" for name in self.names])
        full_piece_rows = "\n".join(row.to_tex() for row in self.full_piece_rows)
        focus_rows = "\n".join(row.to_tex() for row in self.focus_rows)
        formatted_focus_names = " & ".join(
            [rf"\textbf{{{focus_name}}}" for focus_name in self.focus_names]
        )
        return self.TEMPLATE.format(
            formatted_names=formatted_names,
            full_piece_rows=full_piece_rows,
            formatted_focus_names=formatted_focus_names,
            focus_rows=focus_rows,
        ).strip()

    def add_full_piece_row(self, row_name: str, values: list[str]) -> None:
        """Add a row to the full piece section of the table."""
        self.full_piece_rows.append(TableRow(row_name, values))

    def add_focus_row(self, row_name: str, values: list[str]) -> None:
        """Add a row to the focus section of the table."""
        self.focus_rows.append(TableRow(row_name, values))
