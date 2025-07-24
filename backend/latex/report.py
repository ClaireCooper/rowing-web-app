from dataclasses import dataclass
from functools import cached_property
from glob import glob
import os
import subprocess
import tempfile
import textwrap
import traceback
from typing import Callable, ClassVar

from ..avg_stroke import AvgStroke
from ..config import logger
from ..piece_stats import PieceStats
from ..report_info import ReportInfo
from .graphic import Graphic
from .table import Table
from .utils import FONT_SIZE, Latex, LatexTemplate, escape_special_characters


@dataclass
class Report:
    report_infos: list[ReportInfo]

    TEMPLATE: ClassVar[LatexTemplate] = textwrap.dedent(r"""
        \documentclass[{font_size}pt,a4paper]{{article}}
        \usepackage[margin=1cm]{{geometry}}
        \usepackage{{booktabs}}
        \usepackage{{graphicx}}
        \usepackage{{DejaVuSans}}
        \usepackage{{array}}
        \newcolumntype{{P}}[1]{{>{{\centering\arraybackslash\hspace{{0pt}}}}p{{#1}}}}
        \renewcommand*\familydefault{{\sfdefault}}
        \usepackage[T1]{{fontenc}}

        \begin{{document}}
        \pagestyle{{empty}}
        \centering
        {{\LARGE\bfseries Telemetry Comparison}} \\
        \vspace{{0.5cm}}
        \centering
        {table}
        \vfill
        {graphic}
        \end{{document}}
    """)

    @cached_property
    def focus_names(self) -> list[Latex]:
        """Focus section names to include in table subheading."""
        focus_name_template = r"{0:.0f}m--{1:.0f}m"
        return [
            focus_name_template.format(*report_info.focus_distance_range)
            for report_info in self.report_infos
        ]

    @cached_property
    def names(self) -> list[Latex]:
        """Filenames to include in table heading."""
        return [escape_special_characters(report_info.name) for report_info in self.report_infos]

    def generate_table(self) -> Table:
        """Generate a `Table` of stats for the report."""
        table = Table(names=self.names, focus_names=self.focus_names)

        full_piece_only_display_info = [
            ("Distance (m)", lambda piece_stats: f"{piece_stats.distance:.0f}")
        ]
        for stat_name, display_stat in full_piece_only_display_info:
            self.add_full_piece_stat(table, stat_name, display_stat)

        shared_display_info = [
            ("Stroke rate (str/min)", lambda piece_stats: f"{piece_stats.stroke_rate:.1f}"),
            (
                "500m split (m:ss)",
                lambda piece_stats: f"{piece_stats.split // 60:.0f}:{piece_stats.split % 60:04.1f}",
            ),
            ("Boat speed (m/s)", lambda piece_stats: f"{piece_stats.boat_speed:.2f}"),
            (
                "Distance per stroke (m/str)",
                lambda piece_stats: f"{piece_stats.distance_per_stroke:.1f}",
            ),
            ("Crew power (W)", lambda piece_stats: f"{piece_stats.avg_power:.0f}"),
        ]
        for stat_name, display_stat in shared_display_info:
            self.add_shared_stat(table, stat_name, display_stat)

        focus_display_info = [
            ("Min speed (m/s)", lambda avg_stroke: f"{avg_stroke.min_speed:.2f}"),
            ("Max speed (m/s)", lambda avg_stroke: f"{avg_stroke.max_speed:.2f}"),
            (
                r"Time in deceleration (\%)",
                lambda avg_stroke: f"{avg_stroke.time_proportion_in_decel * 100:.0f}",
            ),
            (
                "Deceleration start angle (deg)",
                lambda avg_stroke: f"{avg_stroke.decel_start_angle:.0f}",
            ),
            (
                "Angle from catch to acceleration (deg)",
                lambda avg_stroke: f"{avg_stroke.displacement_angle:.0f}",
            ),
            (
                "Drive time crew range (s)",
                lambda avg_stroke: f"{min(avg_stroke.drive_times):.2f}"
                f"--{max(avg_stroke.drive_times):.2f}",
            ),
            (
                "Recovery time crew range (s)",
                lambda avg_stroke: f"{min(avg_stroke.recovery_times):.2f}"
                f"--{max(avg_stroke.recovery_times):.2f}",
            ),
        ]
        for stat_name, display_stat in focus_display_info:
            self.add_focus_stroke_stat(table, stat_name, display_stat)

        return table

    def add_full_piece_stat(
        self, table: Table, stat_name: Latex, display_stat: Callable[[PieceStats], Latex]
    ) -> None:
        """Add summary stat to full piece section of `table`."""
        table.add_full_piece_row(
            stat_name,
            [display_stat(report_info.full_piece_stats) for report_info in self.report_infos],
        )

    def add_focus_stat(
        self, table: Table, stat_name: Latex, display_stat: Callable[[PieceStats], Latex]
    ) -> None:
        """Add summary stat to focus section of `table`."""
        table.add_focus_row(
            stat_name, [display_stat(report_info.focus_stats) for report_info in self.report_infos]
        )

    def add_shared_stat(
        self, table: Table, stat_name: Latex, display_stat: Callable[[PieceStats], Latex]
    ) -> None:
        """Add summary stat to full piece and focus sections of `table`."""
        self.add_full_piece_stat(table, stat_name, display_stat)
        self.add_focus_stat(table, stat_name, display_stat)

    def add_focus_stroke_stat(
        self, table: Table, stat_name: Latex, display_stat: Callable[[AvgStroke], Latex]
    ) -> None:
        """Add stroke stat to focus section of `table`."""
        table.add_focus_row(
            stat_name, [display_stat(report_info.focus_stroke) for report_info in self.report_infos]
        )

    def generate_graphic(self) -> Graphic:
        """Generate a `Graphic` of average strokes to include in report."""
        return Graphic(
            AvgStroke.generate_report_figure(
                [report_info.focus_stroke for report_info in self.report_infos]
            )
        )

    def to_tex(self) -> Latex:
        """Create a LaTeX string for the report."""
        table_tex = self.generate_table().to_tex()
        graphic_tex = self.generate_graphic().to_tex()
        report_tex = self.TEMPLATE.format(table=table_tex, graphic=graphic_tex, font_size=FONT_SIZE)
        return report_tex.strip()

    @cached_property
    def pdf_name(self) -> str:
        """Generate useful name to save report pdf to (excludes file extension)."""
        prefix = "Comparison "
        body = " ".join(report_info.focus_stroke.name for report_info in self.report_infos)
        return prefix + body

    def generate_pdf(self) -> str:
        """Generate pdf file and return the filename."""

        temp_dir = tempfile.mkdtemp()
        temp_tex_handle, temp_tex_filename = tempfile.mkstemp(suffix=".tex", dir=temp_dir)
        with open(temp_tex_handle, "w") as f:
            f.write(self.to_tex())

        command = [
            "pdflatex",
            "-interaction=nonstopmode",
            f"-output-directory={temp_dir}",
            "-jobname",
            self.pdf_name,
            temp_tex_filename,
        ]

        try:
            self.run_latex_command(command)
        finally:
            os.remove(temp_tex_filename)

        filenames = glob(os.path.join(temp_dir, self.pdf_name + ".pdf"))
        if len(filenames) != 1:
            filenames = glob(os.path.join(temp_dir, "*.pdf"))
        if len(filenames) != 1:
            logger.debug(f"Multiple PDFs: {filenames}.")
            raise ValueError("Error generating PDF. Please, check the filenames you used.")
        [filename] = filenames
        logger.debug(f"Generated PDF: '{os.path.basename(filename)}'.")
        return filename

    @classmethod
    def run_latex_command(cls, command: list[str]) -> None:
        """Run a shell command.
        Raises `RuntimeError` if exit code is non-zero."""
        logger.debug(f"Running command: {command}")
        try:
            with subprocess.Popen(command, stdout=subprocess.PIPE) as process:
                if process.stdout is not None:
                    logger.debug(process.stdout.read())
            returned_successfully = process.returncode == 0
        except OSError:
            logger.error(traceback.format_exc())
            returned_successfully = False

        if not returned_successfully:
            raise RuntimeError(
                "Internal server error. Please contact the developers for assistance."
            )
