import re
from typing import TypeAlias

Latex: TypeAlias = str
LatexTemplate: TypeAlias = str

FONT_SIZE: int = 12


def escape_special_characters(text: str) -> Latex:
    """Escape special LaTeX characters in `text`.
    Copied from https://stackoverflow.com/a/25875504"""
    conv = {
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\^{}",
        "\\": r"\textbackslash{}",
        "<": r"\textless{}",
        ">": r"\textgreater{}",
    }
    regex = re.compile(
        "|".join(re.escape(str(key)) for key in sorted(conv.keys(), key=lambda item: -len(item)))
    )
    return regex.sub(lambda match: conv[match.group()] + r"\allowbreak{}", text)


def bold(text: Latex) -> Latex:
    """Make LaTeX bold."""
    return rf"\textbf{{{text}}}"


def bold_list(values: list[Latex]) -> list[Latex]:
    """Make each item in list of LaTeX bold."""
    return [bold(value) for value in values]
