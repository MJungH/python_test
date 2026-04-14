from pathlib import Path

from checklist_app.models import ParsedBlock, ParsedLine
from checklist_app.parsers.common import find_binary_value, find_first_line, read_lines


def _capture_item_block_at_index(lines: list[str], start_index: int) -> tuple[list[str], int]:
    line = lines[start_index]
    indent = len(line) - len(line.lstrip(" "))
    block = [line]
    next_index = start_index + 1
    for next_line in lines[start_index + 1 :]:
        if not next_line.strip():
            break
        next_indent = len(next_line) - len(next_line.lstrip(" "))
        if next_indent <= indent and next_line.strip().startswith("Item "):
            break
        block.append(next_line)
        next_index += 1
    return block, next_index


def _iter_item4_blocks(lines: list[str]) -> list[list[str]]:
    blocks: list[list[str]] = []
    for index, line in enumerate(lines):
        if line.strip() == "Item 4":
            block_text, _ = _capture_item_block_at_index(lines, index)
            blocks.append(block_text)
    return blocks


def _find_child_item_indent(lines: list[str], parent_index: int) -> int:
    parent_indent = len(lines[parent_index]) - len(lines[parent_index].lstrip(" "))
    for next_line in lines[parent_index + 1 :]:
        if not next_line.strip():
            break
        if next_line.strip().startswith("Item "):
            child_indent = len(next_line) - len(next_line.lstrip(" "))
            if child_indent > parent_indent:
                return child_indent
    raise ValueError("Missing child item indentation")


def _find_direct_item_index(lines: list[str], start_index: int, label: str, item_indent: int) -> int:
    for index in range(start_index + 1, len(lines)):
        line = lines[index]
        if line.strip() == label and len(line) - len(line.lstrip(" ")) == item_indent:
            return index
    raise ValueError(f"Missing direct child item {label}")


def _find_label_index(lines: list[str], label: str, start_index: int = 0) -> int:
    for index in range(start_index, len(lines)):
        if lines[index].strip() == label:
            return index
    raise ValueError(f"Missing label {label}")


def _has_band_signature(section_lines: list[str], band: str, dl_class: str, ul_class: str | None = None) -> bool:
    stripped_lines = [line.strip() for line in section_lines]
    if "BandParameters-r13" not in stripped_lines:
        return False
    if f"bandEUTRA-r13: {band}" not in stripped_lines:
        return False
    if f"ca-BandwidthClassDL-r13: {dl_class} (2)" not in stripped_lines:
        return False
    if ul_class is None:
        if any(line.startswith("ca-BandwidthClassUL-r10:") for line in stripped_lines):
            return False
    elif f"ca-BandwidthClassUL-r10: {ul_class} (2)" not in stripped_lines:
        return False
    return True


def _is_valid_lte_band_combination(block_lines: list[str]) -> bool:
    if not block_lines or block_lines[0].strip() != "Item 4":
        return False

    try:
        combo_index = _find_label_index(block_lines, "BandCombinationParameters-r13")
        parameter_list_index = _find_label_index(block_lines, "bandParameterList-r13: 2 items", combo_index)
        item_indent = _find_child_item_indent(block_lines, parameter_list_index)
        item0_index = _find_direct_item_index(block_lines, parameter_list_index, "Item 0", item_indent)
        item1_index = _find_direct_item_index(block_lines, item0_index, "Item 1", item_indent)
    except ValueError:
        return False

    if not (combo_index < parameter_list_index < item0_index < item1_index):
        return False

    item0_section = block_lines[item0_index:item1_index]
    item1_section = block_lines[item1_index:]
    return (
        _has_band_signature(item0_section, "41", "c")
        and "ca-BandwidthClassUL-r10: c (2)" not in item0_section
        and _has_band_signature(item1_section, "42", "c", "c")
    )


def _capture_lte_band_combination(lines: list[str]) -> str:
    for block_lines in _iter_item4_blocks(lines):
        if _is_valid_lte_band_combination(block_lines):
            return "\n".join(line.strip() for line in block_lines)
    raise KeyError("Missing block for Item 4")


def parse_lte_capability(path: Path) -> dict[str, ParsedLine | ParsedBlock]:
    lines = read_lines(path)
    return {
        "fgi_r9_fdd": ParsedLine("fgi_r9_fdd", find_binary_value(find_first_line(lines, "featureGroupIndicators:"))),
        "dl_256qam": ParsedLine("dl_256qam", find_first_line(lines, "dl-256QAM-r12: supported (0)")),
        "skip_fallback": ParsedLine("skip_fallback", find_first_line(lines, "skipFallbackCombRequested-r13:")),
        "combo_b41c_b42c_ul_b42c": ParsedBlock("combo_b41c_b42c_ul_b42c", _capture_lte_band_combination(lines)),
    }
