from .gate_data import GateData


def test_gate_data_to_avg_stroke(gate_data: GateData):
    average_stroke = gate_data.to_avg_stroke()
    assert 100 == len(average_stroke.df)
    assert {"StrokeGateAngle", "Speed", "Accel"} == set(average_stroke.df.columns)
    assert list(range(100)) == list(average_stroke.df.index)
