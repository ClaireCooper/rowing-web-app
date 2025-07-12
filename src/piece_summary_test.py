import numpy as np

from .gate_data import GateData
from .piece_summary import PieceSummary


def test_gate_data_to_piece_summary(gate_data: GateData, piece_summary: PieceSummary):
    PieceSummary.assert_equal(piece_summary, gate_data.to_piece_summary())


def test_stroke_rate(piece_summary: PieceSummary):
    assert np.isclose(35.5, piece_summary.stroke_rate, atol=0.1)


def test_boat_speed(piece_summary: PieceSummary):
    assert np.isclose(5.94, piece_summary.boat_speed, atol=0.01)


def test_split(piece_summary: PieceSummary):
    assert np.isclose(84.3, piece_summary.split, atol=0.1)


def test_distance_per_stroke(piece_summary: PieceSummary):
    assert np.isclose(10.04, piece_summary.distance_per_stroke, atol=0.01)
