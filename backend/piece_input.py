from dataclasses import dataclass
import os.path
from typing import Literal, Self

from .config import logger


@dataclass(kw_only=True)
class PieceInput:
    name: str
    input_type: Literal["hash", "file"]
    id: str
    start_distance: float
    end_distance: float

    def __post_init__(self) -> None:
        if self.start_distance < 0:
            raise ValueError(
                f"Start distance must not be negative. Got {self.start_distance:.0f}m."
            )

        if self.start_distance >= self.end_distance:
            raise ValueError(
                "Start distance must be less than end distance. "
                f"Got {self.start_distance:.0f}m -> {self.end_distance:.0f}m."
            )

        logger.debug(f"Created {type(self)}: {self}.")

    @classmethod
    def from_str(cls, string: str) -> Self:
        *filename_parts, distance_range = string.split(":")
        filename = ":".join(filename_parts)
        start, end = distance_range.split("-")
        basename = os.path.basename(filename)
        name, _ = os.path.splitext(basename)
        return cls(
            id=filename,
            start_distance=float(start),
            end_distance=float(end),
            name=name,
            input_type="file",
        )
