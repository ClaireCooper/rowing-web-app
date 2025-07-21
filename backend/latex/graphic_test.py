import os.path
import re
import textwrap

from matplotlib.figure import Figure

from .graphic import Graphic


def test_graphic_to_tex(figure: Figure):
    graphic = Graphic(figure)
    tex = graphic.to_tex()
    expected_tex_pattern = textwrap.dedent(r"""
        ^\\begin{center}
        \\includegraphics\[height=\\dimexpr\\textheight\-\\pagetotal\\relax\]{(.*\.pdf)}
        \\end{center}$
    """).strip()
    print(expected_tex_pattern, tex)
    match = re.match(expected_tex_pattern, tex)
    assert match is not None
    filename = match.group(1)
    assert os.path.exists(filename)
    assert os.path.isfile(filename)
    assert os.path.getsize(filename) > 0
