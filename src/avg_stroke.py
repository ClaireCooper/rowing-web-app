from dataclasses import dataclass

from strictly_typed_pandas import DataSet


class AvgStrokeSchema:
    StrokeGateAngle: float
    Speed: float
    Accel: float


@dataclass
class AvgStroke:
    df: DataSet[AvgStrokeSchema]
