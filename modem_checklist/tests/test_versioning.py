import runpy

from checklist_app.versioning import extract_version


def test_imports_project_modules() -> None:
    assert callable(extract_version)


def test_extract_version_accepts_string_input() -> None:
    assert extract_version("  v1.02.00  ") == "v1.02.00"


def test_main_module_runs_bootstrap_entry_point(monkeypatch) -> None:
    from checklist_app import gui

    calls = []

    def fake_run_app() -> None:
        calls.append(True)

    monkeypatch.setattr(gui, "run_app", fake_run_app)

    runpy.run_module("checklist_app.main", run_name="__main__")

    assert calls == [True]


def test_run_app_emits_bootstrap_signal(capsys) -> None:
    from checklist_app.gui import run_app

    run_app()

    assert capsys.readouterr().out.strip() == "Modem checklist GUI bootstrap stub"
