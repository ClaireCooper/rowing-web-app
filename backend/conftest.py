import os.path

import pandas as pd
import pytest
from strictly_typed_pandas import DataSet

from .avg_stroke import AvgStroke, AvgStrokeSchema
from .gate_data import AperiodicSchema, GateData, PeriodicSchema
from .piece_stats import PieceStats
from .report_info import ReportInfo


@pytest.fixture
def test_folder() -> str:
    return os.path.join(os.path.dirname(__file__), "..", "test_data")


@pytest.fixture
def corrupt_test_folder(test_folder: str) -> str:
    return os.path.join(test_folder, "corrupt")


@pytest.fixture
def cache_test_folder(test_folder: str) -> str:
    return os.path.join(test_folder, "cache")


@pytest.fixture
def test_path(test_folder: str) -> str:
    return os.path.join(test_folder, "test.xlsx")


@pytest.fixture
def extended_test_path(test_folder: str) -> str:
    return os.path.join(test_folder, "test_extended.xlsx")


@pytest.fixture
def gate_data(test_folder: str) -> GateData:
    periodic_df: DataSet[PeriodicSchema] = pd.read_csv(os.path.join(test_folder, "periodic.csv"))  # type: ignore
    aperiodic_df: DataSet[AperiodicSchema] = pd.read_csv(os.path.join(test_folder, "aperiodic.csv"))  # type: ignore
    return GateData(
        periodic=periodic_df, aperiodic=aperiodic_df, name="test_extended (2m-62m)", focus=True
    )


@pytest.fixture
def extended_gate_data(extended_test_path: str) -> GateData:
    return GateData.load_xlsx(extended_test_path)


@pytest.fixture
def piece_stats() -> PieceStats:
    return PieceStats(num_strokes=5.90, distance=59.25, duration=9.98, avg_power=229.6, focus=True)


@pytest.fixture
def extended_piece_stats() -> PieceStats:
    return PieceStats(num_strokes=6.38, distance=64.42, duration=10.8, avg_power=231.4, focus=False)


@pytest.fixture
def avg_stroke(test_folder: str) -> AvgStroke:
    df: DataSet[AvgStrokeSchema] = pd.read_csv(
        os.path.join(test_folder, "avg_stroke.csv"), index_col="NormalizedTime"
    )  # type: ignore
    return AvgStroke(df, duration=1.7, name="test_extended (2m-62m)")


@pytest.fixture
def report_info(
    extended_piece_stats: PieceStats, piece_stats: PieceStats, avg_stroke: AvgStroke
) -> ReportInfo:
    report_info = ReportInfo(
        name="test_extended",
        full_piece_stats=extended_piece_stats,
        focus_stats=piece_stats,
        focus_stroke=avg_stroke,
        focus_distance_range=(2.42, 61.80),
    )
    report_info.focus_stroke.name = "test_extended (2m-62m)"
    return report_info
