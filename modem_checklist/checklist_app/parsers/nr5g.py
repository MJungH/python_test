from pathlib import Path

from checklist_app.models import FiveGCombinationRow, ParsedCapability, ParsedLine
from checklist_app.parsers.common import find_first_line, read_lines


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _capture_block_at_index(lines: list[str], start_index: int) -> list[str]:
    line = lines[start_index]
    indent = _indent(line)
    block = [line]
    for index in range(start_index + 1, len(lines)):
        next_line = lines[index]
        if not next_line.strip():
            block.append(next_line)
            continue
        if _indent(next_line) <= indent:
            break
        block.append(next_line)
    return block


def _find_line_index(lines: list[str], label: str) -> int:
    for index, line in enumerate(lines):
        if line.strip() == label:
            return index
    raise KeyError(f"Missing line for {label}")


def _find_line_index_startswith(lines: list[str], prefix: str) -> int:
    for index, line in enumerate(lines):
        if line.strip().startswith(prefix):
            return index
    raise KeyError(f"Missing line for {prefix}")


def _direct_child_item_indices(lines: list[str], parent_index: int) -> list[int]:
    parent_indent = _indent(lines[parent_index])
    child_indent = parent_indent + 4
    indices: list[int] = []
    for index in range(parent_index + 1, len(lines)):
        line = lines[index]
        if not line.strip():
            continue
        indent = _indent(line)
        if indent <= parent_indent:
            break
        if indent == child_indent and line.strip().startswith("Item "):
            indices.append(index)
    return indices


def _find_first_value(lines: list[str], prefix: str) -> str | None:
    for line in lines:
        stripped = line.strip()
        if stripped.startswith(prefix):
            remainder = stripped.split(":", 1)[1].strip()
            return remainder.split(" ", 1)[0]
    return None


def _normalise_power_class(raw_value: str | None) -> str:
    if raw_value == "pc1dot5":
        return "pc1.5"
    return raw_value or ""


def _bandwidth_from_token(token: str) -> str:
    return {
        "2000": "20",
        "4000": "40",
        "12c0": "100",
    }.get(token, "")


def _extract_bandwidth(block_lines: list[str], prefix: str) -> str:
    try:
        section_index = _find_line_index(block_lines, prefix)
    except KeyError:
        return ""
    section_indent = _indent(block_lines[section_index])
    for line in block_lines[section_index + 1 :]:
        if not line.strip():
            continue
        if _indent(line) <= section_indent:
            break
        stripped = line.strip()
        if ":" not in stripped:
            continue
        _, raw_value = stripped.split(":", 1)
        token = raw_value.strip().split(" ", 1)[0]
        bandwidth = _bandwidth_from_token(token)
        if bandwidth:
            return bandwidth
    return ""


def _parse_supported_bandwidths(lines: list[str]) -> dict[str, dict[str, str]]:
    section_index = _find_line_index(lines, "supportedBandListNR: 3 items")
    bands: dict[str, dict[str, str]] = {}
    for item_index in _direct_child_item_indices(lines, section_index):
        item_block = _capture_block_at_index(lines, item_index)
        band = _find_first_value(item_block, "bandNR:")
        if band is None:
            continue
        bands[band] = {
            "dl": _extract_bandwidth(item_block, "channelBWs-DL: fr1 (0)"),
            "ul": _extract_bandwidth(item_block, "channelBWs-UL: fr1 (0)"),
        }
    return bands


def _parse_band_entries(item_block: list[str]) -> list[tuple[str, bool]]:
    band_list_index = _find_line_index_startswith(item_block, "bandList:")
    entries: list[tuple[str, bool]] = []
    for band_item_index in _direct_child_item_indices(item_block, band_list_index):
        band_block = _capture_block_at_index(item_block, band_item_index)
        band = _find_first_value(band_block, "bandNR:")
        if band is None:
            continue
        has_ul = any("ca-BandwidthClassUL-NR:" in line for line in band_block)
        entries.append((band, has_ul))
    return entries


def _parse_full_pwr_modes(lines: list[str]) -> dict[int, str]:
    uplink_section_index = _find_line_index(lines, "featureSetsUplink-v1610: 5 items")
    uplink_modes: dict[int, str] = {}
    for item_index in _direct_child_item_indices(lines, uplink_section_index):
        item_number = int(lines[item_index].strip().split()[1])
        item_block = _capture_block_at_index(lines, item_index)
        if any("ul-FullPwrMode1-r16: supported (0)" in line for line in item_block):
            uplink_modes[item_number + 1] = "f1"
        elif any("ul-FullPwrMode-r16: supported (0)" in line for line in item_block):
            uplink_modes[item_number + 1] = "f0"
        else:
            uplink_modes[item_number + 1] = ""

    feature_combo_section_index = _find_line_index(lines, "featureSetCombinations: 7 items")
    combo_modes: dict[int, str] = {}
    for combo_index in _direct_child_item_indices(lines, feature_combo_section_index):
        combo_number = int(lines[combo_index].strip().split()[1])
        combo_block = _capture_block_at_index(lines, combo_index)
        uplink_set_numbers: list[int] = []
        for line in combo_block:
            stripped = line.strip()
            if stripped.startswith("uplinkSetNR:"):
                uplink_set_numbers.append(int(stripped.split(":", 1)[1].strip()))
        selected = next((number for number in uplink_set_numbers if number > 0), 0)
        combo_modes[combo_number] = uplink_modes.get(selected, "")
    return combo_modes


def _parse_combination_rows(lines: list[str]) -> list[FiveGCombinationRow]:
    band_widths = _parse_supported_bandwidths(lines)
    full_pwr_modes = _parse_full_pwr_modes(lines)

    main_section_index = _find_line_index(lines, "supportedBandCombinationList: 7 items")
    larger_section_index = _find_line_index(lines, "supportedBandCombinationList-v1560: 7 items")
    power_section_index = _find_line_index(lines, "supportedBandCombinationList-v1610: 7 items")

    main_items = _direct_child_item_indices(lines, main_section_index)
    larger_items = _direct_child_item_indices(lines, larger_section_index)
    power_items = _direct_child_item_indices(lines, power_section_index)

    rows: list[FiveGCombinationRow] = []
    for position, item_index in enumerate(main_items):
        item_block = _capture_block_at_index(lines, item_index)
        larger_block = _capture_block_at_index(lines, larger_items[position])
        power_block = _capture_block_at_index(lines, power_items[position])

        band_entries = _parse_band_entries(item_block)
        dl_bands = [f"n{band}" for band, _ in band_entries]
        ul_bands = [f"n{band}" for band, has_ul in band_entries if has_ul]
        feature_set_combination = _find_first_value(item_block, "featureSetCombination:")

        power_class = _normalise_power_class(_find_first_value(power_block, "powerClass-v1610:"))
        if not power_class:
            power_class = _normalise_power_class(_find_first_value(item_block, "powerClass-v1530:"))

        rows.append(
            FiveGCombinationRow(
                dl_combination="-".join(dl_bands),
                ul_combination="-".join(ul_bands),
                smaller_scs="o"
                if any("diffNumerologyWithinPUCCH-GroupSmallerSCS: supported (0)" in line for line in item_block)
                else "",
                larger_scs="o"
                if any("diffNumerologyWithinPUCCH-GroupLargerSCS: supported (0)" in line for line in larger_block)
                else "",
                power_class=power_class,
                full_pwr_mode=full_pwr_modes.get(int(feature_set_combination or "0"), ""),
                tag=_find_first_value(item_block, "supportedNumberTAG:") or "",
                ul_cc_values=[band_widths[band]["ul"] for band, has_ul in band_entries if has_ul and band in band_widths],
                dl_cc_values=[band_widths[band]["dl"] for band, _ in band_entries if band in band_widths] + [""],
            )
        )
    return rows


def parse_nr5g_capability(path: Path) -> ParsedCapability:
    lines = read_lines(path)
    items = {
        "pdcch_monitoring": ParsedLine(
            "pdcch_monitoring", find_first_line(lines, "pdcch-MonitoringSingleOccasion:")
        ),
        "pdsch_256qam": ParsedLine("pdsch_256qam", find_first_line(lines, "pdsch-256QAM-FR1:")),
        "pusch_256qam": ParsedLine("pusch_256qam", find_first_line(lines, "pusch-256QAM:")),
        "additional_dmrs_dl_alt": ParsedLine(
            "additional_dmrs_dl_alt", find_first_line(lines, "additionalDMRS-DL-Alt:")
        ),
        "rate_matching_semi_static": ParsedLine(
            "rate_matching_semi_static", find_first_line(lines, "rateMatchingResrcSetSemi-Static:")
        ),
        "rate_matching_lte_crs": ParsedLine(
            "rate_matching_lte_crs", find_first_line(lines, "rateMatchingLTE-CRS:")
        ),
        "ss_sinr_meas": ParsedLine("ss_sinr_meas", find_first_line(lines, "ss-SINR-Meas:")),
        "tag_value": ParsedLine("tag_value", find_first_line(lines, "supportedNumberTAG:")),
        "full_pwr_mode": ParsedLine("full_pwr_mode", find_first_line(lines, "ul-FullPwrMode1-r16:")),
    }
    return ParsedCapability(items=items, combination_rows=_parse_combination_rows(lines))
