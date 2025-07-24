import os.path
import tempfile
import textwrap
from unittest.mock import Mock, patch

import numpy as np
import pandas as pd
import pytest

from . import cache_utils
from .gate_data import GateData


def test_calculate_strokes(gate_data: GateData):
    expected_num_strokes = 5.90
    assert np.isclose(expected_num_strokes, gate_data.calculate_strokes(), atol=0.01)


def test_calculate_distance(gate_data: GateData):
    expected_distance = 59.25
    assert np.isclose(expected_distance, gate_data.calculate_distance(), atol=0.01)


def test_calculate_duration(gate_data: GateData):
    expected_duration = 9.98
    assert np.isclose(expected_duration, gate_data.calculate_duration(), atol=0.01)


def test_calculate_power(gate_data: GateData):
    expected_power = 229.6
    assert np.isclose(expected_power, gate_data.calculate_power(), atol=0.1)


def test_trim_to_full_strokes(gate_data: GateData):
    expected_start_index = 32
    expected_end_index = 454
    expected_data_frame = gate_data.periodic.iloc[
        expected_start_index : expected_end_index + 1
    ].reset_index(drop=True)
    pd.testing.assert_frame_equal(expected_data_frame, gate_data.trim_to_full_strokes())


def test_unique_stroke_ids(gate_data: GateData):
    index = 0
    trimmed_df = gate_data.trim_to_full_strokes()
    periodic_df = GateData.add_stroke_ids(trimmed_df)
    assert periodic_df.loc[0, "StrokeIdx"] == 0
    for row in periodic_df.itertuples():
        if row.Index != 0 and row.NormalizedTime == 0:
            index += 1
        assert index == row.StrokeIdx
    assert index == 4
    assert len(trimmed_df) == len(periodic_df)


@pytest.mark.parametrize("column", ["Accel", "Speed"])
def test_interpolate_column(gate_data: GateData, column: str):
    trimmed_df = gate_data.trim_to_full_strokes()
    periodic_df = gate_data.add_stroke_ids(trimmed_df)
    interpolated_data = GateData.interpolate_column(periodic_df, column=column)
    assert (5, 100) == interpolated_data.shape
    score = 0
    for row in periodic_df.itertuples():
        score += np.isclose(
            getattr(row, column),
            interpolated_data[row.StrokeIdx, int(row.NormalizedTime)],  # type: ignore
            atol=1.0,
        )
    # Check it works 95% of the time.
    assert score / len(periodic_df) > 0.95


def test_avg_interpolated_data():
    interpolated_data = np.arange(500, dtype=np.float64).reshape(5, 100)
    avg_sample_data = GateData.avg_interpolated_data(interpolated_data)
    assert (100,) == avg_sample_data.shape
    np.testing.assert_almost_equal(np.arange(200, 300, dtype=np.float64), avg_sample_data)


def test_load_empty_csv_section():
    body = ""
    with pytest.raises(pd.errors.EmptyDataError):
        GateData.load_csv_section(body)


def test_load_jagged_csv_section():
    body = textwrap.dedent("""
    head1,head2,head3
    0,a,b,c
    1,d,e,f,
    """)
    with pytest.raises(pd.errors.ParserError):
        GateData.load_csv_section(body)


def test_load_valid_csv_section():
    body = textwrap.dedent("""
    Time,a,a,a,b,b,b,c,d,e
    ,1,2,3,1,2,3,Boat,Boat,Boat
    1203,0,3,6,7,4,5,4562,5641,23.5
    """)
    expected_df = pd.DataFrame(
        columns=["Time", "a_1", "a_2", "a_3", "b_1", "b_2", "b_3", "c", "d", "e"],
        data=[
            [1203, 0, 3, 6, 7, 4, 5, 4562, 5641, 23.5],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, GateData.load_csv_section(body))


def test_load_valid_csv_section_with_extra_empty_columns():
    body = textwrap.dedent("""
    Time,a,a,a,b,b,b,c,d,e,,,
    ,1,2,3,1,2,3,Boat,Boat,Boat,,,
    1203,0,3,6,7,4,5,4562,5641,23.5,,,
    """)
    expected_df = pd.DataFrame(
        columns=["Time", "a_1", "a_2", "a_3", "b_1", "b_2", "b_3", "c", "d", "e"],
        data=[
            [1203, 0, 3, 6, 7, 4, 5, 4562, 5641, 23.5],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, GateData.load_csv_section(body))


def test_rename_repeated_columns():
    multi_index = pd.MultiIndex.from_tuples(
        list(
            zip(
                ["Time", "a", "a", "a", "Angle 0.7 F", "Angle 0.7 F", "Angle 0.7 F", "c", "d"],
                ["Unnamed: 0_level_1", "1", "2", "3", "1", "2", "3", "Boat", "Boat"],
            )
        )
    )
    expected_column_names = [
        "Time",
        "a_1",
        "a_2",
        "a_3",
        "Angle 0.7 F_1",
        "Angle 0.7 F_2",
        "Angle 0.7 F_3",
        "c",
        "d",
    ]

    column_names = GateData.rename_repeated_columns(multi_index)
    assert expected_column_names == column_names


def test_remove_spaces_from_column_names():
    dirty_df = pd.DataFrame(
        columns=[
            "Time",
            "Option A_1",
            "Option A_2",
            "Option A_3",
            "Column B_1",
            "Column B_2",
            "Column B_3",
            "NoSpaces",
            "Harry Hippo",
        ],
        data=[
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, 4562, 5641],
        ],
    )
    expected_columns = [
        "Time",
        "OptionA_1",
        "OptionA_2",
        "OptionA_3",
        "ColumnB_1",
        "ColumnB_2",
        "ColumnB_3",
        "NoSpaces",
        "HarryHippo",
    ]
    expected_clean_df = pd.DataFrame(
        columns=expected_columns,
        data=[
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, 4562, 5641],
        ],
    )
    clean_df = GateData.remove_spaces_from_column_names(dirty_df)
    pd.testing.assert_frame_equal(expected_clean_df, clean_df)


def test_replace_invalid_characters_in_column_names():
    dirty_df = pd.DataFrame(
        columns=[
            "Time",
            "#OptionA_1",
            "#OptionA_2",
            "#OptionA_3",
            "Column0.7B_1",
            "Column0.7B_2",
            "Column0.7B_3",
            "No/Spaces",
            "HarryHippo",
        ],
        data=[
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, 4562, 5641],
        ],
    )
    expected_columns = [
        "Time",
        "NumberOptionA_1",
        "NumberOptionA_2",
        "NumberOptionA_3",
        "Column0_7B_1",
        "Column0_7B_2",
        "Column0_7B_3",
        "NoPerSpaces",
        "HarryHippo",
    ]
    expected_clean_df = pd.DataFrame(
        columns=expected_columns,
        data=[
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, 4562, 5641],
        ],
    )
    clean_df = GateData.replace_invalid_characters_in_column_names(dirty_df)
    pd.testing.assert_frame_equal(expected_clean_df, clean_df)


def test_renormalize_time():
    df = pd.DataFrame(
        columns=["RegularTime", "NormalizedTime"],
        data=[
            [0.0, -50.0],
            [10.0, -30.0],
            [20.0, -5.0],
            [30.0, 25.0],
            [40.0, 45.0],
            [50.0, -49.8],
            [60.0, 0.0],
            [70.0, 49.8],
        ],
    )

    renormalized_df = GateData.renormalize_time(df)
    expected_df = pd.DataFrame(
        columns=["RegularTime", "NormalizedTime", "OriginalNormalizedTime"],
        data=[
            [0.0, 50.0, -50.0],
            [10.0, 70.0, -30.0],
            [20.0, 95.0, -5.0],
            [30.0, 25.0, 25.0],
            [40.0, 45.0, 45.0],
            [50.0, 50.2, -49.8],
            [60.0, 0.0, 0.0],
            [70.0, 49.8, 49.8],
        ],
    )

    pd.testing.assert_frame_equal(expected_df, renormalized_df)


def test_renormalize_time_with_missing_column():
    df = pd.DataFrame(
        columns=["RegularTime", "UnnormalizedTime"],
        data=[
            [0.0, -50.0],
            [10.0, -30.0],
            [20.0, -5.0],
            [30.0, 25.0],
            [40.0, 45.0],
            [50.0, -49.8],
            [60.0, 0.0],
            [70.0, 49.8],
        ],
    )

    renormalized_df = GateData.renormalize_time(df)
    expected_df = pd.DataFrame(
        columns=["RegularTime", "UnnormalizedTime"],
        data=[
            [0.0, -50.0],
            [10.0, -30.0],
            [20.0, -5.0],
            [30.0, 25.0],
            [40.0, 45.0],
            [50.0, -49.8],
            [60.0, 0.0],
            [70.0, 49.8],
        ],
    )

    pd.testing.assert_frame_equal(expected_df, renormalized_df)


def test_renormalize_time_with_missing_values():
    df = pd.DataFrame(
        columns=["RegularTime", "NormalizedTime"],
        data=[
            [0.0, -50.0],
            [10.0, -30.0],
            [20.0, -5.0],
            [30.0, 25.0],
            [40.0, 45.0],
            [50.0, -49.8],
            [60.0, 0.0],
            [70.0, np.nan],
            [71.0, np.nan],
            [80.4, np.nan],
        ],
    )

    renormalized_df = GateData.renormalize_time(df)
    expected_df = pd.DataFrame(
        columns=["RegularTime", "NormalizedTime", "OriginalNormalizedTime"],
        data=[
            [0.0, 50.0, -50.0],
            [10.0, 70.0, -30.0],
            [20.0, 95.0, -5.0],
            [30.0, 25.0, 25.0],
            [40.0, 45.0, 45.0],
            [50.0, 50.2, -49.8],
            [60.0, 0.0, 0.0],
        ],
    )

    pd.testing.assert_frame_equal(expected_df, renormalized_df)


def test_zero_distance():
    df = pd.DataFrame(
        columns=["Distance", "Speed"],
        data=[
            [100.0, 10.0],
            [120.0, 10.0],
            [154.0, 10.0],
            [200.0, 10.0],
        ],
    )

    zeroed_df = GateData.zero_distance(df)

    expected_df = pd.DataFrame(
        columns=["Distance", "Speed"],
        data=[
            [0.0, 10.0],
            [20.0, 10.0],
            [54.0, 10.0],
            [100.0, 10.0],
        ],
    )

    pd.testing.assert_frame_equal(expected_df, zeroed_df)


def test_zero_distance_with_missing_column():
    df = pd.DataFrame(
        columns=["NormalizedDistance", "Speed"],
        data=[
            [100.0, 10.0],
            [120.0, 10.0],
            [154.0, 10.0],
            [200.0, 10.0],
        ],
    )

    zeroed_df = GateData.zero_distance(df)

    expected_df = pd.DataFrame(
        columns=["NormalizedDistance", "Speed"],
        data=[
            [100.0, 10.0],
            [120.0, 10.0],
            [154.0, 10.0],
            [200.0, 10.0],
        ],
    )

    pd.testing.assert_frame_equal(expected_df, zeroed_df)


def test_clean_section():
    df = pd.DataFrame(
        columns=["#Strokes", "Row 0.8F_1", "Row 0.8F_2", "Normalized Time", "Distance"],
        data=[
            [10, 1.3, 1.5, -49.6, 50.0],
            [10, 1.4, 1.6, -30.8, 60.0],
            [10, 1.5, 1.7, 0.0, 75.0],
            [10, 1.6, 1.8, 29.3, 77.0],
        ],
    )
    clean_df = GateData.clean_section(df)
    expected_df = pd.DataFrame(
        columns=[
            "NumberStrokes",
            "Row0_8F_1",
            "Row0_8F_2",
            "NormalizedTime",
            "Distance",
            "OriginalNormalizedTime",
        ],
        data=[
            [10, 1.3, 1.5, 50.4, 0.0, -49.6],
            [10, 1.4, 1.6, 69.2, 10.0, -30.8],
            [10, 1.5, 1.7, 0.0, 25.0, 0.0],
            [10, 1.6, 1.8, 29.3, 27.0, 29.3],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, clean_df)


def test_load_xlsx(extended_gate_data: GateData, extended_test_path: str):
    loaded_gate_data = GateData.load_xlsx(extended_test_path)
    GateData.assert_equal(extended_gate_data, loaded_gate_data)
    assert "test_extended" == loaded_gate_data.name


def test_trim_periodic_data():
    df = pd.DataFrame(
        columns=["Time", "Distance"],
        data=[
            [200, 0.0],
            [300, 10.0],
            [400, 29.0],
            [500, 30.6],
            [600, 40.0],
        ],
    )
    trimmed_df = GateData.trim_periodic_to_distance(df, start_distance=5, end_distance=30)  # type: ignore
    expected_df = pd.DataFrame(
        columns=["Time", "Distance"],
        data=[
            [300, 10.0],
            [400, 29.0],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, trimmed_df)


def test_trim_periodic_data_edge_cases():
    df = pd.DataFrame(
        columns=["Time", "Distance"],
        data=[
            [200, 0.0],
            [300, 10.0],
            [400, 29.0],
            [500, 30.6],
            [600, 40.0],
        ],
    )
    trimmed_df = GateData.trim_periodic_to_distance(df, start_distance=10, end_distance=30.6)  # type: ignore
    expected_df = pd.DataFrame(
        columns=["Time", "Distance"],
        data=[
            [300, 10.0],
            [400, 29.0],
            [500, 30.6],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, trimmed_df)


def test_trim_aperiodic_data():
    df = pd.DataFrame(
        columns=["Time", "Distance"],
        data=[
            [200, 0.0],
            [300, 10.0],
            [400, 29.0],
            [500, 30.6],
            [600, 40.0],
        ],
    )
    trimmed_df = GateData.trim_aperiodic_to_time(df, start_time=300, end_time=500)  # type: ignore
    expected_df = pd.DataFrame(
        columns=["Time", "Distance"],
        data=[
            [300, 10.0],
            [400, 29.0],
            [500, 30.6],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, trimmed_df)


def test_trim_to_distance_gate_data(gate_data: GateData):
    trimmed_gate_data = gate_data.trim_to_distance(start_distance=10.0, end_distance=50.0)
    expected_gate_data = GateData(
        periodic=gate_data.periodic.iloc[85:421].reset_index(drop=True),
        aperiodic=gate_data.aperiodic.iloc[1:].reset_index(drop=True),
        name=gate_data.name + " (10m-50m)",
        focus=True,
    )
    GateData.assert_equal(expected_gate_data, trimmed_gate_data)


def test_trim_to_distance_succeeds_when_less_than_one_meter_past_end_of_piece(
    gate_data: GateData,
):
    gate_data.trim_to_distance(start_distance=10.0, end_distance=60.0)


def test_trim_to_distance_raises_value_error_when_more_than_one_meter_past_end_of_piece(
    gate_data: GateData,
):
    with pytest.raises(ValueError, match=r"(E|e)nd distance.*59\.3m.*61m"):
        gate_data.trim_to_distance(start_distance=10.0, end_distance=61.0)


def test_raises_parser_error_when_empty_xlsx():
    _, temp_name = tempfile.mkstemp(suffix=".xlsx")
    with pytest.raises(pd.errors.ParserError, match=rf"Excel.*{os.path.basename(temp_name)}"):
        GateData.load_xlsx(temp_name)


def test_raises_parser_error_when_corrupt_xlsx(test_path: str):
    test_df = pd.read_excel(test_path, header=None)
    _, temp_name = tempfile.mkstemp(suffix=".xlsx")
    test_df.to_csv(temp_name)
    with pytest.raises(pd.errors.ParserError, match=rf"Excel.*{os.path.basename(temp_name)}"):
        GateData.load_xlsx(temp_name)


@pytest.mark.parametrize(
    "basename,name,error_type,pattern",
    [
        (
            "test_no_periodic",
            "missing_periodic",
            pd.errors.ParserError,
            r"Missing section 'Periodic'.*'missing_periodic.xlsx'",
        ),
        (
            "test_no_aperiodic",
            "missing_aperiodic",
            pd.errors.ParserError,
            r"Missing section 'Aperiodic \(0x800A\)'.*'missing_aperiodic.xlsx'",
        ),
        (
            "test_no_periodic_nor_aperiodic",
            "missing_sections",
            pd.errors.ParserError,
            r"Missing sections: 'Aperiodic \(0x800A\)', 'Periodic.*'missing_sections.xlsx'.",
        ),
        (
            "test_missing =====",
            "missing =",
            pd.errors.ParserError,
            r"Missing ===== between sections.*'missing =.xlsx'.",
        ),
        *[
            (
                basename,
                basename,
                AttributeError,
                rf"Missing column '{column_name}'.*"
                rf"{'Periodic' if periodic else 'Aperiodic'}.*'{basename}.xlsx'",
            )
            for basename, column_name, periodic in [
                ("test_missing_distance", "Distance", True),
                ("test_missing_normalized_time", "NormalizedTime", True),
                ("test_missing_power", "AveragePower", False),
                ("test_missing_accel", "Accel", True),
                ("test_missing_time", "Time", False),
            ]
        ],
        (
            "test_missing_gate_angles",
            "missing_gate_angles",
            AttributeError,
            r"Missing columns: 'GateAngle_1', 'GateAngle_2', 'GateAngle_3', 'GateAngle_4', "
            r"'GateAngle_5', 'GateAngle_6'.*"
            r"Periodic.*'missing_gate_angles.xlsx'",
        ),
        (
            "test_normalized_time_below_range",
            "below",
            ValueError,
            r"Out of bounds.*'NormalizedTime'.*'Periodic'.*'below.xlsx'.",
        ),
        (
            "test_normalized_time_above_range",
            "above",
            ValueError,
            r"Out of bounds.*'NormalizedTime'.*'Periodic'.*'above.xlsx'.",
        ),
        (
            "test_time_periodic_non_increasing",
            "non increasing",
            ValueError,
            r"Invalid .* 'Time' .* 'Periodic' .* 'non increasing.xlsx'.* increasing",
        ),
        (
            "test_time_aperiodic_non_increasing",
            "non increasing",
            ValueError,
            r"Invalid .* 'Time' .* 'Aperiodic' .* 'non increasing.xlsx'.* increasing",
        ),
        (
            "test_aperiodic_invalid_types",
            "invalid_type",
            ValueError,
            r"Invalid data .*'Time' .* 'Aperiodic' .* 'invalid_type.xlsx'.*integers",
        ),
        (
            "test_periodic_invalid_types",
            "invalid_type",
            ValueError,
            r"Invalid data .*'GateAngle_1' .* 'Periodic' .* 'invalid_type.xlsx'.*decimals",
        ),
    ],
)
def test_data_validation(
    corrupt_test_folder: str, basename: str, name: str, error_type: type[Exception], pattern: str
):
    test_file = os.path.join(corrupt_test_folder, basename + ".xlsx")

    with pytest.raises(error_type, match=pattern):
        GateData.load_xlsx(test_file, name)


def test_no_errors_with_extra_rows(corrupt_test_folder: str, gate_data: GateData):
    expected_gate_data = gate_data

    test_file = os.path.join(corrupt_test_folder, "test_extra_rows.xlsx")
    gate_data = GateData.load_xlsx(test_file, "test_extended (2m-62m)")
    GateData.assert_equal(expected_gate_data, gate_data)


def test_column_cast_to_float(corrupt_test_folder: str, gate_data: GateData):
    expected_gate_data = gate_data
    expected_gate_data.periodic["NormalizedTime"] = (
        expected_gate_data.periodic.NormalizedTime.astype(int).astype(float)
    )

    test_file = os.path.join(corrupt_test_folder, "test_int_normalized_time.xlsx")
    gate_data = GateData.load_xlsx(test_file, "test_extended (2m-62m)")
    GateData.assert_equal(expected_gate_data, gate_data)


def test_load_cache_miss(cache_test_folder: str):
    with patch("backend.config.UPLOAD_FOLDER", cache_test_folder):
        assert GateData.load_cache("no_hash", "name") is None


def test_load_cache_hit(cache_test_folder: str, gate_data: GateData):
    expected_gate_data = gate_data
    expected_gate_data.focus = False
    with patch("backend.config.UPLOAD_FOLDER", cache_test_folder):
        cached_gate_data = GateData.load_cache("7" * 64, "test_extended (2m-62m)")
        assert cached_gate_data is not None
        GateData.assert_equal(expected_gate_data, cached_gate_data)


def test_save_cache_maintains_data(gate_data: GateData):
    tempdir = tempfile.mkdtemp()
    with patch("backend.config.UPLOAD_FOLDER", tempdir):
        gate_data.save_cache(hash="7" * 64)
        cached_gate_data = GateData.load_cache("7" * 64, gate_data.name)
    assert cached_gate_data is not None
    GateData.assert_equal(gate_data, cached_gate_data)


def test_save_occurs_after_miss(test_path: str):
    tempdir = tempfile.mkdtemp()
    file_hash = cache_utils.hash_file(test_path)
    with patch("backend.config.UPLOAD_FOLDER", tempdir):
        uncached_gate_data = GateData.load_xlsx(test_path)
        cached_gate_data = GateData.load_cache(file_hash, uncached_gate_data.name)
    assert cached_gate_data is not None
    GateData.assert_equal(uncached_gate_data, cached_gate_data)


def test_cache_used_when_hit(extended_test_path: str, gate_data: GateData, cache_test_folder: str):
    expected_gate_data = gate_data
    expected_gate_data.focus = False
    with (
        patch("backend.config.UPLOAD_FOLDER", cache_test_folder),
        patch("backend.cache_utils.hash_file", Mock(return_value="7" * 64)),
    ):
        cached_gate_data = GateData.load_xlsx(extended_test_path, name="test_extended (2m-62m)")
    assert cached_gate_data is not None
    GateData.assert_equal(expected_gate_data, cached_gate_data)


def test_load_hash(gate_data: GateData, extended_test_path: str, cache_test_folder: str):
    expected_gate_data = gate_data
    expected_gate_data.focus = False
    with patch("backend.config.UPLOAD_FOLDER", cache_test_folder):
        cached_gate_data = GateData.load_hash("7" * 64, name="test_extended (2m-62m)")
    GateData.assert_equal(expected_gate_data, cached_gate_data)


def test_load_hash_raises_value_error_with_invalid_cache(cache_test_folder: str):
    with (
        patch("backend.config.UPLOAD_FOLDER", cache_test_folder),
        pytest.raises(
            ValueError, match=r"Error .* 'test_extended \(2m\-62m\)\.xlsx'\. .*try again"
        ),
    ):
        GateData.load_hash("1" * 64, name="test_extended (2m-62m)")
