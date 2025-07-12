import textwrap

import numpy as np
import pandas as pd
import pytest

from .gate_data import GateData


def test_calculate_strokes(gate_data: GateData):
    expected_num_strokes = 5
    assert expected_num_strokes == gate_data.calculate_strokes()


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


def test_avg_gate_angles(gate_data: GateData):
    trimmed_data = gate_data.trim_to_full_strokes()
    data_with_stroke_ids = GateData.add_stroke_ids(trimmed_data)
    cp_data_with_stroke_ids = data_with_stroke_ids.copy()
    avg_gate_angles = GateData.add_avg_gate_angles(data_with_stroke_ids)
    pd.testing.assert_frame_equal(
        cp_data_with_stroke_ids, avg_gate_angles.drop(columns=["AvgGateAngle"])
    )
    for row in avg_gate_angles.itertuples():
        avg_gate_angle = np.mean(
            np.array(
                [
                    row.GateAngle_1,
                    row.GateAngle_2,
                    row.GateAngle_3,
                    row.GateAngle_4,
                    row.GateAngle_5,
                    row.GateAngle_6,
                    row.GateAngle_7,
                    row.GateAngle_8,
                ]
            )
        )
        assert np.isclose(avg_gate_angle, row.AvgGateAngle)  # type: ignore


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
    1200,1,2,3,1,2,3,Boat,Boat,Boat
    1203,0,3,6,7,4,5,4562,5641,23.5
    """)
    expected_df = pd.DataFrame(
        columns=["Time", "a", "a.1", "a.2", "b", "b.1", "b.2", "c", "d", "e"],
        data=[
            [1200, 1, 2, 3, 1, 2, 3, "Boat", "Boat", "Boat"],
            [1203, 0, 3, 6, 7, 4, 5, "4562", "5641", "23.5"],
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
        columns=["Time", "a", "a.1", "a.2", "b", "b.1", "b.2", "c", "d", "e"],
        data=[
            [None, 1, 2, 3, 1, 2, 3, "Boat", "Boat", "Boat"],
            [1203, 0, 3, 6, 7, 4, 5, "4562", "5641", "23.5"],
        ],
    )
    pd.testing.assert_frame_equal(expected_df, GateData.load_csv_section(body))


def test_rename_repeated_columns():
    dirty_df = pd.DataFrame(
        columns=[
            "Time",
            "a",
            "a.1",
            "a.2",
            "Angle 0.7 F",
            "Angle 0.7 F.1",
            "Angle 0.7 F.2",
            "c",
            "d",
        ],
        data=[
            [None, 1, 2, 3, 1, 2, 3, "Boat", "Boat"],
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, "4562", "5641"],
        ],
    )
    expected_clean_df = pd.DataFrame(
        columns=[
            "Time",
            "a_1",
            "a_2",
            "a_3",
            "Angle 0.7 F_1",
            "Angle 0.7 F_2",
            "Angle 0.7 F_3",
            "c",
            "d",
        ],
        data=[
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, 4562, 5641],
        ],
    ).convert_dtypes()

    clean_df = GateData.rename_repeated_columns(dirty_df)
    pd.testing.assert_frame_equal(expected_clean_df, clean_df)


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
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, "4562", "5641"],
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
        data=dirty_df.values,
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
            [1203, 0, 3, 6, 7.5, 4.5, 5.0, "4562", "5641"],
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
        data=dirty_df.values,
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
        columns=["RegularTime", "NormalizedTime"],
        data=[
            [0.0, 50.0],
            [10.0, 70.0],
            [20.0, 95.0],
            [30.0, 25.0],
            [40.0, 45.0],
            [50.0, 50.2],
            [60.0, 0.0],
            [70.0, 49.8],
        ],
    )

    pd.testing.assert_frame_equal(expected_df, renormalized_df)
