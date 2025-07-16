import dataclasses
from dataclasses import dataclass


@dataclass
class PieceInput:
    filename: str
    _: dataclasses.KW_ONLY
    start_distance: float
    end_distance: float
