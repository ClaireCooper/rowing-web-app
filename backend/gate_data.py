from dataclasses import dataclass
import inspect
import io
import os.path
import re
from typing import Annotated, Self

import numpy as np
import numpy.typing as npt
import pandas as pd
from pandas.core.dtypes.common import is_float_dtype, is_integer_dtype, is_numeric_dtype
from scipy.interpolate import CubicSpline
from strictly_typed_pandas import DataSet

from . import cache_utils, config
from .avg_stroke import AvgStroke
from .config import logger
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
    Speed: float
    Distance: float
    Accel: float
    NormalizedTime: float


class PeriodicSchemaWithStrokeIds(PeriodicSchema):
    StrokeIdx: int


class AperiodicSchema:
    Time: int
    AveragePower: float


class PeriodicSchemaWithStrokeIdsAndAvgGateAngles(PeriodicSchemaWithStrokeIds):
    AvgGateAngle: float


@dataclass(kw_only=True)
class GateData:
    name: str
    periodic: DataSet[PeriodicSchema]
    aperiodic: DataSet[AperiodicSchema]
    focus: bool

    def __post_init__(self) -> None:
        if "OriginalNormalizedTime" in self.periodic.columns and np.any(
            (self.periodic.OriginalNormalizedTime < -50)
            | (self.periodic.OriginalNormalizedTime > 50)
        ):
            raise ValueError(
                "Out of bounds values found in 'NormalizedTime' column "
                f"in section 'Periodic' of '{self.name}.xlsx'. "
                "NormalizedTime must be between -50 and 50."
            )

        for attr, schema in [("aperiodic", AperiodicSchema), ("periodic", PeriodicSchema)]:
            annotations = inspect.get_annotations(schema)
            expected_columns = annotations.keys()
            df = getattr(self, attr)
            missing_columns = [column for column in expected_columns if column not in df.columns]
            if missing_columns:
                raise AttributeError(
                    f"Missing column{'s:' if len(missing_columns) > 1 else ''} "
                    f"{', '.join(f"'{column}'" for column in sorted(missing_columns))} "
                    f"in {attr.title()} section of '{self.name}.xlsx'. The format may be incorrect."
                )
            df = df[expected_columns]
            df = df.dropna(how="any", axis="index")

            for column, data_type in annotations.items():
                missing_type = None
                match data_type:
                    case t if t is int:
                        if not is_integer_dtype(df[column]):
                            missing_type = "integers"
                    case t if t is float:
                        if not is_numeric_dtype(df[column]):
                            missing_type = "decimals"
                        elif not is_float_dtype(df[column]):
                            df = df.assign(**{column: df[column].astype(float)})
                if missing_type is not None:
                    raise ValueError(
                        f"Invalid data in '{column}' column in '{attr.title()}' "
                        f"section of '{self.name}.xlsx'. "
                        f"All values in the '{column}' column should be {missing_type}."
                    )
            setattr(self, attr, df)

            differences = df.Time.iloc[1:].values - df.Time.iloc[:-1].values
            if np.any(differences <= 0):
                raise ValueError(
                    "Invalid values found in 'Time' column in section "
                    f"'{attr.title()}' of '{self.name}.xlsx'. "
                    "Values must be increasing."
                )
        logger.debug(f"Created {type(self)}: {self}.")

    @classmethod
    def periodic_cache_name(cls, hash: str) -> str:
        return os.path.join(config.UPLOAD_FOLDER, f"{hash}_periodic.csv")

    @classmethod
    def aperiodic_cache_name(cls, hash: str) -> str:
        return os.path.join(config.UPLOAD_FOLDER, f"{hash}_aperiodic.csv")

    @classmethod
    def load_cache(cls, file_hash: str, name: str) -> None | Self:
        try:
            cached_periodic: DataSet[PeriodicSchema] = pd.read_csv(  # type: ignore
                cls.periodic_cache_name(file_hash)
            )
            cached_aperiodic: DataSet[AperiodicSchema] = pd.read_csv(  # type: ignore
                cls.aperiodic_cache_name(file_hash)
            )
        except FileNotFoundError:
            logger.debug(f"Cache miss for file with name: {name!r} and hash: {file_hash!r}.")
            return None
        else:
            logger.debug(f"Cache hit for file with name: {name!r} and hash: {file_hash!r}.")
            return cls(periodic=cached_periodic, aperiodic=cached_aperiodic, name=name, focus=False)

    def save_cache(self, hash: str) -> None:
        self.aperiodic.to_csv(self.aperiodic_cache_name(hash))
        self.periodic.to_csv(self.periodic_cache_name(hash))
        logger.debug(f"Cached file with hash: {hash!r}.")

    @classmethod
    def load_hash(cls, file_hash: str, name: str) -> Self:
        gate_data = cls.load_cache(file_hash, name=name)
        if gate_data is None:
            raise ValueError(
                f"Error uploading '{name}.xlsx'. "
                "Please, try again (or email the developers or repeated failure)."
            )
        return gate_data

    @classmethod
    def load_xlsx(cls, filepath: str, name: None | str = None) -> Self:
        """Load `GateData` from Excel spreadsheet exported from PowerLine."""
        if name is None:
            basename = os.path.basename(filepath)
            name, _ = os.path.splitext(basename)

        file_hash = cache_utils.hash_file(filepath)
        cached_gate_data = cls.load_cache(file_hash, name=name)
        if cached_gate_data is not None:
            return cached_gate_data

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
                    logger.debug(f"Loaded {title} section with {len(df)} rows.")

        missing_sections = set()
        if "Periodic" not in data:
            missing_sections.add("Periodic")
        if "Aperiodic" not in data:
            missing_sections.add("Aperiodic (0x800A)")
        clean_data = {title.lower(): cls.clean_section(section) for title, section in data.items()}

        if missing_sections:
            raise pd.errors.ParserError(
                f"Missing section{'s:' if len(missing_sections) > 1 else ''} "
                f"{', '.join(f"'{section}'" for section in sorted(missing_sections))} "
                f" from '{name}.xlsx'. The format may be incorrect."
            )

        gate_data = cls(
            **clean_data,  # type: ignore
            name=name,
            focus=False,
        )
        gate_data.save_cache(file_hash)

        return gate_data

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
            df["OriginalNormalizedTime"] = df.NormalizedTime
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
        logger.debug(f"Averaging over {end_index + 1 - start_index} strokes.")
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
            focus=self.focus,
        )

    def to_avg_stroke(self) -> AvgStroke:
        """Create average stroke interpolated across piece."""
        trimmed_df = self.trim_to_full_strokes()
        if len(trimmed_df) < 2:
            raise ValueError("Focus section too short to plot graphs.")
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
            focus=True,
        )
