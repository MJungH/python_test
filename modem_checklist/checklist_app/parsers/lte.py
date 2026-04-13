from pathlib import Path

from checklist_app.models import ParsedBlock, ParsedLine
from checklist_app.parsers.common import capture_item_block, find_binary_value, find_first_line, read_lines


def parse_lte_capability(path: Path) -> dict[str, ParsedLine | ParsedBlock]:
    lines = read_lines(path)
    return {
        "fgi_r9_fdd": ParsedLine("fgi_r9_fdd", find_binary_value(find_first_line(lines, "featureGroupIndicators:"))),
        "dl_256qam": ParsedLine("dl_256qam", find_first_line(lines, "dl-256QAM-r12: supported (0)")),
        "skip_fallback": ParsedLine("skip_fallback", find_first_line(lines, "skipFallbackCombRequested-r13:")),
        "combo_b41c_b42c_ul_b42c": ParsedBlock("combo_b41c_b42c_ul_b42c", capture_item_block(lines, "Item 4")),
    }
