import os.path

import pandas as pd
import pytest
from strictly_typed_pandas import DataSet

from .avg_stroke import AvgStroke, AvgStrokeSchema
from .gate_data import AperiodicSchema, GateData, PeriodicSchema
from .piece_summary import PieceSummary


@pytest.fixture
def gate_data() -> GateData:
    test_folder = os.path.join(os.path.dirname(__file__), "..", "test_data")
    periodic_df: DataSet[PeriodicSchema] = pd.read_csv(os.path.join(test_folder, "periodic.csv"))  # type: ignore
    aperiodic_df: DataSet[AperiodicSchema] = pd.read_csv(os.path.join(test_folder, "aperiodic.csv"))  # type: ignore
    return GateData(periodic=periodic_df, aperiodic=aperiodic_df, filename="test.xlsx")


@pytest.fixture
def piece_summary() -> PieceSummary:
    return PieceSummary(num_strokes=5.90, distance=59.25, duration=9.98, avg_power=229.6)


# @pytest.fixture
def avg_stroke() -> AvgStroke:
    test_folder = os.path.join(os.path.dirname(__file__), "..", "test_data")
    df: DataSet[AvgStrokeSchema] = pd.read_csv(
        os.path.join(test_folder, "avg_stroke.csv"), index_col="NormalizedTime"
    )  # type: ignore
    return AvgStroke(df, duration=1.7, filename="test.xlsx")
