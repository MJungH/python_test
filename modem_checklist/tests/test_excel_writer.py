from datetime import datetime
from pathlib import Path

from openpyxl import load_workbook

from checklist_app.excel_writer import write_results_workbook
from checklist_app.models import FiveGCombinationRow, SheetResult
from checklist_app.orchestrator import build_output_filename, run_pipeline

TEMPLATE_PATH = Path("c:/python_save/Keyonet/modem_checklist/Rudolf_Check List_V1.11(HPUE on)_241203.xlsx")
SAMPLE_DIR = Path("c:/python_save/Keyonet/modem_checklist")


def test_write_results_workbook_updates_version_and_remark(tmp_path: Path) -> None:
    output = tmp_path / "result.xlsx"

    write_results_workbook(
        template_path=TEMPLATE_PATH,
        output_path=output,
        version="v1.02.00",
        sheet_results={
            "1. 5G SA_n79 Off": {15: SheetResult(15, "Pass", "pdcch-MonitoringSingleOccasion: supported (0)")},
            "3. LTE only": {17: SheetResult(17, "Pass", "dl-256QAM-r12: supported (0)")},
        },
        nr_rows=[],
    )

    wb = load_workbook(output)
    fiveg = wb["1. 5G SA_n79 Off"]
    lte = wb["3. LTE only"]

    assert fiveg["E2"].value == "Rel. Ver.: v1.02.00"
    assert fiveg["E15"].value == "Pass"
    assert fiveg["F15"].value == "pdcch-MonitoringSingleOccasion: supported (0)"
    assert fiveg["F15"].alignment.wrap_text is True
    assert lte["E2"].value == "Rel. Ver.: v1.02.00"
    assert lte["E17"].value == "Pass"
    assert lte["F17"].value == "dl-256QAM-r12: supported (0)"


def test_write_results_workbook_updates_j65_area(tmp_path: Path) -> None:
    output = tmp_path / "result.xlsx"

    write_results_workbook(
        template_path=TEMPLATE_PATH,
        output_path=output,
        version="v1.02.00",
        sheet_results={},
        nr_rows=[
            FiveGCombinationRow(
                dl_combination="n77-n77-n77",
                ul_combination="n77",
                smaller_scs="",
                larger_scs="",
                power_class="pc1.5",
                full_pwr_mode="f1",
                tag="",
                ul_cc_values=["100"],
                dl_cc_values=["100", "100", "100", ""],
            )
        ],
    )

    wb = load_workbook(output)
    sheet = wb["1. 5G SA_n79 Off"]

    assert sheet["J65"].value == "DL"
    assert sheet["K65"].value == "UL"
    assert sheet["J66"].value == "n77-n77-n77"
    assert sheet["K66"].value == "n77"
    assert sheet["Q66"].value == "100"
    assert sheet["S66"].value == "100"


def test_build_output_filename_uses_version_and_date() -> None:
    assert (
        build_output_filename("sb_rudolf_v1.02.00_single.bin", now=datetime(2026, 4, 14, 8, 30, 0))
        == "Rudolf_checklist_v1.02.00_260414.xlsx"
    )


def test_run_pipeline_writes_workbook_from_real_samples(tmp_path: Path) -> None:
    output = tmp_path / "pipeline_result.xlsx"

    run_pipeline(
        template_path=TEMPLATE_PATH,
        nr_path=SAMPLE_DIR / "5G_n79_off_uecapa.txt",
        lte_path=SAMPLE_DIR / "lte_uecapa.txt",
        backup_path=SAMPLE_DIR / "backup_uecapa.txt",
        version_input="v1.02.00",
        output_path=output,
    )

    wb = load_workbook(output)
    assert wb["1. 5G SA_n79 Off"]["E15"].value == "Pass"
    assert wb["3. LTE only"]["F17"].value == "dl-256QAM-r12: supported (0)"
    assert wb["4. Backup"]["E22"].value == "Pass"
