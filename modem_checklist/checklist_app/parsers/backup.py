from pathlib import Path

from checklist_app.models import ParsedBlock, ParsedLine
from checklist_app.parsers.common import find_binary_value, find_first_line, read_lines
from checklist_app.parsers.lte import _capture_lte_band_combination


def _optional_line(lines: list[str], needle: str) -> str | None:
    try:
        return find_first_line(lines, needle)
    except KeyError:
        return None


def parse_backup_capability(path: Path) -> dict[str, ParsedLine | ParsedBlock]:
    lines = read_lines(path)
    parsed: dict[str, ParsedLine | ParsedBlock] = {
        "fgi_r9_fdd": ParsedLine("fgi_r9_fdd", find_binary_value(find_first_line(lines, "featureGroupIndicators:"))),
        "dl_256qam": ParsedLine("dl_256qam", find_first_line(lines, "dl-256QAM-r12: supported (0)")),
    }
    for key, needle in (
        ("fgi_r9_add", "featureGroupIndRel9Add-r9:"),
        ("fgi_r10_v1060", "featureGroupIndRel10-r10:"),
        ("ul_64qam", "ul-64QAM-r12:"),
        ("power_class", "ue-PowerClass-N-r13:"),
    ):
        line = _optional_line(lines, needle)
        if line is not None:
            parsed[key] = ParsedLine(key, line)
    try:
        parsed["mimo_ul_r10"] = ParsedLine(
            "mimo_ul_r10", find_first_line(lines, "supportedMIMO-CapabilityUL-r10:")
        )
    except KeyError:
        pass
    try:
        parsed["combo_b41c_b42c_ul_b42c"] = ParsedBlock(
            "combo_b41c_b42c_ul_b42c", _capture_lte_band_combination(lines)
        )
    except KeyError:
        pass
    return parsed
