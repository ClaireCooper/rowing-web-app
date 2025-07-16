import pytest

from .utils import escape_special_characters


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
def test_escape_special_characters(text: str, escaped: str):
    assert escaped == escape_special_characters(text)
