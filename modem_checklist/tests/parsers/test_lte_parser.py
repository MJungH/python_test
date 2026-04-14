from pathlib import Path
from textwrap import dedent

from checklist_app.parsers.lte import parse_lte_capability

SAMPLE_PATH = Path(__file__).resolve().parent / "fixtures" / "lte_uecapa.txt"


def test_parse_lte_fgi_and_support_flags() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert parsed["fgi_r9_fdd"].raw_text == "0101 1100  0000 1101  1101 1000  1000 0110"
    assert "fgi_r9_add" in parsed
    assert "fgi_r10_v1060" in parsed
    assert parsed["dl_256qam"].raw_text == "dl-256QAM-r12: supported (0)"
    assert "ul_64qam" in parsed
    assert parsed["skip_fallback"].raw_text == "skipFallbackCombRequested-r13: true (0)"


def test_parse_lte_band_combination_raw_block() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert "Item 4" in parsed["combo_b41c_b42c_ul_b42c"].raw_text
    assert "bandEUTRA-r13: 42" in parsed["combo_b41c_b42c_ul_b42c"].raw_text


def test_parse_lte_returns_additional_evidence_keys(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_extra_fields.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            featureGroupIndRel9Add-r9: 0101 1100
            featureGroupIndRel10-r10: 1111 0000
            dl-256QAM-r12: supported (0)
            ul-64QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            ue-PowerClass-N-r13: n3 (2)
            supportedMIMO-CapabilityUL-r10: supported (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: c (2)
                        Item 1
                            BandParameters-r13
                                bandEUTRA-r13: 42
                                bandParametersUL-r13
                                    ca-BandwidthClassUL-r10: c (2)
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: c (2)
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    parsed = parse_lte_capability(sample_path)
    assert parsed["fgi_r9_add"].raw_text == "featureGroupIndRel9Add-r9: 0101 1100"
    assert parsed["fgi_r10_v1060"].raw_text == "featureGroupIndRel10-r10: 1111 0000"
    assert parsed["ul_64qam"].raw_text == "ul-64QAM-r12: supported (0)"
    assert parsed["skip_fallback"].raw_text == "skipFallbackCombRequested-r13: true (0)"
    assert parsed["combo_b41c_b42c_ul_b42c"].raw_text.startswith("Item 4\n    BandCombinationParameters-r13")


def test_parse_lte_prefers_v1060_evidence_when_present(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_v1060.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            featureGroupIndRel10-v1060: 1111 0000
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    parsed = parse_lte_capability(sample_path)

    assert parsed["fgi_r10_v1060"].raw_text == "featureGroupIndRel10-v1060: 1111 0000"
