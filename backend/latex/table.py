import dataclasses
from dataclasses import dataclass, field
import re
import textwrap
from typing import ClassVar

from .utils import Latex, LatexTemplate, bold, bold_list


@dataclass
class TableRow:
    name: Latex
    values: list[Latex]

    def to_tex(self, *, replace_nan: bool = True) -> Latex:
        values = self.values
        if replace_nan:
            values = [re.sub("nan", "???", value, flags=re.IGNORECASE) for value in values]
        return " & ".join([self.name] + values) + r" \\"


@dataclass
class Table:
    names: list[Latex]
    focus_names: list[Latex]
    _: dataclasses.KW_ONLY
    full_piece_rows: list[TableRow] = field(default_factory=list)
    focus_rows: list[TableRow] = field(default_factory=list)

    TEMPLATE: ClassVar[LatexTemplate] = textwrap.dedent(r"""
        \begin{{tabular}}{{@{{}} r P{{0.25\linewidth}} P{{0.25\linewidth}} @{{}}}}
        \toprule
        {names_row}
        \midrule
        {full_piece_rows}
        \midrule
        {focus_names_row}
        \midrule
        {focus_rows}
        \bottomrule
        \end{{tabular}}
    """)

    def to_tex(self) -> Latex:
        """Create a LaTeX string for the table."""
        names_row = TableRow(bold("Full piece"), bold_list(self.names)).to_tex()
        full_piece_rows = "\n".join(row.to_tex() for row in self.full_piece_rows)
        focus_rows = "\n".join(row.to_tex() for row in self.focus_rows)
        focus_names_row = TableRow(bold("Focus"), bold_list(self.focus_names)).to_tex()
        return self.TEMPLATE.format(
            names_row=names_row,
            full_piece_rows=full_piece_rows,
            focus_names_row=focus_names_row,
            focus_rows=focus_rows,
        ).strip()

    def add_full_piece_row(self, row_name: Latex, values: list[Latex]) -> None:
        """Add a row to the full piece section of the table."""
        self.full_piece_rows.append(TableRow(row_name, values))

    def add_focus_row(self, row_name: Latex, values: list[Latex]) -> None:
        """Add a row to the focus section of the table."""
        self.focus_rows.append(TableRow(row_name, values))
