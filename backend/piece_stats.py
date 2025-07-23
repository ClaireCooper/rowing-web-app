from dataclasses import dataclass
from typing import Self

import numpy as np

from backend.config import logger


@dataclass(kw_only=True)
class PieceStats:
    num_strokes: float
    avg_power: float
    distance: float
    duration: float
    focus: bool

    def __post_init__(self) -> None:
        if self.num_strokes < 1.0:
            if self.focus:
                section = "Focus section"
            else:
                section = "Piece"
            raise ValueError(f"{section} too short to calculate statistics.")
        logger.debug(f"Created {type(self)}: {self}.")

    @classmethod
    def assert_equal(cls, expected: Self, actual: Self) -> None:
        assert np.isclose(expected.num_strokes, actual.num_strokes, atol=0.01)
        assert np.isclose(expected.avg_power, actual.avg_power, atol=0.1)
        assert np.isclose(expected.distance, actual.distance, atol=0.01)
        assert np.isclose(expected.duration, actual.duration, atol=0.01)

    @property
    def stroke_rate(self) -> float:
        """Average stroke rate in strokes per minute."""
        return self.num_strokes / (self.duration / 60.0)

    @property
    def boat_speed(self) -> float:
        """Average boat speed in meters per second."""
        return self.distance / self.duration

    @property
    def split(self) -> float:
        """Average 500m split in seconds."""
        return 500.0 / self.boat_speed

    @property
    def distance_per_stroke(self) -> float:
        """Average distance per stroke in meters."""
        return self.distance / self.num_strokes
