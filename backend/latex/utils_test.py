import pytest

from .utils import Latex, bold, bold_list, escape_special_characters


@pytest.mark.parametrize(
    "text, escaped",
    [
        ("test_file", r"test\_\allowbreak{}file"),
        (
            r"a&b%c$d#e{}f~g^h\i<>__",
            r"a\&\allowbreak{}b\%\allowbreak{}c\$\allowbreak{}d\#\allowbreak{}e\{\allowbreak{}\}\allowbreak{}f\textasciitilde{}\allowbreak{}g\^{}\allowbreak{}h\textbackslash{}\allowbreak{}i\textless{}\allowbreak{}\textgreater{}\allowbreak{}\_\allowbreak{}\_\allowbreak{}",
        ),
    ],
)
def test_escape_special_characters(text: str, escaped: Latex):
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
def test_bold(text: Latex, expected: Latex):
    assert bold(text) == expected


@pytest.mark.parametrize(
    "values, expected",
    [
        ([], []),
        (["a"], [r"\textbf{a}"]),
        (
            ["a", r"hello\_\allowbreak{}world"],
            [r"\textbf{a}", r"\textbf{hello\_\allowbreak{}world}"],
        ),
    ],
)
def test_bold_list(values: list[Latex], expected: list[Latex]):
    assert bold_list(values) == expected
