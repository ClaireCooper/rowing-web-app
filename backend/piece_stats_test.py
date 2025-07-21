import numpy as np
import pytest

from .gate_data import GateData
from .piece_stats import PieceStats


def test_gate_data_to_piece_stats(gate_data: GateData, piece_stats: PieceStats):
    PieceStats.assert_equal(piece_stats, gate_data.to_piece_stats())


def test_stroke_rate(piece_stats: PieceStats):
    assert np.isclose(35.5, piece_stats.stroke_rate, atol=0.1)


def test_boat_speed(piece_stats: PieceStats):
    assert np.isclose(5.94, piece_stats.boat_speed, atol=0.01)


def test_split(piece_stats: PieceStats):
    assert np.isclose(84.3, piece_stats.split, atol=0.1)


def test_distance_per_stroke(piece_stats: PieceStats):
    assert np.isclose(10.04, piece_stats.distance_per_stroke, atol=0.01)


def test_piece_stats_raises_value_error_with_less_than_one_stroke_in_piece():
    with pytest.raises(ValueError, match="Piece too short"):
        PieceStats(num_strokes=0.99, avg_power=195, distance=9.98, duration=1.8, focus=False)


def test_piece_stats_raises_value_error_with_less_than_one_stroke_in_focus_section():
    with pytest.raises(ValueError, match="Focus section too short"):
        PieceStats(num_strokes=0.99, avg_power=195, distance=9.98, duration=1.8, focus=True)
