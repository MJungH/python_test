from dataclasses import dataclass
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

from checklist_app.orchestrator import build_output_filename, run_pipeline


@dataclass(slots=True)
class AppState:
    template_path: str = ""
    nr_path: str = ""
    lte_path: str = ""
    backup_path: str = ""
    version_input: str = ""
    output_dir: str = ""


def run_app() -> None:
    state = AppState()
    root = tk.Tk()
    root.title("Modem Checklist")
    root.geometry("760x320")

    entries: dict[str, tk.Entry] = {}

    def choose_file(field: str, title: str, filetypes: list[tuple[str, str]]) -> None:
        selected = filedialog.askopenfilename(title=title, filetypes=filetypes)
        if selected:
            entries[field].delete(0, tk.END)
            entries[field].insert(0, selected)

    def choose_folder() -> None:
        selected = filedialog.askdirectory(title="Select output folder")
        if selected:
            entries["output_dir"].delete(0, tk.END)
            entries["output_dir"].insert(0, selected)

    def submit() -> None:
        state.template_path = entries["template_path"].get().strip()
        state.nr_path = entries["nr_path"].get().strip()
        state.lte_path = entries["lte_path"].get().strip()
        state.backup_path = entries["backup_path"].get().strip()
        state.version_input = entries["version_input"].get().strip()
        state.output_dir = entries["output_dir"].get().strip()

        try:
            output_name = build_output_filename(state.version_input)
            output_path = Path(state.output_dir) / output_name
            if output_path.exists():
                overwrite = messagebox.askyesno("Overwrite", f"{output_name} already exists. Overwrite?")
                if not overwrite:
                    return
            run_pipeline(
                template_path=Path(state.template_path),
                nr_path=Path(state.nr_path),
                lte_path=Path(state.lte_path),
                backup_path=Path(state.backup_path),
                version_input=state.version_input,
                output_path=output_path,
            )
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
        else:
            messagebox.showinfo("Done", f"Saved to {output_path}")

    field_specs = [
        ("template_path", "Excel template"),
        ("nr_path", "5G UE capability"),
        ("lte_path", "LTE UE capability"),
        ("backup_path", "Backup UE capability"),
        ("version_input", "FW filename or version"),
        ("output_dir", "Output folder"),
    ]

    for row_index, (field, label_text) in enumerate(field_specs):
        tk.Label(root, text=label_text, anchor="w").grid(row=row_index, column=0, sticky="w", padx=8, pady=6)
        entry = tk.Entry(root, width=72)
        entry.grid(row=row_index, column=1, sticky="ew", padx=8, pady=6)
        entries[field] = entry

    tk.Button(
        root,
        text="Browse",
        command=lambda: choose_file("template_path", "Select checklist template", [("Excel workbook", "*.xlsx")]),
    ).grid(row=0, column=2, padx=8)
    tk.Button(
        root,
        text="Browse",
        command=lambda: choose_file("nr_path", "Select 5G capability text", [("Text file", "*.txt")]),
    ).grid(row=1, column=2, padx=8)
    tk.Button(
        root,
        text="Browse",
        command=lambda: choose_file("lte_path", "Select LTE capability text", [("Text file", "*.txt")]),
    ).grid(row=2, column=2, padx=8)
    tk.Button(
        root,
        text="Browse",
        command=lambda: choose_file("backup_path", "Select Backup capability text", [("Text file", "*.txt")]),
    ).grid(row=3, column=2, padx=8)
    tk.Button(root, text="Browse", command=choose_folder).grid(row=5, column=2, padx=8)
    tk.Button(root, text="Run", command=submit).grid(row=6, column=1, sticky="e", padx=8, pady=12)

    root.columnconfigure(1, weight=1)
    root.mainloop()
