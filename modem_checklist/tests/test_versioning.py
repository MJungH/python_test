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
