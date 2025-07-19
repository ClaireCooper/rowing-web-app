from dataclasses import dataclass
import io
import os.path
import re
from typing import Annotated, Self

import numpy as np
import numpy.typing as npt
import pandas as pd
from scipy.interpolate import CubicSpline
from strictly_typed_pandas import DataSet

from .avg_stroke import AvgStroke
from .piece_stats import PieceStats


class PeriodicSchema:
    Time: int
    GateAngle_1: float
    GateAngle_2: float
    GateAngle_3: float
    GateAngle_4: float
    GateAngle_5: float
    GateAngle_6: float
    GateAngle_7: float
    GateAngle_8: float
    GateForceX_1: float
    GateForceX_2: float
    GateForceX_3: float
    GateForceX_4: float
    GateForceX_5: float
    GateForceX_6: float
    GateForceX_7: float
    GateForceX_8: float
    GateAngleVel_1: float
    GateAngleVel_2: float
    GateAngleVel_3: float
    GateAngleVel_4: float
    GateAngleVel_5: float
    GateAngleVel_6: float
    GateAngleVel_7: float
    GateAngleVel_8: float
    Speed: float
    Distance: float
    Accel: float
    RollAngle: float
    PitchAngle: float
    YawAngle: float
    NormalizedTime: float


class PeriodicSchemaWithStrokeIds(PeriodicSchema):
    StrokeIdx: int


class AperiodicSchema:
    Time: int
    SwivelPower_1: int
    SwivelPower_2: int
    SwivelPower_3: int
    SwivelPower_4: int
    SwivelPower_5: int
    SwivelPower_6: int
    SwivelPower_7: int
    SwivelPower_8: int
    MinAngle_1: float
    MinAngle_2: float
    MinAngle_3: float
    MinAngle_4: float
    MinAngle_5: float
    MinAngle_6: float
    MinAngle_7: float
    MinAngle_8: float
    CatchSlip_1: float
    CatchSlip_2: float
    CatchSlip_3: float
    CatchSlip_4: float
    CatchSlip_5: float
    CatchSlip_6: float
    CatchSlip_7: float
    CatchSlip_8: float
    MaxAngle_1: float
    MaxAngle_2: float
    MaxAngle_3: float
    MaxAngle_4: float
    MaxAngle_5: float
    MaxAngle_6: float
    MaxAngle_7: float
    MaxAngle_8: float
    FinishSlip_1: float
    FinishSlip_2: float
    FinishSlip_3: float
    FinishSlip_4: float
    FinishSlip_5: float
    FinishSlip_6: float
    FinishSlip_7: float
    FinishSlip_8: float
    DriveStartT_1: int
    DriveStartT_2: int
    DriveStartT_3: int
    DriveStartT_4: int
    DriveStartT_5: int
    DriveStartT_6: int
    DriveStartT_7: int
    DriveStartT_8: int
    RowerSwivelPower_1: int
    RowerSwivelPower_2: int
    RowerSwivelPower_3: int
    RowerSwivelPower_4: int
    RowerSwivelPower_5: int
    RowerSwivelPower_6: int
    RowerSwivelPower_7: int
    RowerSwivelPower_8: int
    DriveTime_1: float
    DriveTime_2: float
    DriveTime_3: float
    DriveTime_4: float
    DriveTime_5: float
    DriveTime_6: float
    DriveTime_7: float
    DriveTime_8: float
    RecoveryTime_1: float
    RecoveryTime_2: float
    RecoveryTime_3: float
    RecoveryTime_4: float
    RecoveryTime_5: float
    RecoveryTime_6: float
    RecoveryTime_7: float
    RecoveryTime_8: float
    AngleMaxF_1: float
    AngleMaxF_2: float
    AngleMaxF_3: float
    AngleMaxF_4: float
    AngleMaxF_5: float
    AngleMaxF_6: float
    AngleMaxF_7: float
    AngleMaxF_8: float
    Angle0_7F_1: float
    Angle0_7F_2: float
    Angle0_7F_3: float
    Angle0_7F_4: float
    Angle0_7F_5: float
    Angle0_7F_6: float
    Angle0_7F_7: float
    Angle0_7F_8: float
    WorkPCQ1_1: float
    WorkPCQ1_2: float
    WorkPCQ1_3: float
    WorkPCQ1_4: float
    WorkPCQ1_5: float
    WorkPCQ1_6: float
    WorkPCQ1_7: float
    WorkPCQ1_8: float
    WorkPCQ2_1: float
    WorkPCQ2_2: float
    WorkPCQ2_3: float
    WorkPCQ2_4: float
    WorkPCQ2_5: float
    WorkPCQ2_6: float
    WorkPCQ2_7: float
    WorkPCQ2_8: float
    WorkPCQ3_1: float
    WorkPCQ3_2: float
    WorkPCQ3_3: float
    WorkPCQ3_4: float
    WorkPCQ3_5: float
    WorkPCQ3_6: float
    WorkPCQ3_7: float
    WorkPCQ3_8: float
    WorkPCQ4_1: float
    WorkPCQ4_2: float
    WorkPCQ4_3: float
    WorkPCQ4_4: float
    WorkPCQ4_5: float
    WorkPCQ4_6: float
    WorkPCQ4_7: float
    WorkPCQ4_8: float
    MaxForcePC_1: float
    MaxForcePC_2: float
    MaxForcePC_3: float
    MaxForcePC_4: float
    MaxForcePC_5: float
    MaxForcePC_6: float
    MaxForcePC_7: float
    MaxForcePC_8: float
    Rating: float
    AvgBoatSpeed: float
    StrokeNumber: int
    DistPerStroke: float
    AveragePower: int


class PeriodicSchemaWithStrokeIdsAndAvgGateAngles(PeriodicSchemaWithStrokeIds):
    AvgGateAngle: float


@dataclass(kw_only=True)
class GateData:
    name: str
    periodic: DataSet[PeriodicSchema]
    aperiodic: DataSet[AperiodicSchema]

    @classmethod
    def load_xlsx(cls, filepath: str, name: None | str = None) -> Self:
        """Load `GateData` from Excel spreadsheet exported from PowerLine."""
        if name is None:
            basename = os.path.basename(filepath)
            name, _ = os.path.splitext(basename)

        try:
            df = pd.read_excel(filepath, header=None)
        except ValueError:
            raise pd.errors.ParserError(
                f"Failed to read Excel file '{name}.xlsx'. Please try a different file."
            )
        df = df.dropna(axis="index", how="all")
        text = df.to_csv(header=False, index=False)
        _, *sections = re.split(r"^=====,", text, flags=re.MULTILINE)
        if len(sections) <= 1:
            raise pd.errors.ParserError(f"Missing ===== between sections in '{name}.xlsx'.")

        data = {}
        for section in sections:
            header, body = section.split("\n", maxsplit=1)
            title, number, _ = header.split(",", maxsplit=2)
            match (title, number):
                case ("Aperiodic", "0x800A") | ("Periodic", _):
                    df = cls.load_csv_section(body)
                    data[title] = df

        missing_sections = set()
        if "Periodic" not in data:
            missing_sections.add("Periodic")
        if "Aperiodic" not in data:
            missing_sections.add("Aperiodic (0x800A)")
        clean_data = {title.lower(): cls.clean_section(section) for title, section in data.items()}

        if missing_sections:
            raise pd.errors.ParserError(
                f"Missing section{'s:' if len(missing_sections) > 1 else ''} "
                f"{', '.join(f"'{section}'" for section in sorted(missing_sections))}"
                f" from '{name}.xlsx'. The format may be incorrect."
            )

        return cls(
            **clean_data,  # type: ignore
            name=name,
        )

    @classmethod
    def load_csv_section(cls, body: str) -> pd.DataFrame:
        """Load section of csv data to a dataframe. May raise `ParserError` or `EmptyDataError`."""
        file = io.StringIO(body)
        try:
            df = pd.read_csv(file, low_memory=False, header=[0, 1])
        except (pd.errors.ParserError, pd.errors.EmptyDataError) as e:
            raise e
        df.columns = cls.rename_repeated_columns(df.columns)  # type: ignore
        df = df.dropna(axis="columns", how="all")
        return df

    @classmethod
    def clean_section(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Clean data from .xlsx to be more usable."""
        df = cls.remove_spaces_from_column_names(df)
        df = cls.replace_invalid_characters_in_column_names(df)
        df = cls.renormalize_time(df)
        df = cls.zero_distance(df)
        return df

    @classmethod
    def rename_repeated_columns(cls, multi_index: pd.MultiIndex) -> list[str]:
        """Renames all columns that are repeated across seats to end in `_[seatnumber]`
        and deletes first row."""
        columns = [f"{column}_{seat}" if seat.isdigit() else column for column, seat in multi_index]
        return columns

    @classmethod
    def remove_spaces_from_column_names(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Removes spaces from all column names."""
        return df.rename(columns=lambda column: column.replace(" ", ""))

    @classmethod
    def replace_invalid_characters_in_column_names(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Replaces invalid characters in column names."""
        return df.rename(
            columns=lambda column: column.replace("#", "Number")
            .replace(".", "_")
            .replace("/", "Per"),
        )

    @classmethod
    def renormalize_time(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Update the `NormalizedTime` column to be in range [0, 100]."""
        if "NormalizedTime" in df.columns:
            df.loc[df.NormalizedTime < 0, "NormalizedTime"] += 100
            df = df.dropna(subset="NormalizedTime")
        return df

    @classmethod
    def zero_distance(cls, df: pd.DataFrame) -> pd.DataFrame:
        """Update distance in `Distance` to start at zero."""
        if "Distance" in df.columns:
            df.Distance -= df.loc[0, "Distance"]  # type: ignore
        return df

    @classmethod
    def calculate_strokes_from(cls, df: DataSet[PeriodicSchema]) -> float:
        """Calculates number of strokes for a given `df`."""
        start_offset = 1 - df.loc[0, "NormalizedTime"] / 100
        if start_offset == 1.0:
            start_offset = 0.0
        end_offset = df.iloc[-1]["NormalizedTime"] / 100
        return start_offset + (df.NormalizedTime == 0).sum() - 1 + end_offset

    def calculate_strokes(self) -> float:
        """Calculates number of strokes."""
        return self.calculate_strokes_from(self.periodic)

    def calculate_distance(self) -> float:
        """Calculates distance travelled (in meters)."""
        return self.periodic.Distance.max() - self.periodic.Distance.min()

    @classmethod
    def calculate_duration_from(cls, df: DataSet[PeriodicSchema]) -> float:
        """Calculates the duration (in seconds) for a given `df`."""
        return (df.Time.max() - df.Time.min()) / 1000

    def calculate_duration(self) -> float:
        """Calculates the duration (in seconds)."""
        return self.calculate_duration_from(self.periodic)

    def calculate_power(self) -> float:
        """Calculates the average power (in watts)."""
        return self.aperiodic.AveragePower.mean()

    def trim_to_full_strokes(self) -> DataSet[PeriodicSchema]:
        """Trims periodic data to only include full strokes (returns a view)."""
        start_index = self.periodic.NormalizedTime.eq(0).idxmax()
        end_index = self.periodic.NormalizedTime[::-1].eq(0).idxmax() - 1
        return self.periodic.iloc[start_index : end_index + 1].reset_index(drop=True)

    @classmethod
    def add_stroke_ids(
        cls, periodic_df: DataSet[PeriodicSchema]
    ) -> DataSet[PeriodicSchemaWithStrokeIds]:
        """Add stroke ids to periodic data (modifies `periodic_df`)."""
        new_strokes = periodic_df.NormalizedTime.eq(0)
        stroke_ids = np.cumsum(new_strokes) - 1
        periodic_df["StrokeIdx"] = stroke_ids
        return periodic_df  # type: ignore

    @classmethod
    def interpolate_column[N](
        cls, periodic_df: DataSet[PeriodicSchemaWithStrokeIds], *, column: str
    ) -> Annotated[npt.NDArray[np.float64], (N, 100)]:
        """Interpolate values in `column` to equivalent normalized times on every stroke."""
        time = periodic_df.NormalizedTime + periodic_df.StrokeIdx * 100
        values = periodic_df[column]
        spline = CubicSpline(time, values)
        num_strokes = periodic_df.StrokeIdx.max() + 1
        time_samples = np.arange(100 * num_strokes)
        interpolated_values: np.ndarray = spline(time_samples)
        return interpolated_values.reshape(num_strokes, 100)

    @classmethod
    def avg_interpolated_data[N](
        cls, interpolated_data: Annotated[npt.NDArray[np.float64], (N, 100)]
    ) -> Annotated[npt.NDArray[np.float64], 100]:
        """Average interpolated data across strokes."""
        return interpolated_data.mean(0)

    @classmethod
    def assert_equal(cls, expected_gate_data: Self, actual_gate_data: Self) -> None:
        pd.testing.assert_frame_equal(expected_gate_data.periodic, actual_gate_data.periodic)
        pd.testing.assert_frame_equal(expected_gate_data.aperiodic, actual_gate_data.aperiodic)
        assert expected_gate_data.name == actual_gate_data.name

    def to_piece_stats(self) -> PieceStats:
        """Create summary statistics."""
        return PieceStats(
            num_strokes=self.calculate_strokes(),
            avg_power=self.calculate_power(),
            distance=self.calculate_distance(),
            duration=self.calculate_duration(),
        )

    def to_avg_stroke(self) -> AvgStroke:
        """Create average stroke interpolated across piece."""
        trimmed_df = self.trim_to_full_strokes()
        periodic_df = self.add_stroke_ids(trimmed_df)
        periodic_df["StrokeGateAngle"] = periodic_df.GateAngle_8

        columns = ["StrokeGateAngle", "Speed", "Accel"] + sorted(
            [column for column in trimmed_df.columns if column.startswith("GateAngle_")]
        )
        df_dict = {}
        for column in columns:
            interpolated_column = self.interpolate_column(periodic_df, column=column)
            df_dict[column] = self.avg_interpolated_data(interpolated_column)

        piece_duration = self.calculate_duration_from(trimmed_df)
        num_strokes = self.calculate_strokes_from(trimmed_df)

        avg_stroke_df = pd.DataFrame(df_dict)
        avg_stroke_df.index.rename("NormalizedTime", inplace=True)

        return AvgStroke(
            avg_stroke_df,  # type: ignore
            duration=piece_duration / num_strokes,
            name=self.name,
        )

    @classmethod
    def trim_periodic_to_distance(
        cls, periodic_df: DataSet[PeriodicSchema], *, start_distance: float, end_distance: float
    ) -> DataSet[PeriodicSchema]:
        """Trim `periodic_df` between `start_distance` and `end_distance` (endpoints included)."""
        max_distance = periodic_df.Distance.max()
        if end_distance > max_distance + 1.0:
            raise ValueError(
                "End distance is past the end of the piece. ",
                f"Piece is {max_distance:.1f}m, end distance is {end_distance:.0f}m.",
            )
        return periodic_df.loc[
            (start_distance <= periodic_df.Distance) & (periodic_df.Distance <= end_distance)
        ].reset_index(drop=True)

    @classmethod
    def trim_aperiodic_to_time(
        cls, aperiodic_df: DataSet[AperiodicSchema], *, start_time: float, end_time: float
    ) -> DataSet[AperiodicSchema]:
        """Trim `aperiodic_df` between `start_time` and `end_time` (endpoints included)."""
        return aperiodic_df.loc[
            (start_time <= aperiodic_df.Time) & (aperiodic_df.Time <= end_time)
        ].reset_index(drop=True)

    def trim_to_distance(self, *, start_distance: float, end_distance: float) -> Self:
        """Trim GateData between `start_distance` and `end_distance` (endpoints included)."""
        trimmed_periodic_df = self.trim_periodic_to_distance(
            self.periodic, start_distance=start_distance, end_distance=end_distance
        )
        start_time = trimmed_periodic_df.Time.min()
        end_time = trimmed_periodic_df.Time.max()
        trimmed_aperiodic_df = self.trim_aperiodic_to_time(
            self.aperiodic, start_time=start_time, end_time=end_time
        )
        return type(self)(
            periodic=trimmed_periodic_df,
            aperiodic=trimmed_aperiodic_df,
            name=f"{self.name} ({start_distance:.0f}m-{end_distance:.0f}m)",
        )
