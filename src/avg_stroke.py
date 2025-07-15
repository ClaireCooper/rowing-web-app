import dataclasses
from dataclasses import dataclass
import os.path
from typing import Self

import matplotlib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from strictly_typed_pandas import DataSet


class AvgStrokeSchema:
    StrokeGateAngle: float
    Speed: float
    Accel: float


@dataclass
class AvgStroke:
    df: DataSet[AvgStrokeSchema]
    _: dataclasses.KW_ONLY
    duration: float
    filename: str

    @classmethod
    def assert_equal(cls, expected: Self, actual: Self) -> None:
        pd.testing.assert_frame_equal(expected.df, actual.df)
        assert np.isclose(expected.duration, actual.duration, atol=0.01)
        assert expected.filename == actual.filename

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
        feasible_sub_df = self.df.loc[
            (jerk < 0) & (self.df.StrokeGateAngle < 10) & (angle_change < 0)
        ]
        decel_start_angle = self.calculate_zero_accel_angle(feasible_sub_df)
        return decel_start_angle

    @property
    def displacement_angle(self) -> float:
        """Difference in angle between catch and point where acceleration becomes positive."""
        catch_angle = self.df.StrokeGateAngle.min()
        feasible_sub_df = pd.concat((self.df.iloc[-5:], self.df.iloc[:5]))
        accel_start_angle = self.calculate_zero_accel_angle(feasible_sub_df)  # type: ignore
        return accel_start_angle - catch_angle

    @classmethod
    def calculate_zero_accel_angle(cls, df: DataSet[AvgStrokeSchema]) -> float:
        """Find angle in degrees where acceleration is zero by interpolating points either side."""
        positive_accel = df.loc[df.Accel > 0]
        non_positive_accel = df.loc[df.Accel <= 0]
        smallest_positive_accel_idx = positive_accel.Accel.idxmin()
        largest_non_positive_accel_idx = non_positive_accel.Accel.idxmax()
        smallest_positive_accel_row = df.loc[smallest_positive_accel_idx]
        largest_non_positive_accel_row = df.loc[largest_non_positive_accel_idx]
        return np.interp(
            0.0,
            [
                largest_non_positive_accel_row.Accel,
                smallest_positive_accel_row.Accel,
            ],
            [
                largest_non_positive_accel_row.StrokeGateAngle,
                smallest_positive_accel_row.StrokeGateAngle,
            ],
        )

    @property
    def drive_times(self) -> list[float]:
        """Calculate time in seconds spent in the drive for each crew member."""
        catch_renormalized_columns = [
            np.roll(self.df[column], shift=-np.argmin(self.df[column]))
            for column in self.df.columns
            if column.startswith("GateAngle_")
        ]
        drive_indices = [
            np.argmax(catch_renormalized_column)
            for catch_renormalized_column in catch_renormalized_columns
        ]
        return [drive_index.item() / 100 * self.duration for drive_index in drive_indices]

    @property
    def recovery_times(self) -> list[float]:
        """Calculate time in seconds spent in the recovery for each crew member."""
        return [self.duration - drive_time for drive_time in self.drive_times]

    def get_column_values(self, column_name: str) -> np.ndarray:
        """Return the values from the column or index with `column_name` as an array."""
        if column_name == self.df.index.name:
            column = self.df.index
        else:
            column = self.df[column_name]
        return column.values  # type: ignore

    def generate_graph(self, ax: matplotlib.axes.Axes, x: str, y: str, *, loop: bool) -> None:
        """Plot line on `ax` showing data in `df` column `x` vs column `y`.
        `loop` is a flag that when set, connects the first and last points."""
        xs = self.get_column_values(x)
        ys = self.get_column_values(y)
        if loop:
            xs = np.concat([xs, [xs[0]]])
            ys = np.concat([ys, [ys[0]]])
        name, _ = os.path.splitext(self.filename)
        ax.plot(xs, ys, label=name)

    @classmethod
    def generate_report_figure(cls, avg_strokes: list[Self]) -> go.Figure:
        """Generate 2x2 grid of graphs for report.
        The graphs display gate angle and normalized time against speed and acceleration."""

        x_axes_and_loop_and_padding = [
            ("StrokeGateAngle", True, 5.0),
            ("NormalizedTime", False, 0.0),
        ]

        y_axes = ["Accel", "Speed"]
        num_rows = len(y_axes)
        num_cols = len(x_axes_and_loop_and_padding)

        title_mapping = {
            "StrokeGateAngle": "Gate Angle (deg)",
            "NormalizedTime": "Normalized Time (%)",
            "Speed": "Speed (m/s)",
            "Accel": "Acceleration (m/s²)",
        }
        fig = make_subplots(
            rows=num_rows,
            cols=num_cols,
            shared_xaxes=True,
            shared_yaxes=True,
            subplot_titles=[
                f"{title_mapping[x_axis]} vs {title_mapping[y_axis]}"
                for y_axis in y_axes
                for x_axis, *_ in x_axes_and_loop_and_padding
            ],
            specs=[[{}] * num_cols] * num_rows,
            horizontal_spacing=0.05,
            vertical_spacing=0.1,
        )

        subplot_titles = []
        for row, y_axis in enumerate(y_axes, 1):
            for col, (x_axis, loop, padding) in enumerate(x_axes_and_loop_and_padding, 1):
                subplot_titles.append(f"{x_axis} vs {y_axis}")
                for avg_stroke, color in zip(avg_strokes, px.colors.qualitative.Plotly):
                    trace = avg_stroke.generate_graph(x=x_axis, y=y_axis, loop=loop)
                    if not (row == 1 and col == 1):
                        trace.update(showlegend=False)
                    trace.update(marker=dict(color=color))
                    fig.add_trace(trace, row=row, col=col)
                    hidden_trace = go.Scatter(
                        x=[trace.x.min() - padding, trace.x.max() + padding],
                        y=[trace.y.min(), trace.y.max()],
                        mode="none",
                        showlegend=False,
                    )
                    fig.add_trace(hidden_trace, row=row, col=col)

        fig.update_layout(
            paper_bgcolor="white",
            plot_bgcolor="white",
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.08,
                xanchor="auto",
                x=0.5,
            ),
        )
        for axis in fig.layout:
            if axis.startswith("xaxis") or axis.startswith("yaxis"):
                fig.layout[axis].showticklabels = True
                fig.layout[axis].showline = True
                fig.layout[axis].linecolor = "black"
                fig.layout[axis].linewidth = 1
                fig.layout[axis].showgrid = True
                fig.layout[axis].gridcolor = "lightgray"
                fig.layout[axis].mirror = True
                fig.layout[axis].zeroline = False
                fig.layout[axis].automargin = True

        return fig
