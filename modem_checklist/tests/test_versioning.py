from checklist_app.versioning import extract_version


def test_imports_project_modules() -> None:
    assert callable(extract_version)
