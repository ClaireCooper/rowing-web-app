import os.path
import re

from matplotlib.figure import Figure

from .graphic import Graphic


def test_graphic_to_tex(figure: Figure):
    graphic = Graphic(figure)
    tex = graphic.to_tex()
    expected_tex_pattern = r"^\\includegraphics\[width=\\textwidth,height=15cm\]{(.*\.pdf)}$"
    match = re.match(expected_tex_pattern, tex.strip())
    assert match is not None
    filename = match.group(1)
    assert os.path.exists(filename)
    assert os.path.isfile(filename)
    assert os.path.getsize(filename) > 0
