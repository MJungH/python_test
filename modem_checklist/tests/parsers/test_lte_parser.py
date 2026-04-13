from pathlib import Path

from checklist_app.parsers.lte import parse_lte_capability

SAMPLE_PATH = Path(__file__).resolve().parent / "fixtures" / "lte_uecapa.txt"


def test_parse_lte_fgi_and_support_flags() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert parsed["fgi_r9_fdd"].raw_text == "0101 1100  0000 1101  1101 1000  1000 0110"
    assert parsed["dl_256qam"].raw_text == "dl-256QAM-r12: supported (0)"
    assert parsed["skip_fallback"].raw_text == "skipFallbackCombRequested-r13: true (0)"


def test_parse_lte_band_combination_raw_block() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert parsed["combo_b41c_b42c_ul_b42c"].raw_text == (
        "Item 4\n"
        "BandCombinationParameters-r13\n"
        "bandParameterList-r13: 2 items\n"
        "Item 0\n"
        "BandParameters-r13\n"
        "bandEUTRA-r13: 41\n"
        "Item 1\n"
        "BandParameters-r13\n"
        "bandEUTRA-r13: 42"
    )
