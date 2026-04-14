from pathlib import Path
from textwrap import dedent

from checklist_app.parsers.common import capture_item_block
from checklist_app.parsers.lte import parse_lte_capability

SAMPLE_PATH = Path(__file__).resolve().parent / "fixtures" / "lte_uecapa.txt"


def test_parse_lte_fgi_and_support_flags() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert parsed["fgi_r9_fdd"].raw_text == "0101 1100  0000 1101  1101 1000  1000 0110"
    assert parsed["dl_256qam"].raw_text == "dl-256QAM-r12: supported (0)"
    assert parsed["skip_fallback"].raw_text == "skipFallbackCombRequested-r13: true (0)"


def test_parse_lte_band_combination_raw_block() -> None:
    parsed = parse_lte_capability(SAMPLE_PATH)
    assert parsed["combo_b41c_b42c_ul_b42c"].raw_text == dedent(
        """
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


def test_capture_item_block_preserves_indentation_and_stops_before_top_level_sibling() -> None:
    lines = [
        "Header",
        "  Item 4",
        "    BandCombinationParameters-r13",
        "TOP_LEVEL_SIBLING: should not be captured",
    ]

    assert capture_item_block(lines, "Item 4") == "  Item 4\n    BandCombinationParameters-r13"


def test_parse_lte_band_combination_raises_when_combo_signature_is_missing(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_missing_combo.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 1 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to raise KeyError for a missing combo signature")


def test_parse_lte_band_combination_selects_the_valid_item4_block(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_multiple_item4.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 1 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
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
    assert parsed["combo_b41c_b42c_ul_b42c"].raw_text == dedent(
        """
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


def test_parse_lte_band_combination_stops_before_top_level_sibling(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_top_level_sibling.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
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
        + "\nTOP_LEVEL_SIBLING: should not be captured\n",
        encoding="utf-8",
    )

    parsed = parse_lte_capability(sample_path)
    assert parsed["combo_b41c_b42c_ul_b42c"].raw_text == dedent(
        """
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
    assert "TOP_LEVEL_SIBLING: should not be captured" not in parsed["combo_b41c_b42c_ul_b42c"].raw_text


def test_parse_lte_band_combination_accepts_realistic_full_block_with_bandwidth_classes(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_realistic_combo.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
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
    assert parsed["combo_b41c_b42c_ul_b42c"].raw_text == dedent(
        """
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


def test_parse_lte_band_combination_rejects_42_only_item4_block(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_42_only.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 1 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 42
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a 42-only Item 4 block")


def test_parse_lte_band_combination_rejects_malformed_item4_block_with_42(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_malformed_42.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 42
                        Item 1
                            BandParameters-r13
                                bandEUTRA-r13: 41
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a malformed Item 4 block containing 42")


def test_parse_lte_band_combination_rejects_41a_42a_item4_block(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_41a_42a.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: a (0)
                        Item 1
                            BandParameters-r13
                                bandEUTRA-r13: 42
                                bandParametersUL-r13
                                    ca-BandwidthClassUL-r10: a (0)
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: a (0)
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a 41A + 42A Item 4 block")


def test_parse_lte_band_combination_rejects_41c_42a_item4_block(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_41c_42a.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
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
                                    ca-BandwidthClassUL-r10: a (0)
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: a (0)
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a 41C + 42A Item 4 block")


def test_parse_lte_band_combination_rejects_41_dl_c_41_ul_a_42_dl_ul_c_item4_block(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_41_dl_c_41_ul_a_42_dl_ul_c.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: c (2)
                                bandParametersUL-r13
                                    ca-BandwidthClassUL-r10: a (0)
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

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a 41 DL c + 41 UL a + 42 DL/UL c Item 4 block")


def test_parse_lte_band_combination_rejects_band41_direct_ul_child_without_class(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_band41_direct_ul_child_without_class.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: c (2)
                                bandParametersUL-r13
                                    nestedContainer-r13: 1 item
                                        placeholder-r13: value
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

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a band 41 direct UL child without a UL class line")


def test_parse_lte_band_combination_rejects_nested_inner_item_before_band41_ul_a(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_nested_inner_item.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    ca-BandwidthClassDL-r13: c (2)
                                nestedContainer-r13: 1 item
                                    Item 0
                                        nestedThing-r13
                                bandParametersUL-r13
                                    ca-BandwidthClassUL-r10: a (0)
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

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject nested inner Item content before band 41 UL a")


def test_parse_lte_band_combination_rejects_nested_band_parameter_list(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_nested_band_parameter_list.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 1 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                nestedContainer-r13: 1 item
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

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a nested bandParameterList inside Item 4")


def test_parse_lte_band_combination_rejects_nested_item4_inside_outer_block(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_nested_item4.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                Item 4
                                    BandCombinationParameters-r13
                                        bandParameterList-r13: 2 items
                                            Item 0
                                                BandParameters-r13
                                                    bandEUTRA-r13: 41
                                            Item 1
                                                BandParameters-r13
                                                    bandEUTRA-r13: 42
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

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a nested Item 4 inside an outer Item 4 block")


def test_parse_lte_band_combination_rejects_nested_ul_dl_class_lines(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_nested_ul_dl_lines.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    nestedContainer-r13: 1 item
                                        ca-BandwidthClassDL-r13: c (2)
                                bandParametersUL-r13
                                    nestedContainer-r13: 1 item
                                        ca-BandwidthClassUL-r10: a (0)
                        Item 1
                            BandParameters-r13
                                bandEUTRA-r13: 42
                                bandParametersUL-r13
                                    nestedContainer-r13: 1 item
                                        ca-BandwidthClassUL-r10: c (2)
                                bandParametersDL-r13
                                    nestedContainer-r13: 1 item
                                        ca-BandwidthClassDL-r13: c (2)
            """
        ).strip()
        + "\n",
        encoding="utf-8",
    )

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject nested UL/DL class lines inside unrelated containers")


def test_parse_lte_band_combination_rejects_nested_ul_subtree_hidden_in_band41(tmp_path: Path) -> None:
    sample_path = tmp_path / "lte_nested_ul_subtree_band41.txt"
    sample_path.write_text(
        dedent(
            """
            featureGroupIndicators: 5c0dd886 [bit length 32, 0101 1100  0000 1101  1101 1000  1000 0110 decimal value 1544411270]
            dl-256QAM-r12: supported (0)
            skipFallbackCombRequested-r13: true (0)
            Item 4
                BandCombinationParameters-r13
                    bandParameterList-r13: 2 items
                        Item 0
                            BandParameters-r13
                                bandEUTRA-r13: 41
                                bandParametersDL-r13
                                    nestedContainer-r13: 1 item
                                        bandParametersUL-r13
                                            ca-BandwidthClassUL-r10: a (0)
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

    try:
        parse_lte_capability(sample_path)
    except KeyError as exc:
        assert "Item 4" in str(exc)
    else:
        raise AssertionError("Expected parse_lte_capability() to reject a nested bandParametersUL-r13 subtree hidden in band 41")
