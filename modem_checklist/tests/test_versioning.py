import runpy

from checklist_app.versioning import extract_version


def test_extract_version_from_fw_filename() -> None:
    assert extract_version("sb_rudolf_v1.02.00_single.bin") == "v1.02.00"


def test_extract_version_from_plain_version() -> None:
    assert extract_version("v1.02.00") == "v1.02.00"


def test_extract_version_rejects_invalid_input() -> None:
    try:
        extract_version("rudolf_single.bin")
    except ValueError as exc:
        assert "version" in str(exc).lower()
    else:
        raise AssertionError("ValueError was not raised")


def test_extract_version_rejects_suffix_miss() -> None:
    try:
        extract_version("v1.02.00beta")
    except ValueError as exc:
        assert "version" in str(exc).lower()
    else:
        raise AssertionError("ValueError was not raised")


def test_extract_version_rejects_embedded_miss() -> None:
    try:
        extract_version("abcv1.02.00xyz")
    except ValueError as exc:
        assert "version" in str(exc).lower()
    else:
        raise AssertionError("ValueError was not raised")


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
