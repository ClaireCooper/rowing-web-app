import pytest

from .utils import LaTeX, bold, bold_list, escape_special_characters


@pytest.mark.parametrize(
    "text, escaped",
    [
        ("test_file", r"test\_file"),
        (
            r"a&b%c$d#e{}f~g^h\i<>__",
            r"a\&b\%c\$d\#e\{\}f\textasciitilde{}g\^{}h\textbackslash{}i\textless{}\textgreater{}\_\_",
        ),
    ],
)
def test_escape_special_characters(text: str, escaped: LaTeX):
    assert escaped == escape_special_characters(text)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("", r"\textbf{}"),
        ("hi", r"\textbf{hi}"),
        ("hello world", r"\textbf{hello world}"),
        (r"hello\_world", r"\textbf{hello\_world}"),
    ],
)
def test_bold(text: LaTeX, expected: LaTeX):
    assert bold(text) == expected


@pytest.mark.parametrize(
    "values, expected",
    [
        ([], []),
        (["a"], [r"\textbf{a}"]),
        (["a", r"hello\_world"], [r"\textbf{a}", r"\textbf{hello\_world}"]),
    ],
)
def test_bold_list(values: list[LaTeX], expected: list[LaTeX]):
    assert bold_list(values) == expected
