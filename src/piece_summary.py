from dataclasses import dataclass
from typing import Self

import numpy as np

from .gate_data import GateData


@dataclass(kw_only=True)
class PieceSummary:
    num_strokes: int
    avg_power: float
    distance: float
    duration: float

    @classmethod
    def from_gate_data(cls, gate_data: GateData) -> Self:
        return cls(
            num_strokes=gate_data.calculate_strokes(),
            avg_power=gate_data.calculate_power(),
            distance=gate_data.calculate_distance(),
            duration=gate_data.calculate_duration(),
        )

    @classmethod
    def assert_equal(cls, expected: Self, actual: Self) -> None:
        assert expected.num_strokes == actual.num_strokes
        assert np.isclose(expected.avg_power, actual.avg_power, atol=0.1)
        assert np.isclose(expected.distance, actual.distance, atol=0.01)
        assert np.isclose(expected.duration, actual.duration, atol=0.01)
