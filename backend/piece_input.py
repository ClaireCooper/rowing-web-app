import dataclasses
from dataclasses import dataclass
from typing import Self


@dataclass
class PieceInput:
    filename: str
    _: dataclasses.KW_ONLY
    start_distance: float
    end_distance: float

    @classmethod
    def from_str(cls, string: str) -> Self:
        *filename_parts, distance_range = string.split(":")
        filename = ":".join(filename_parts)
        start, end = distance_range.split("-")
        return cls(filename=filename, start_distance=float(start), end_distance=float(end))
