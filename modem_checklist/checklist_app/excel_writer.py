from pathlib import Path

from openpyxl import load_workbook
from openpyxl.styles import Alignment

from checklist_app.models import FiveGCombinationRow, SheetResult


def _write_version_cells(workbook, version: str) -> None:
    for sheet_name in ("1. 5G SA_n79 Off", "3. LTE only", "4. Backup"):
        workbook[sheet_name]["E2"] = f"Rel. Ver.: {version}"


def _write_sheet_results(workbook, sheet_results: dict[str, dict[int, SheetResult]]) -> None:
    for sheet_name, results in sheet_results.items():
        sheet = workbook[sheet_name]
        for row_number, result in results.items():
            sheet[f"E{row_number}"] = result.verdict
            sheet[f"F{row_number}"] = result.remark
            sheet[f"F{row_number}"].alignment = Alignment(wrap_text=True, vertical="top")


def _write_nr_headers(sheet) -> None:
    headers = {
        "J65": "DL",
        "K65": "UL",
        "L65": "SmallerSCS",
        "M65": "LargerSCS",
        "N65": "PC",
        "O65": "ul-FullPwr",
        "P65": "TAG",
    }
    for cell, value in headers.items():
        sheet[cell] = value


def _write_nr_rows(sheet, nr_rows: list[FiveGCombinationRow]) -> None:
    current_row = 66
    for row in nr_rows:
        sheet[f"J{current_row}"] = row.dl_combination
        sheet[f"K{current_row}"] = row.ul_combination
        sheet[f"L{current_row}"] = row.smaller_scs
        sheet[f"M{current_row}"] = row.larger_scs
        sheet[f"N{current_row}"] = row.power_class
        sheet[f"O{current_row}"] = row.full_pwr_mode
        sheet[f"P{current_row}"] = row.tag
        for offset, value in enumerate(row.ul_cc_values, start=17):
            sheet.cell(row=current_row, column=offset, value=value)
        for offset, value in enumerate(row.dl_cc_values, start=19):
            sheet.cell(row=current_row, column=offset, value=value)
        current_row += 1


def write_results_workbook(
    template_path: Path,
    output_path: Path,
    version: str,
    sheet_results: dict[str, dict[int, SheetResult]],
    nr_rows: list[FiveGCombinationRow],
) -> None:
    workbook = load_workbook(template_path)
    _write_version_cells(workbook, version)
    _write_sheet_results(workbook, sheet_results)
    nr_sheet = workbook["1. 5G SA_n79 Off"]
    _write_nr_headers(nr_sheet)
    _write_nr_rows(nr_sheet, nr_rows)
    workbook.save(output_path)
