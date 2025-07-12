import numpy as np
import pandas as pd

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
