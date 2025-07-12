from .gate_data import GateData
from .piece_summary import PieceSummary


def test_gate_data_to_piece_summary(gate_data: GateData, piece_summary: PieceSummary):
    PieceSummary.assert_equal(piece_summary, gate_data.to_piece_summary())
