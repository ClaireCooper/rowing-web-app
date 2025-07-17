import pytest

from .piece_input import PieceInput


@pytest.mark.parametrize(
    "string, expected",
    [
        (
            "file name.xlsx:100-500",
            PieceInput(
                name="file name",
                filename="file name.xlsx",
                start_distance=100.0,
                end_distance=500.0,
            ),
        ),
        (
            "filena:me.xlsx:0.5-80.4",
            PieceInput(
                name="filena:me", filename="filena:me.xlsx", start_distance=0.5, end_distance=80.4
            ),
        ),
        (
            "directory/file-name.xlsx:1500-2000",
            PieceInput(
                filename="directory/file-name.xlsx",
                name="file-name",
                start_distance=1500.0,
                end_distance=2000.0,
            ),
        ),
    ],
)
def test_piece_input_from_string(string: str, expected: PieceInput):
    piece_input = PieceInput.from_str(string)

    assert expected == piece_input
