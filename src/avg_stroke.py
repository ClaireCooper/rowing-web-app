from dataclasses import dataclass

import numpy as np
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
        """Minimum speed during stroke in meters per second."""
        return self.df.Speed.min()

    @property
    def max_speed(self) -> float:
        """Maximum speed during stroke in meters per second."""
        return self.df.Speed.max()

    @property
    def time_proportion_in_decel(self) -> float:
        """Proportion of time with negative acceleration."""
        return (self.df.Accel < 0).sum() / len(self.df)

    @property
    def decel_start_angle(self) -> float:
        """Angle in recovery when boat starts slowing down."""
        jerk = np.roll(self.df.Accel, -1) - self.df.Accel
        angle_change = np.roll(self.df.StrokeGateAngle, -1) - self.df.StrokeGateAngle
        feasible_sub_df = self.df[(jerk < 0) & (self.df.StrokeGateAngle < 10) & (angle_change < 0)]
        before_zero = feasible_sub_df.loc[feasible_sub_df.Accel > 0]
        after_zero = feasible_sub_df.loc[feasible_sub_df.Accel <= 0]
        latest_before_zero_idx = before_zero.index.max()
        earliest_after_zero_idx = after_zero.index.min()
        latest_before_zero = self.df.loc[latest_before_zero_idx]
        earliest_after_zero = self.df.loc[earliest_after_zero_idx]
        decel_start_angle = np.interp(
            0.0,
            [
                earliest_after_zero.Accel,
                latest_before_zero.Accel,
            ],
            [
                earliest_after_zero.StrokeGateAngle,
                latest_before_zero.StrokeGateAngle,
            ],
        )
        return decel_start_angle
