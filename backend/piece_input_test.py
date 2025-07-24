import pytest

from .piece_input import PieceInput


@pytest.mark.parametrize(
    "string, expected",
    [
        (
            "file name.xlsx:100-500",
            PieceInput(
                name="file name",
                id="file name.xlsx",
                start_distance=100.0,
                end_distance=500.0,
                input_type="file",
            ),
        ),
        (
            "filena:me.xlsx:0.5-80.4",
            PieceInput(
                name="filena:me",
                id="filena:me.xlsx",
                start_distance=0.5,
                end_distance=80.4,
                input_type="file",
            ),
        ),
        (
            "directory/file-name.xlsx:1500-2000",
            PieceInput(
                id="directory/file-name.xlsx",
                name="file-name",
                start_distance=1500.0,
                end_distance=2000.0,
                input_type="file",
            ),
        ),
    ],
)
def test_piece_input_from_string(string: str, expected: PieceInput):
    piece_input = PieceInput.from_str(string)

    assert expected == piece_input


def test_piece_input_raises_value_error_with_equal_start_and_end_distance():
    with pytest.raises(ValueError, match="1000m -> 1000m"):
        PieceInput(
            name="BB BR 2028",
            id="tmp8848.xlsx",
            start_distance=1000.0,
            end_distance=1000.0,
            input_type="file",
        )


def test_piece_input_raises_value_error_with_start_greater_than_end_distance():
    with pytest.raises(ValueError, match="2000m -> 1500m"):
        PieceInput(
            name="BB BR 2029",
            id="tmp4482.xlsx",
            start_distance=2000.0,
            end_distance=1500.0,
            input_type="file",
        )


def test_piece_input_raises_value_error_with_negative_distances():
    with pytest.raises(ValueError, match="-500m"):
        PieceInput(
            name="BB BR 2030",
            id="tmp2240.xlsx",
            start_distance=-500.0,
            end_distance=1000.0,
            input_type="file",
        )
