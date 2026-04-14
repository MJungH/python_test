from dataclasses import dataclass, field


@dataclass(slots=True)
class ParsedLine:
    key: str
    raw_text: str


@dataclass(slots=True)
class ParsedBlock:
    key: str
    raw_text: str


@dataclass(slots=True)
class SheetResult:
    row_number: int
    verdict: str
    remark: str


@dataclass(slots=True)
class FiveGCombinationRow:
    dl_combination: str
    ul_combination: str
    smaller_scs: str
    larger_scs: str
    power_class: str
    full_pwr_mode: str
    tag: str
    ul_cc_values: list[str] = field(default_factory=list)
    dl_cc_values: list[str] = field(default_factory=list)


@dataclass(slots=True)
class ParsedCapability:
    items: dict[str, ParsedLine | ParsedBlock]
    combination_rows: list[FiveGCombinationRow] = field(default_factory=list)
