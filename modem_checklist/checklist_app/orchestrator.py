from datetime import datetime
from pathlib import Path

from checklist_app.excel_writer import write_results_workbook
from checklist_app.judges import build_sheet_results
from checklist_app.parsers.backup import parse_backup_capability
from checklist_app.parsers.lte import parse_lte_capability
from checklist_app.parsers.nr5g import parse_nr5g_capability
from checklist_app.versioning import extract_version


def build_output_filename(version_input: str, now: datetime | None = None) -> str:
    now = now or datetime.now()
    version = extract_version(version_input)
    return f"Rudolf_checklist_{version}_{now.strftime('%y%m%d')}.xlsx"


def run_pipeline(
    template_path: Path,
    nr_path: Path,
    lte_path: Path,
    backup_path: Path,
    version_input: str,
    output_path: Path,
) -> None:
    version = extract_version(version_input)
    nr_parsed = parse_nr5g_capability(nr_path)
    lte_parsed = parse_lte_capability(lte_path)
    backup_parsed = parse_backup_capability(backup_path)
    sheet_results = {
        "1. 5G SA_n79 Off": build_sheet_results("1. 5G SA_n79 Off", nr_parsed),
        "3. LTE only": build_sheet_results("3. LTE only", lte_parsed),
        "4. Backup": build_sheet_results("4. Backup", backup_parsed),
    }
    write_results_workbook(
        template_path=template_path,
        output_path=output_path,
        version=version,
        sheet_results=sheet_results,
        nr_rows=nr_parsed.combination_rows,
    )
