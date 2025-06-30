import os.path

import pandas as pd
import pytest
from strictly_typed_pandas import DataSet

from .gate_data import AperiodicSchema, GateData, PeriodicSchema


@pytest.fixture
def gate_data() -> GateData:
    test_folder = os.path.join(os.path.dirname(__file__), "..", "test_data")
    periodic_df: DataSet[PeriodicSchema] = pd.read_csv(os.path.join(test_folder, "periodic.csv"))  # type: ignore
    aperiodic_df: DataSet[AperiodicSchema] = pd.read_csv(os.path.join(test_folder, "aperiodic.csv"))  # type: ignore
    return GateData(periodic=periodic_df, aperiodic=aperiodic_df)
