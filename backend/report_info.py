from dataclasses import dataclass
from typing import Self

import numpy as np

from .avg_stroke import AvgStroke
from .gate_data import GateData
from .piece_input import PieceInput
from .piece_stats import PieceStats


@dataclass(kw_only=True)
class ReportInfo:
    name: str
    full_piece_stats: PieceStats
    focus_stats: PieceStats
    focus_stroke: AvgStroke
    focus_distance_range: tuple[float, float]

    @classmethod
    def load_piece_input(cls, piece_input: PieceInput) -> Self:
        """Generate `ReportInfo` from Excel spreadsheet, generating stats and averaging strokes."""
        match piece_input.input_type:
            case "file":
                gate_data = GateData.load_xlsx(piece_input.id, name=piece_input.name)
            case "hash":
                gate_data = GateData.load_hash(piece_input.id, name=piece_input.name)
        focus_gate_data = gate_data.trim_to_distance(
            start_distance=piece_input.start_distance, end_distance=piece_input.end_distance
        )
        full_piece_stats = gate_data.to_piece_stats()
        focus_stats = focus_gate_data.to_piece_stats()
        focus_stroke = focus_gate_data.to_avg_stroke()
        return cls(
            name=gate_data.name,
            full_piece_stats=full_piece_stats,
            focus_stats=focus_stats,
            focus_stroke=focus_stroke,
            focus_distance_range=(piece_input.start_distance, piece_input.end_distance),
        )

    @classmethod
    def assert_equal(cls, expected: Self, actual: Self) -> None:
        PieceStats.assert_equal(expected.full_piece_stats, actual.full_piece_stats)
        PieceStats.assert_equal(expected.focus_stats, actual.focus_stats)
        AvgStroke.assert_equal(expected.focus_stroke, actual.focus_stroke)
        np.testing.assert_allclose(actual.focus_distance_range, expected.focus_distance_range)
        assert expected.name == actual.name
