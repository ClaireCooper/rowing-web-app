from dataclasses import dataclass

from ..report_info import ReportInfo


@dataclass
class Report:
    report_infos: list[ReportInfo]
