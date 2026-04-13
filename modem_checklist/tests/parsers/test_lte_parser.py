from pathlib import Path

from checklist_app.parsers.lte import parse_lte_capability

SAMPLE_PATH = Path(__file__).resolve().parents[5] / "modem_checklist" / "lte_uecapa.txt"


def test_parse_lte_fgi_and_support_flags() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert parsed["fgi_r9_fdd"].raw_text == "0101 1100  0000 1101  1101 1000  1000 0110"
    assert parsed["dl_256qam"].raw_text == "dl-256QAM-r12: supported (0)"
    assert parsed["skip_fallback"].raw_text == "skipFallbackCombRequested-r13: true (0)"


def test_parse_lte_band_combination_raw_block() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert "Item 4" in parsed["combo_b41c_b42c_ul_b42c"].raw_text
    assert "bandEUTRA-r13: 42" in parsed["combo_b41c_b42c_ul_b42c"].raw_text
