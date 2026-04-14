from pathlib import Path

from checklist_app.models import ParsedBlock, ParsedLine
from checklist_app.parsers.common import (
    capture_lte_band_combination,
    find_binary_value,
    find_binary_value_or_line,
    find_first_available_line,
    find_first_line,
    read_lines,
)


def _optional_line(lines: list[str], needle: str) -> str | None:
    try:
        return find_first_line(lines, needle)
    except KeyError:
        return None


def parse_lte_capability(path: Path) -> dict[str, ParsedLine | ParsedBlock]:
    lines = read_lines(path)
    parsed: dict[str, ParsedLine | ParsedBlock] = {
        "fgi_r9_fdd": ParsedLine("fgi_r9_fdd", find_binary_value(find_first_line(lines, "featureGroupIndicators:"))),
        "dl_256qam": ParsedLine("dl_256qam", find_first_line(lines, "dl-256QAM-r12: supported (0)")),
        "skip_fallback": ParsedLine("skip_fallback", find_first_line(lines, "skipFallbackCombRequested-r13:")),
    }
    for key, line, binary_mode in (
        ("fgi_r9_tdd", _optional_line(lines, "featureGroupIndicators-r9:"), True),
        ("fgi_r9_add", _optional_line(lines, "featureGroupIndRel9Add-r9:"), True),
        ("fgi_r10_fdd", _optional_line(lines, "featureGroupIndRel10-r10:"), True),
        ("fgi_r10_tdd", _optional_line(lines, "featureGroupIndRel10-v1060:"), True),
        (
            "fgi_r10_v1060",
            find_first_available_line(lines, ("featureGroupIndRel10-v1060:", "featureGroupIndRel10-r10:")),
            True,
        ),
        ("ul_64qam", _optional_line(lines, "ul-64QAM-r12:"), False),
        ("band_b1", _optional_line(lines, "bandEUTRA: 1"), False),
        ("band_b41", _optional_line(lines, "bandEUTRA: 41"), False),
        ("band_b42", _optional_line(lines, "bandEUTRA: 42"), False),
        ("powerclass_b41", _optional_line(lines, "ue-PowerClass-N-r13: class2 (1)"), False),
        ("mimo_ul_r10", _optional_line(lines, "supportedMIMO-CapabilityUL-r10:"), False),
    ):
        if line is not None:
            parsed[key] = ParsedLine(key, find_binary_value_or_line(line) if binary_mode else line)
    try:
        parsed["combo_b41c_b42c_ul_b42c"] = ParsedBlock(
            "combo_b41c_b42c_ul_b42c", capture_lte_band_combination(lines)
        )
    except KeyError:
        pass
    return parsed
