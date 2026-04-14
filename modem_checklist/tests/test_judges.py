from pathlib import Path

from checklist_app.judges import build_sheet_results
from checklist_app.parsers.backup import parse_backup_capability
from checklist_app.parsers.lte import parse_lte_capability
from checklist_app.parsers.nr5g import parse_nr5g_capability

ROOT_SAMPLE_DIR = Path("c:/python_save/Keyonet/modem_checklist")


def test_build_lte_results_returns_raw_remark_text_and_required_rows() -> None:
    parsed = parse_lte_capability(ROOT_SAMPLE_DIR / "lte_uecapa.txt")

    results = build_sheet_results("3. LTE only", parsed)

    assert set(range(4, 30)).issubset(results)
    assert results[17].verdict == "Pass"
    assert results[17].remark == "dl-256QAM-r12: supported (0)"
    assert "Item 4" in results[25].remark
    assert "class2" in results[28].remark


def test_build_backup_results_handles_absent_powerclass_and_required_rows() -> None:
    parsed = parse_backup_capability(ROOT_SAMPLE_DIR / "backup_uecapa.txt")

    results = build_sheet_results("4. Backup", parsed)

    assert set(range(4, 24)).issubset(results)
    assert results[20].verdict == "Pass"
    assert results[20].remark
    assert results[22].verdict == "Pass"
    assert results[22].remark == "absent"
    assert results[23].remark == "absent"


def test_build_5g_results_returns_raw_remark_text_and_required_rows() -> None:
    parsed = parse_nr5g_capability(ROOT_SAMPLE_DIR / "5G_n79_off_uecapa.txt")

    results = build_sheet_results("1. 5G SA_n79 Off", parsed)

    assert set(range(4, 26)).issubset(results)
    assert results[14].verdict == "Pass"
    assert results[15].remark == "pdcch-MonitoringSingleOccasion: supported (0)"
    assert results[19].remark == "rateMatchingResrcSetSemi-Static: supported (0)"
    assert results[21].remark == "not found in parsed scope"
    assert results[25].remark == "not found in parsed scope"
