from dataclasses import dataclass

from ..report_info import ReportInfo


@dataclass
class Report:
    report_infos: list[ReportInfo]

    def focus_names(self) -> list[str]:
        """Focus section names to include in table subheading."""
        focus_name_template = r"{0}m--{1}m"
        return [
            focus_name_template.format(*report_info.focus_distance_range)
            for report_info in self.report_infos
        ]

    def names(self) -> list[str]:
        """Filenames to include in table heading."""
        return [report_info.name for report_info in self.report_infos]
