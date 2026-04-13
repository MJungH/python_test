from pathlib import Path

from checklist_app.models import ParsedBlock, ParsedLine
from checklist_app.parsers.common import capture_item_block, find_binary_value, find_first_line, read_lines


def _capture_lte_band_combination(lines: list[str]) -> str:
    first_block = None
    for index, line in enumerate(lines):
        if line.strip() == "Item 4":
            indent = len(line) - len(line.lstrip(" "))
            block = [line.strip()]
            for next_line in lines[index + 1 :]:
                if not next_line.strip():
                    break
                next_indent = len(next_line) - len(next_line.lstrip(" "))
                if next_indent <= indent and next_line.strip().startswith("Item "):
                    break
                block.append(next_line.strip())
            block_text = "\n".join(block)
            if "bandEUTRA-r13: 42" in block_text:
                return block_text
            if first_block is None:
                first_block = block_text
    if first_block is not None:
        return first_block
    raise KeyError("Missing block for Item 4")


def parse_lte_capability(path: Path) -> dict[str, ParsedLine | ParsedBlock]:
    lines = read_lines(path)
    return {
        "fgi_r9_fdd": ParsedLine("fgi_r9_fdd", find_binary_value(find_first_line(lines, "featureGroupIndicators:"))),
        "dl_256qam": ParsedLine("dl_256qam", find_first_line(lines, "dl-256QAM-r12: supported (0)")),
        "skip_fallback": ParsedLine("skip_fallback", find_first_line(lines, "skipFallbackCombRequested-r13:")),
        "combo_b41c_b42c_ul_b42c": ParsedBlock("combo_b41c_b42c_ul_b42c", _capture_lte_band_combination(lines)),
    }
