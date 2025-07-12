from dataclasses import dataclass

from strictly_typed_pandas import DataSet


class AvgStrokeSchema:
    StrokeGateAngle: float
    Speed: float
    Accel: float


@dataclass
class AvgStroke:
    df: DataSet[AvgStrokeSchema]

    @property
    def min_speed(self) -> float:
        """Minimum speed during stroke in metres per second."""
        return self.df.Speed.min()

    @property
    def max_speed(self) -> float:
        """Maximum speed during stroke in metres per second."""
        return self.df.Speed.max()

    @property
    def time_proportion_in_decel(self):
        """Proportion of time with negative acceleration."""
        return (self.df.Accel < 0).sum() / len(self.df)
