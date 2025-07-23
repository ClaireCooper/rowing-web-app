from dataclasses import dataclass
import os
import tempfile
import textwrap
from typing import ClassVar, Self

import matplotlib
from matplotlib.figure import Figure
import matplotlib.testing
import matplotlib.testing.compare

from ..config import logger
from .utils import Latex, LatexTemplate


@dataclass
class Graphic:
    figure: Figure

    TEMPLATE: ClassVar[LatexTemplate] = textwrap.dedent(r"""
        \begin{{center}}
        \includegraphics[height=\dimexpr\textheight-\pagetotal\relax]{{{filepath}}}
        \end{{center}}
    """)

    def to_tex(self) -> Latex:
        """Create a LaTeX string for including the figure as a pdf."""
        _, filepath = tempfile.mkstemp(suffix=".pdf")
        self.figure.savefig(filepath, bbox_inches="tight")
        logger.debug(f"Saved figure to {filepath}.")
        return self.TEMPLATE.format(filepath=filepath).strip()

    @classmethod
    def assert_equal(cls, expected: Self, actual: Self) -> None:
        _, expected_filename = tempfile.mkstemp(suffix=".pdf")
        _, actual_filename = tempfile.mkstemp(suffix=".pdf")
        expected.figure.savefig(expected_filename)
        actual.figure.savefig(actual_filename)

        comparison = matplotlib.testing.compare.compare_images(
            expected_filename, actual_filename, 0.0
        )
        assert comparison is None, comparison

        os.remove(expected_filename)
        os.remove(actual_filename)
