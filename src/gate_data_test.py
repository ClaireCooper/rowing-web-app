import numpy as np
import pandas as pd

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
    expected_data_frame = gate_data.periodic.iloc[expected_start_index : expected_end_index + 1]
    pd.testing.assert_frame_equal(expected_data_frame, gate_data.trim_to_full_strokes())
