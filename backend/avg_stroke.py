import dataclasses
from dataclasses import dataclass
from functools import cached_property
import textwrap
from typing import ClassVar, Self

from matplotlib import pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from strictly_typed_pandas import DataSet

from .config import logger
from .latex.utils import FONT_SIZE

plt.rcParams["axes.unicode_minus"] = False


class AvgStrokeSchema:
    StrokeGateAngle: float
    Speed: float
    Accel: float


@dataclass
class FigureGraphConfig:
    x: str
    y: str
    wrap: bool
    repeat: int
    label_x: bool
    label_y: bool


@dataclass
class AvgStroke:
    df: DataSet[AvgStrokeSchema]
    _: dataclasses.KW_ONLY
    duration: float
    name: str

    GRAPH_CONFIGS: ClassVar[list[list[FigureGraphConfig]]] = [
        [
            FigureGraphConfig(
                x="StrokeGateAngle",
                y="Accel",
                wrap=True,
                repeat=1,
                label_y=True,
                label_x=False,
            ),
            FigureGraphConfig(
                x="NormalizedTime",
                y="Accel",
                wrap=False,
                repeat=1,
                label_y=False,
                label_x=False,
            ),
        ],
        [
            FigureGraphConfig(
                x="StrokeGateAngle",
                y="Speed",
                wrap=True,
                repeat=1,
                label_y=True,
                label_x=True,
            ),
            FigureGraphConfig(
                x="NormalizedTime",
                y="Speed",
                wrap=False,
                repeat=3,
                label_y=False,
                label_x=True,
            ),
        ],
    ]

    TITLE_MAPPING: ClassVar[dict[str, str]] = {
        "StrokeGateAngle": "Stroke Gate Angle (deg)",
        "NormalizedTime": "Normalized Time (%)",
        "Speed": "Speed (m/s)",
        "Accel": "Acceleration (m/s²)",
    }

    def __post_init__(self) -> None:
        if len(self.df) == 0:
            raise ValueError("Focus range too short to generate graphs.")
        logger.debug(f"Created {type(self)}: {self}.")

    @classmethod
    def assert_equal(cls, expected: Self, actual: Self) -> None:
        pd.testing.assert_frame_equal(expected.df, actual.df)
        assert np.isclose(expected.duration, actual.duration, atol=0.01)
        assert expected.name == actual.name

    @cached_property
    def min_speed(self) -> float:
        """Minimum speed during stroke in meters per second."""
        return self.df.Speed.min()

    @cached_property
    def max_speed(self) -> float:
        """Maximum speed during stroke in meters per second."""
        return self.df.Speed.max()

    @cached_property
    def time_proportion_in_decel(self) -> float:
        """Proportion of time with negative acceleration."""
        return (self.df.Accel < 0).sum() / len(self.df)

    @cached_property
    def decel_start_angle(self) -> float:
        """Angle in recovery when boat starts slowing down."""
        jerk = np.roll(self.df.Accel, -1) - self.df.Accel
        angle_change = np.roll(self.df.StrokeGateAngle, -1) - self.df.StrokeGateAngle
        feasible_sub_df = self.df.loc[
            (jerk < 0) & (self.df.StrokeGateAngle < 10) & (angle_change < 0)
        ]
        decel_start_angle = self.calculate_zero_accel_angle(feasible_sub_df)
        return decel_start_angle

    @cached_property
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
        if len(positive_accel) == 0 or len(non_positive_accel) == 0:
            return np.nan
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

    @cached_property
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

    @cached_property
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

    def draw_line_on_graph(self, ax: Axes, x: str, y: str, *, wrap: bool, repeat: int = 1) -> None:
        """Plot line on `ax` showing data in `df` column `x` vs column `y`.
        `wrap` is a flag that when set, connects the first and last points
        otherwise, an additional point is added on the end."""
        unrepeated_xs = self.get_column_values(x)
        repeated_xs = [unrepeated_xs + (unrepeated_xs[-1] + 1) * i for i in range(repeat)]
        xs = np.concat(repeated_xs)
        ys = np.tile(self.get_column_values(y), repeat)
        if wrap:
            extra_x = xs[0]
        else:
            extra_x = xs[-1] + 1
        xs = np.concat([xs, [extra_x]])
        ys = np.concat([ys, [ys[0]]])
        label = textwrap.fill(self.name, width=35)
        ax.plot(xs, ys, label=label)

    @classmethod
    def _draw_graph(
        cls,
        ax: plt.Axes,
        title_mapping: dict[str, str],
        avg_strokes: list[Self],
        config: FigureGraphConfig,
    ) -> None:
        if config.label_x:
            ax.set_xlabel(title_mapping[config.x], fontsize=FONT_SIZE)
        if config.label_y:
            ax.set_ylabel(title_mapping[config.y], fontsize=FONT_SIZE)
        for avg_stroke in avg_strokes:
            avg_stroke.draw_line_on_graph(
                ax=ax, x=config.x, y=config.y, wrap=config.wrap, repeat=config.repeat
            )
        cls._configure_graph_axis(ax)

    @classmethod
    def generate_report_figure(cls, avg_strokes: list[Self]) -> Figure:
        """Generate 2x2 grid of graphs for report.
        The graphs display gate angle and normalized time against speed and acceleration."""

        fig, axs = plt.subplots(
            nrows=(len(cls.GRAPH_CONFIGS)),
            ncols=(len(cls.GRAPH_CONFIGS[0])),
            sharey="row",
        )

        for row, row_configs in enumerate(cls.GRAPH_CONFIGS):
            for col, config in enumerate(row_configs):
                ax: plt.Axes = axs[row, col]
                cls._draw_graph(ax, cls.TITLE_MAPPING, avg_strokes, config)

        [[ax, *_], *_] = axs
        handles, labels = ax.get_legend_handles_labels()

        fig.patch.set_facecolor("white")
        fig.legend(
            handles, labels, loc="upper center", ncol=len(avg_strokes), bbox_to_anchor=(0.5, 0.02)
        )
        fig.tight_layout()

        return fig

    @classmethod
    def _configure_graph_axis(cls, ax: plt.Axes) -> None:
        ax.set_facecolor("white")

        for spine in ax.spines.values():
            spine.set_visible(True)
            spine.set_color("black")
            spine.set_linewidth(1)

        ax.xaxis.set_tick_params(labelbottom=True)
        ax.yaxis.set_tick_params(labelleft=True)
        ax.grid(True, color="lightgray")
