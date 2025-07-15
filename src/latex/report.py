from dataclasses import dataclass

from ..report_info import ReportInfo


@dataclass
class Report:
    report_infos: list[ReportInfo]

    def focus_names(self) -> list[str]:
        focus_name_template = r"{0}m--{1}m"
        return [
            focus_name_template.format(*report_info.focus_distance_range)
            for report_info in self.report_infos
        ]
