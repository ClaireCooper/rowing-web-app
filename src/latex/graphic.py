from dataclasses import dataclass
import tempfile
from typing import ClassVar

from matplotlib.figure import Figure


@dataclass
class Graphic:
    figure: Figure

    TEMPLATE: ClassVar[str] = r"\includegraphics[width=\textwidth,height=15cm]{{{filepath}}}"

    def to_tex(self) -> str:
        """Create a LaTeX string for including the figure as a pdf."""
        _, filepath = tempfile.mkstemp(suffix=".pdf")
        self.figure.savefig(filepath)
        return self.TEMPLATE.format(filepath=filepath)
