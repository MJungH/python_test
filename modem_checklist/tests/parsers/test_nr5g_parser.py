from pathlib import Path

from checklist_app.parsers.nr5g import parse_nr5g_capability

SAMPLE_PATH = Path("c:/python_save/Keyonet/modem_checklist/5G_n79_off_uecapa.txt")


def test_parse_5g_core_lines() -> None:
    parsed = parse_nr5g_capability(SAMPLE_PATH)

    assert parsed.items["pdcch_monitoring"].raw_text == "pdcch-MonitoringSingleOccasion: supported (0)"
    assert parsed.items["pdsch_256qam"].raw_text == "pdsch-256QAM-FR1: supported (0)"
    assert parsed.items["pusch_256qam"].raw_text == "pusch-256QAM: supported (0)"
    assert parsed.items["tag_value"].raw_text == "supportedNumberTAG: n2 (0)"


def test_parse_5g_combination_rows() -> None:
    parsed = parse_nr5g_capability(SAMPLE_PATH)

    first_row = parsed.combination_rows[0]
    assert first_row.dl_combination == "n77-n77-n77"
    assert first_row.ul_combination == "n77"
    assert first_row.smaller_scs == ""
    assert first_row.larger_scs == ""
    assert first_row.power_class == "pc1.5"
    assert first_row.full_pwr_mode == "f1"
    assert first_row.tag == ""
    assert first_row.ul_cc_values == ["100"]
    assert first_row.dl_cc_values == ["100", "100", "100", ""]
