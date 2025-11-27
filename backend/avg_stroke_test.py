from unittest.mock import patch

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pytest

from .avg_stroke import AvgStroke
from .gate_data import GateData


def test_gate_data_to_avg_stroke(gate_data: GateData, avg_stroke: AvgStroke):
    AvgStroke.assert_equal(avg_stroke, gate_data.to_avg_stroke())


def test_min_speed(avg_stroke: AvgStroke):
    expected_min_speed = 4.85
    assert np.isclose(expected_min_speed, avg_stroke.min_speed, atol=0.01)


def test_max_speed(avg_stroke: AvgStroke):
    expected_max_speed = 6.94
    assert np.isclose(expected_max_speed, avg_stroke.max_speed, atol=0.01)


def test_time_proportion_in_decel(avg_stroke: AvgStroke):
    expected_time_proportion_in_decel = 0.31
    assert np.isclose(
        expected_time_proportion_in_decel, avg_stroke.time_proportion_in_decel, atol=0.01
    )


def test_decel_start_angle(avg_stroke: AvgStroke):
    expected_decel_start_angle = -23.24
    assert np.isclose(expected_decel_start_angle, avg_stroke.decel_start_angle, atol=0.01)


@pytest.mark.parametrize(
    "df, expected_angle",
    [
        (
            pd.DataFrame(columns=["StrokeGateAngle", "Accel"], data=[[-10.0, -1.0], [10.0, 1.0]]),
            0.0,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"],
                data=[[-15.0, -2.0], [-10.0, -1.0], [10.0, 1.0], [12, 1.3]],
            ),
            0.0,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"],
                data=[[10.0, 1.0], [-10.0, -0.5], [-11.0, 0.5]],
            ),
            -10.5,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"], data=[[-10.0, -1.0], [6.0, 0.0], [10.0, 1.0]]
            ),
            6.0,
        ),
        (
            pd.DataFrame(
                columns=["StrokeGateAngle", "Accel"],
                data=[[-11.0, 0.5], [10.0, 1.0], [-10.0, -0.5]],
            ),
            -10.5,
        ),
    ],
)
def test_calculate_zero_accel_angle(df: pd.DataFrame, expected_angle: float):
    zero_angle = AvgStroke.calculate_zero_accel_angle(df)  # type: ignore
    assert np.isclose(expected_angle, zero_angle, atol=0.01)


def test_displacement_angle(avg_stroke: AvgStroke):
    expected_displacement_angle = 7.39
    assert np.isclose(expected_displacement_angle, avg_stroke.displacement_angle, atol=0.01)


def test_drive_time(avg_stroke: AvgStroke):
    expected_drive_times = [0.97, 0.95, 0.97, 0.95, 0.94, 0.90, 0.92, 0.92]
    assert np.allclose(expected_drive_times, avg_stroke.drive_times, atol=0.01)


def test_recovery_time(avg_stroke: AvgStroke):
    expected_recovery_times = [0.73, 0.75, 0.73, 0.75, 0.77, 0.80, 0.78, 0.78]
    assert np.allclose(expected_recovery_times, avg_stroke.recovery_times, atol=0.01)


@pytest.mark.parametrize(
    "column",
    [
        "Speed",
        "StrokeGateAngle",
    ],
)
def test_get_column_values(avg_stroke: AvgStroke, column: str):
    column_values = avg_stroke.get_column_values(column)
    assert isinstance(column_values, np.ndarray)
    pd.testing.assert_series_equal(
        avg_stroke.df[column],
        pd.Series(column_values, index=avg_stroke.df.index, name=column),
    )


def test_get_index_column_values(avg_stroke: AvgStroke):
    column_values = avg_stroke.get_column_values("NormalizedTime")
    assert isinstance(column_values, np.ndarray)
    np.testing.assert_array_equal(column_values, avg_stroke.df.index)


def test_draw_no_loop_graph(avg_stroke: AvgStroke):
    fig, ax = plt.subplots(1, 1)
    avg_stroke.draw_line_on_graph(ax=ax, x="NormalizedTime", y="Speed", wrap=False)
    [line] = ax.get_lines()
    xdata = np.array(line.get_xdata())
    ydata = np.array(line.get_ydata())
    np.testing.assert_array_equal(xdata, np.arange(101))
    assert ydata[0] == ydata[-1]
    assert line.get_label() == avg_stroke.name.split(".")[0]


def test_draw_repeated_graph(avg_stroke: AvgStroke):
    fig, ax = plt.subplots(1, 1)
    avg_stroke.draw_line_on_graph(ax=ax, x="NormalizedTime", y="Speed", wrap=False, repeat=3)
    [line] = ax.get_lines()
    xdata = np.array(line.get_xdata())
    ydata = np.array(line.get_ydata())
    np.testing.assert_array_equal(xdata, np.arange(301))
    assert ydata[0] == ydata[-1]
    np.testing.assert_array_equal(ydata[:100], ydata[100:200])
    np.testing.assert_array_equal(ydata[100:200], ydata[200:300])
    assert line.get_label() == avg_stroke.name.split(".")[0]


def test_generate_loop_graph(avg_stroke: AvgStroke):
    fig, ax = plt.subplots(1, 1)
    avg_stroke.draw_line_on_graph(ax=ax, x="StrokeGateAngle", y="Accel", wrap=True)
    [line] = ax.get_lines()
    xdata = np.array(line.get_xdata())
    ydata = np.array(line.get_ydata())
    assert len(xdata) == 101
    assert len(ydata) == 101
    assert xdata[0] == xdata[-1]
    assert ydata[0] == ydata[-1]
    assert line.get_label() == avg_stroke.name.split(".")[0]


def test_generate_figure(avg_stroke: AvgStroke):
    draw_line_on_graph = avg_stroke.draw_line_on_graph
    call_history = []

    def draw_line_on_graph_mock(ax, x: str, y: str, *, wrap: bool, repeat: int) -> None:
        call_history.append(dict(x=x, y=y, wrap=wrap, repeat=repeat))
        return draw_line_on_graph(ax, x, y, wrap=wrap, repeat=repeat)

    with patch.object(avg_stroke, "draw_line_on_graph", draw_line_on_graph_mock):
        fig = AvgStroke.generate_report_figure([avg_stroke])

    assert len(call_history) == 4
    assert dict(x="NormalizedTime", y="Accel", wrap=False, repeat=1) in call_history
    assert dict(x="NormalizedTime", y="Speed", wrap=False, repeat=3) in call_history
    assert dict(x="StrokeGateAngle", y="Accel", wrap=True, repeat=1) in call_history
    assert dict(x="StrokeGateAngle", y="Speed", wrap=True, repeat=1) in call_history
    assert fig.axes[0].get_xlabel() == ""
    assert fig.axes[0].get_ylabel() == "Acceleration (m/s²)"
    assert fig.axes[1].get_xlabel() == ""
    assert fig.axes[1].get_ylabel() == ""
    assert fig.axes[2].get_xlabel() == "Stroke Gate Angle (deg)"
    assert fig.axes[2].get_ylabel() == "Speed (m/s)"
    assert fig.axes[3].get_xlabel() == "Normalized Time (%)"
    assert fig.axes[3].get_ylabel() == ""


def test_empty_avg_stroke_raises_value_error():
    with pytest.raises(ValueError, match="short"):
        AvgStroke(
            df=pd.DataFrame(),  # type: ignore
            duration=0.0,
            name="Stroke",
        )


def test_raises_value_error_when_too_short(extended_gate_data: GateData):
    gate_data = extended_gate_data
    focus_gate_data = gate_data.trim_to_distance(start_distance=0.0, end_distance=16.0)
    with pytest.raises(ValueError, match=r"too short"):
        focus_gate_data.to_avg_stroke()
