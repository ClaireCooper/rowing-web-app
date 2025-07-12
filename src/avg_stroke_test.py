import numpy as np
import pandas as pd

from .avg_stroke import AvgStroke
from .gate_data import GateData


def test_gate_data_to_avg_stroke(gate_data: GateData, avg_stroke: AvgStroke):
    pd.testing.assert_frame_equal(avg_stroke.df, gate_data.to_avg_stroke().df)


def test_min_speed(avg_stroke: AvgStroke):
    assert np.isclose(4.85, avg_stroke.min_speed, atol=0.01)


def test_max_speed(avg_stroke: AvgStroke):
    assert np.isclose(6.94, avg_stroke.max_speed, atol=0.01)
