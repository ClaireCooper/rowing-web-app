import os.path

import numpy as np
import pandas as pd
from strictly_typed_pandas import DataSet
import pytest

from .gate_data import AperiodicSchema, GateData, PeriodicSchema


@pytest.fixture
def gate_data() -> GateData:
    test_folder = os.path.join(os.path.dirname(__file__), "..", "test_data")
    periodic_df: DataSet[PeriodicSchema] = pd.read_csv(
        os.path.join(test_folder, "periodic.csv")
    )  # type: ignore
    aperiodic_df: DataSet[AperiodicSchema] = pd.read_csv(
        os.path.join(test_folder, "aperiodic.csv")
    )  # type: ignore
    return GateData(periodic=periodic_df, aperiodic=aperiodic_df)


def test_calculate_strokes(gate_data: GateData):
    expected_num_strokes = 5
    assert expected_num_strokes == gate_data.calculate_strokes()


def test_calculate_distance(gate_data: GateData):
    expected_distance = 59.25
    assert np.isclose(expected_distance, gate_data.calculate_distance(), atol=0.01)


def test_calculate_time(gate_data: GateData):
    expected_time = 9.98
    assert np.isclose(expected_time, gate_data.calculate_time(), atol=0.01)


def test_calculate_power(gate_data: GateData):
    expected_power = 229.6
    assert np.isclose(expected_power, gate_data.calculate_power(), atol=0.1)
