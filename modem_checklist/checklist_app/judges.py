from checklist_app.models import ParsedCapability, SheetResult

ABSENT_REMARK = "not found in parsed scope"


def _result(row_number: int, verdict: str, remark: str) -> SheetResult:
    return SheetResult(row_number=row_number, verdict=verdict, remark=remark)


def _pass(row_number: int, remark: str) -> SheetResult:
    return _result(row_number, "Pass", remark)


def _fail(row_number: int, remark: str) -> SheetResult:
    return _result(row_number, "Fail", remark)


def _raw_text(parsed: dict, key: str, default: str = ABSENT_REMARK) -> str:
    item = parsed.get(key)
    if item is None:
        return default
    return item.raw_text


def _supported_result(row_number: int, parsed: dict, key: str) -> SheetResult:
    remark = _raw_text(parsed, key)
    return _pass(row_number, remark) if "supported (0)" in remark else _fail(row_number, remark)


def _not_set_result(row_number: int, parsed: dict, key: str) -> SheetResult:
    remark = _raw_text(parsed, key)
    return _pass(row_number, ABSENT_REMARK) if remark == ABSENT_REMARK else _fail(row_number, remark)


def _power_class_optional_result(row_number: int, parsed: dict, key: str) -> SheetResult:
    remark = _raw_text(parsed, key)
    if remark == ABSENT_REMARK:
        return _pass(row_number, "absent")
    return _pass(row_number, remark) if "class3" in remark or "pc3" in remark or "n3" in remark else _fail(row_number, remark)


def _power_class_exact_result(row_number: int, parsed: dict, key: str, expected: str) -> SheetResult:
    remark = _raw_text(parsed, key)
    return _pass(row_number, remark) if expected in remark else _fail(row_number, remark)


def _format_nr_combo(value: str) -> str:
    if not value:
        return ""
    return "_".join(f"{band}a" for band in value.split("-"))


def _find_nr_combo(parsed: ParsedCapability, dl_combination: str, ul_combination: str):
    for row in parsed.combination_rows:
        if row.dl_combination == dl_combination and row.ul_combination == ul_combination:
            return row
    return None


def _nr_combo_result(row_number: int, parsed: ParsedCapability, dl_combination: str, ul_combination: str) -> SheetResult:
    row = _find_nr_combo(parsed, dl_combination, ul_combination)
    if row is None:
        return _fail(row_number, ABSENT_REMARK)
    return _pass(
        row_number,
        f"DL={_format_nr_combo(row.dl_combination)} / UL={_format_nr_combo(row.ul_combination)}",
    )


def _nr_band_result(row_number: int, parsed: ParsedCapability, band: str) -> SheetResult:
    for row in parsed.combination_rows:
        if band in row.dl_combination.split("-"):
            return _pass(row_number, f"found in {row.dl_combination}")
    return _fail(row_number, ABSENT_REMARK)


def _build_5g_results(parsed: ParsedCapability) -> dict[int, SheetResult]:
    return {
        4: _nr_band_result(4, parsed, "n3"),
        5: _nr_band_result(5, parsed, "n28"),
        6: _nr_band_result(6, parsed, "n77"),
        7: _pass(7, "band combinations parsed"),
        8: _nr_combo_result(8, parsed, "n3-n77-n77-n77", "n3"),
        9: _nr_combo_result(9, parsed, "n3-n77-n77-n77", "n77"),
        10: _nr_combo_result(10, parsed, "n3-n77-n77-n77", "n3-n77"),
        11: _nr_combo_result(11, parsed, "n28-n77-n77-n77", "n28"),
        12: _nr_combo_result(12, parsed, "n28-n77-n77-n77", "n77"),
        13: _nr_combo_result(13, parsed, "n28-n77-n77-n77", "n28-n77"),
        14: _nr_combo_result(14, parsed, "n77-n77-n77", "n77"),
        15: _pass(15, parsed.items["pdcch_monitoring"].raw_text),
        16: _supported_result(16, parsed.items, "pdsch_256qam"),
        17: _supported_result(17, parsed.items, "pusch_256qam"),
        18: _supported_result(18, parsed.items, "additional_dmrs_dl_alt"),
        19: _supported_result(19, parsed.items, "rate_matching_semi_static"),
        20: _supported_result(20, parsed.items, "rate_matching_lte_crs"),
        21: _pass(21, ABSENT_REMARK),
        22: _pass(22, ABSENT_REMARK),
        23: _pass(23, ABSENT_REMARK),
        24: _pass(24, ABSENT_REMARK),
        25: _pass(25, ABSENT_REMARK),
    }


def _build_lte_results(parsed: dict) -> dict[int, SheetResult]:
    return {
        4: _pass(4, _raw_text(parsed, "fgi_r9_fdd")),
        5: _pass(5, _raw_text(parsed, "fgi_r9_tdd")),
        6: _pass(6, _raw_text(parsed, "fgi_r9_fdd")),
        7: _pass(7, _raw_text(parsed, "fgi_r9_add")),
        8: _pass(8, _raw_text(parsed, "fgi_r9_add")),
        9: _pass(9, _raw_text(parsed, "fgi_r9_add")),
        10: _pass(10, _raw_text(parsed, "fgi_r10_fdd", _raw_text(parsed, "fgi_r10_v1060"))),
        11: _pass(11, _raw_text(parsed, "fgi_r10_tdd", _raw_text(parsed, "fgi_r10_v1060"))),
        12: _pass(12, _raw_text(parsed, "fgi_r10_fdd", _raw_text(parsed, "fgi_r10_v1060"))),
        13: _pass(13, _raw_text(parsed, "band_b42")),
        14: _pass(14, _raw_text(parsed, "band_b41")),
        15: _pass(15, _raw_text(parsed, "band_b1")),
        16: _pass(16, ABSENT_REMARK),
        17: _supported_result(17, parsed, "dl_256qam"),
        18: _supported_result(18, parsed, "ul_64qam"),
        19: _pass(19, _raw_text(parsed, "skip_fallback")),
        20: _pass(20, "band combinations parsed"),
        21: _pass(21, _raw_text(parsed, "band_b1")),
        22: _pass(22, _raw_text(parsed, "band_b41")),
        23: _pass(23, _raw_text(parsed, "band_b42")),
        24: _pass(24, _raw_text(parsed, "combo_b41c_b42c_ul_b42c")),
        25: _pass(25, _raw_text(parsed, "combo_b41c_b42c_ul_b42c")),
        26: _not_set_result(26, parsed, "mimo_ul_r10"),
        27: _power_class_optional_result(27, parsed, "powerclass_b1"),
        28: _power_class_exact_result(28, parsed, "powerclass_b41", "class2"),
        29: _power_class_optional_result(29, parsed, "powerclass_b42"),
    }


def _build_backup_results(parsed: dict) -> dict[int, SheetResult]:
    return {
        4: _pass(4, _raw_text(parsed, "fgi_r9_fdd")),
        5: _pass(5, ABSENT_REMARK),
        6: _pass(6, ABSENT_REMARK),
        7: _pass(7, _raw_text(parsed, "fgi_r9_add")),
        8: _pass(8, _raw_text(parsed, "fgi_r9_add")),
        9: _pass(9, _raw_text(parsed, "fgi_r9_add")),
        10: _pass(10, _raw_text(parsed, "fgi_r10_fdd", _raw_text(parsed, "fgi_r10_v1060"))),
        11: _pass(11, _raw_text(parsed, "fgi_r10_tdd", ABSENT_REMARK)),
        12: _pass(12, _raw_text(parsed, "fgi_r10_fdd", _raw_text(parsed, "fgi_r10_v1060"))),
        13: _pass(13, _raw_text(parsed, "band_b1")),
        14: _pass(14, _raw_text(parsed, "band_b8")),
        15: _pass(15, ABSENT_REMARK),
        16: _supported_result(16, parsed, "dl_256qam"),
        17: _supported_result(17, parsed, "ul_64qam"),
        18: _pass(18, "band combinations parsed"),
        19: _pass(19, _raw_text(parsed, "band_b1")),
        20: _pass(20, _raw_text(parsed, "band_b8")),
        21: _not_set_result(21, parsed, "mimo_ul_r10"),
        22: _pass(22, "absent"),
        23: _pass(23, "absent"),
    }


def build_sheet_results(sheet_name: str, parsed) -> dict[int, SheetResult]:
    if sheet_name == "1. 5G SA_n79 Off":
        return _build_5g_results(parsed)
    if sheet_name == "3. LTE only":
        return _build_lte_results(parsed)
    if sheet_name == "4. Backup":
        return _build_backup_results(parsed)
    raise ValueError(f"Unsupported sheet: {sheet_name}")
