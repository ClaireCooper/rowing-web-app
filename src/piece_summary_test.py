from .gate_data import GateData
from .piece_summary import PieceSummary


def test_piece_summary_from_gate_data(gate_data: GateData, piece_summary: PieceSummary):
    PieceSummary.assert_equal(piece_summary, PieceSummary.from_gate_data(gate_data))
