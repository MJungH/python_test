from pathlib import Path

from checklist_app.models import ParsedBlock, ParsedLine
from checklist_app.parsers.common import find_binary_value, find_first_line, read_lines


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _capture_item_block_at_index(lines: list[str], start_index: int) -> tuple[list[str], int]:
    line = lines[start_index]
    indent = _indent(line)
    block = [line]
    next_index = start_index + 1
    for index in range(start_index + 1, len(lines)):
        next_line = lines[index]
        if not next_line.strip():
            block.append(next_line)
            next_index = index + 1
            continue
        next_indent = _indent(next_line)
        if next_indent <= indent:
            break
        block.append(next_line)
        next_index = index + 1
    return block, next_index


def _iter_item4_blocks(lines: list[str]) -> list[list[str]]:
    blocks: list[list[str]] = []
    for index, line in enumerate(lines):
        if line.strip() == "Item 4" and _indent(line) == 0:
            block_text, _ = _capture_item_block_at_index(lines, index)
            blocks.append(block_text)
    return blocks


def _find_direct_child_label_index(
    lines: list[str], parent_index: int, label: str, start_index: int | None = None
) -> int:
    parent_indent = _indent(lines[parent_index])
    search_start = parent_index + 1 if start_index is None else start_index
    child_indent: int | None = None
    for next_line in lines[parent_index + 1 :]:
        if not next_line.strip():
            continue
        child_indent = _indent(next_line)
        break
    if child_indent is None:
        raise ValueError(f"Missing label {label}")
    for index in range(search_start, len(lines)):
        next_line = lines[index]
        if not next_line.strip():
            continue
        next_indent = _indent(next_line)
        if next_indent <= parent_indent:
            break
        if next_indent == child_indent and next_line.strip() == label:
            return index
    raise ValueError(f"Missing label {label}")


def _direct_child_block(
    lines: list[str], parent_index: int, label: str, start_index: int | None = None
) -> list[str]:
    child_index = _find_direct_child_label_index(lines, parent_index, label, start_index=start_index)
    return _capture_item_block_at_index(lines, child_index)[0]


def _contains_ul_related_descendant(lines: list[str]) -> bool:
    return any(
        line.strip() == "bandParametersUL-r13" or line.strip().startswith("ca-BandwidthClassUL-r10:")
        for line in lines[1:]
    )


def _has_band_signature(section_lines: list[str], band: str, dl_class: str, ul_class: str | None = None) -> bool:
    if not section_lines or section_lines[0].strip() != "BandParameters-r13":
        return False
    try:
        _find_direct_child_label_index(section_lines, 0, f"bandEUTRA-r13: {band}")
        dl_section = _direct_child_block(section_lines, 0, "bandParametersDL-r13")
        _find_direct_child_label_index(dl_section, 0, f"ca-BandwidthClassDL-r13: {dl_class} (2)")
    except ValueError:
        return False
    if ul_class is None:
        return not _contains_ul_related_descendant(section_lines)
    try:
        ul_section = _direct_child_block(section_lines, 0, "bandParametersUL-r13")
        _find_direct_child_label_index(ul_section, 0, f"ca-BandwidthClassUL-r10: {ul_class} (2)")
    except ValueError:
        return False
    return True


def _is_valid_lte_band_combination(block_lines: list[str]) -> bool:
    if not block_lines or block_lines[0].strip() != "Item 4":
        return False
    if any(line.strip() == "Item 4" for line in block_lines[1:]):
        return False

    try:
        combo_index = _find_direct_child_label_index(block_lines, 0, "BandCombinationParameters-r13")
        parameter_list_index = _find_direct_child_label_index(
            block_lines, combo_index, "bandParameterList-r13: 2 items"
        )
        item0_index = _find_direct_child_label_index(block_lines, parameter_list_index, "Item 0")
        item1_index = _find_direct_child_label_index(
            block_lines, parameter_list_index, "Item 1", start_index=item0_index + 1
        )
        item0_band_index = _find_direct_child_label_index(block_lines, item0_index, "BandParameters-r13")
        item1_band_index = _find_direct_child_label_index(block_lines, item1_index, "BandParameters-r13")
    except ValueError:
        return False

    if not (combo_index < parameter_list_index < item0_index < item1_index):
        return False

    parameter_list_indent = _indent(block_lines[parameter_list_index])
    direct_child_labels: list[str] = []
    for line in block_lines[parameter_list_index + 1 :]:
        if not line.strip():
            continue
        child_indent = _indent(line)
        if child_indent <= parameter_list_indent:
            break
        if child_indent == parameter_list_indent + 4:
            direct_child_labels.append(line.strip())
    if direct_child_labels != ["Item 0", "Item 1"]:
        return False

    item0_section = block_lines[item0_band_index:item1_index]
    item1_section = block_lines[item1_band_index:]
    return (
        _has_band_signature(item0_section, "41", "c")
        and _has_band_signature(item1_section, "42", "c", "c")
    )


def _capture_lte_band_combination(lines: list[str]) -> str:
    for block_lines in _iter_item4_blocks(lines):
        if _is_valid_lte_band_combination(block_lines):
            return "\n".join(block_lines)
    raise KeyError("Missing block for Item 4")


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
    for key, needle in (
        ("fgi_r9_add", "featureGroupIndRel9Add-r9:"),
        ("fgi_r10_v1060", "featureGroupIndRel10-r10:"),
        ("ul_64qam", "ul-64QAM-r12:"),
    ):
        line = _optional_line(lines, needle)
        if line is not None:
            parsed[key] = ParsedLine(key, line)
    try:
        parsed["combo_b41c_b42c_ul_b42c"] = ParsedBlock(
            "combo_b41c_b42c_ul_b42c", _capture_lte_band_combination(lines)
        )
    except KeyError:
        pass
    return parsed
