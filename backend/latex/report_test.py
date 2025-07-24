import os.path
import tempfile
import textwrap
from unittest.mock import Mock, patch

from matplotlib.figure import Figure
import pytest

from .graphic import Graphic
from .report import Report
from .table import Table, TableRow


def test_focus_names(report: Report):
    expected_focus_names = ["2m--62m"]
    assert expected_focus_names == report.focus_names


def test_names(report: Report):
    expected_names = [r"test\_\allowbreak{}extended"]
    assert expected_names == report.names


def test_generate_table(report: Report):
    table = report.generate_table()

    expected_table = Table(
        names=[r"test\_\allowbreak{}extended"],
        focus_names=["2m--62m"],
        full_piece_rows=[
            TableRow(r"Distance (m)", ["64"]),
            TableRow(r"Stroke rate (str/min)", ["35.4"]),
            TableRow(r"500m split (m:ss)", ["1:23.8"]),
            TableRow(r"Boat speed (m/s)", ["5.96"]),
            TableRow(r"Distance per stroke (m/str)", ["10.1"]),
            TableRow(r"Crew power (W)", ["231"]),
        ],
        focus_rows=[
            TableRow(r"Stroke rate (str/min)", ["35.5"]),
            TableRow(r"500m split (m:ss)", ["1:24.2"]),
            TableRow(r"Boat speed (m/s)", ["5.94"]),
            TableRow(r"Distance per stroke (m/str)", ["10.0"]),
            TableRow(r"Crew power (W)", ["230"]),
            TableRow(r"Min speed (m/s)", ["4.85"]),
            TableRow(r"Max speed (m/s)", ["6.94"]),
            TableRow(r"Time in deceleration (\%)", ["31"]),
            TableRow(r"Deceleration start angle (deg)", ["-23"]),
            TableRow(r"Angle from catch to acceleration (deg)", ["7"]),
            TableRow(r"Drive time crew range (s)", ["0.90--0.97"]),
            TableRow(r"Recovery time crew range (s)", ["0.73--0.80"]),
        ],
    )

    assert expected_table == table


def test_generate_graphic(report: Report, figure: Figure):
    graphic = report.generate_graphic()
    expected_graphic = Graphic(figure)

    Graphic.assert_equal(expected_graphic, graphic)


def test_to_tex(report: Report):
    temp_handle, temp_filename = tempfile.mkstemp()
    with patch.object(tempfile, "mkstemp", Mock(return_value=(temp_handle, temp_filename))):
        report_tex = report.to_tex()

    expected_tex = textwrap.dedent(r"""
        \documentclass[12pt,a4paper]{article}
        \usepackage[margin=1cm]{geometry}
        \usepackage{booktabs}
        \usepackage{graphicx}
        \usepackage{DejaVuSans}
        \usepackage{array}
        \newcolumntype{P}[1]{>{\centering\arraybackslash\hspace{0pt}}p{#1}}
        \renewcommand*\familydefault{\sfdefault}
        \usepackage[T1]{fontenc}

        \begin{document}
        \pagestyle{empty}
        \centering
        {\LARGE\bfseries Telemetry Comparison} \\
        \vspace{0.5cm}
        \centering
        \begin{tabular}{@{} r P{0.25\linewidth} P{0.25\linewidth} @{}}
        \toprule
        \textbf{Full piece} & \textbf{test\_\allowbreak{}extended} \\
        \midrule
        Distance (m) & 64 \\
        Stroke rate (str/min) & 35.4 \\
        500m split (m:ss) & 1:23.8 \\
        Boat speed (m/s) & 5.96 \\
        Distance per stroke (m/str) & 10.1 \\
        Crew power (W) & 231 \\
        \midrule
        \textbf{Focus} & \textbf{2m--62m} \\
        \midrule
        Stroke rate (str/min) & 35.5 \\
        500m split (m:ss) & 1:24.2 \\
        Boat speed (m/s) & 5.94 \\
        Distance per stroke (m/str) & 10.0 \\
        Crew power (W) & 230 \\
        Min speed (m/s) & 4.85 \\
        Max speed (m/s) & 6.94 \\
        Time in deceleration (\%) & 31 \\
        Deceleration start angle (deg) & -23 \\
        Angle from catch to acceleration (deg) & 7 \\
        Drive time crew range (s) & 0.90--0.97 \\
        Recovery time crew range (s) & 0.73--0.80 \\
        \bottomrule
        \end{tabular}
        \vfill
        \begin{center}
        \includegraphics[height=\dimexpr\textheight-\pagetotal\relax]{boat_race_fig.pdf}
        \end{center}
        \end{document}
    """)
    expected_tex = expected_tex.replace("boat_race_fig.pdf", temp_filename)
    assert expected_tex.strip() == report_tex


def test_report_pdf_filename(report: Report):
    expected_report_name = "Comparison test_extended (2m-62m)"
    report_name = report.pdf_name
    assert expected_report_name == report_name


def test_generate_pdf(report: Report):
    pdf_filename = report.generate_pdf()

    assert pdf_filename.endswith(".pdf")
    assert not pdf_filename.endswith(".pdf.pdf")
    assert os.path.exists(pdf_filename)
    assert os.path.isfile(pdf_filename)
    assert os.path.getsize(pdf_filename) > 0


def test_latex_fails_raises_runtime_error(report: Report):
    with patch.object(Report, "TEMPLATE", "{{"):
        with pytest.raises(RuntimeError, match="Internal server error.*contact"):
            report.generate_pdf()
