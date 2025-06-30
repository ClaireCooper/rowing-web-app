import numpy as np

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
