import numpy as np
import pandas as pd
import pytest

from .avg_stroke import AvgStroke
from .gate_data import GateData


def test_gate_data_to_avg_stroke(gate_data: GateData, avg_stroke: AvgStroke):
    pd.testing.assert_frame_equal(avg_stroke.df, gate_data.to_avg_stroke().df)


def test_min_speed(avg_stroke: AvgStroke):
    expected_min_speed = 4.85
    assert np.isclose(expected_min_speed, avg_stroke.min_speed, atol=0.01)


def test_max_speed(avg_stroke: AvgStroke):
    expected_max_speed = 6.94
    assert np.isclose(expected_max_speed, avg_stroke.max_speed, atol=0.01)


def test_time_proportion_in_decel(avg_stroke: AvgStroke):
    expected_time_proportion_in_decel = 0.31
    assert np.isclose(
        expected_time_proportion_in_decel, avg_stroke.time_proportion_in_decel, atol=0.01
    )


def test_decel_start_angle(avg_stroke: AvgStroke):
    expected_decel_start_angle = -23.24
    assert np.isclose(expected_decel_start_angle, avg_stroke.decel_start_angle, atol=0.01)


@pytest.mark.parametrize(
    "df, expected_angle",
    [
        (
            pd.DataFrame(columns=["StrokeGateAngle", "Accel"], data=[[-10.0, -1.0], [10.0, 1.0]]),
            0.0,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"],
                data=[[-15.0, -2.0], [-10.0, -1.0], [10.0, 1.0], [12, 1.3]],
            ),
            0.0,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"],
                data=[[10.0, 1.0], [-10.0, -0.5], [-11.0, 0.5]],
            ),
            -10.5,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"], data=[[-10.0, -1.0], [6.0, 0.0], [10.0, 1.0]]
            ),
            6.0,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"],
                data=[[-11.0, 0.5], [10.0, 1.0], [-10.0, -0.5]],
            ),
            -10.5,
        ),
    ],
)
def test_calculate_zero_accel_angle(df: pd.DataFrame, expected_angle: float):
    zero_angle = AvgStroke.calculate_zero_accel_angle(df)  # type: ignore
    assert np.isclose(expected_angle, zero_angle, atol=0.01)


def test_displacement_angle(avg_stroke: AvgStroke):
    expected_displacement_angle = 7.39
    assert np.isclose(expected_displacement_angle, avg_stroke.displacement_angle, atol=0.01)
