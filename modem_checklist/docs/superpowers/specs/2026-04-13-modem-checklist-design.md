# Modem Checklist Windows App Design

Date: 2026-04-13
Project: `modem_checklist`
Status: Approved for planning

## Goal

Build a Windows desktop app that accepts user-uploaded UE capability text files, compares their parsed contents against the checklist template, writes `Pass/Fail` and raw parsed evidence into the workbook, and saves a new result file with a versioned filename.

## User Workflow

1. User uploads the Excel template workbook.
2. User uploads three UE capability text files:
   - 5G capability text
   - LTE Only capability text
   - Backup capability text
3. User enters either a full FW filename or a version string.
4. App extracts a normalized version such as `v1.02.00`.
5. App parses the uploaded texts.
6. App copies the template, writes results into the target sheets, and saves a new workbook named like `Rudolf_checklist_v1.02.00_260413.xlsx`.

## Technical Approach

Recommended implementation:

- Python
- Tkinter for the Windows GUI
- `openpyxl` for workbook read/write

Why this approach:

- Native enough for a lightweight Windows tool
- Easy to package as a single executable later
- Flexible enough for rule-based parsing and Excel formatting
- Easier to maintain than VBA for 3GPP-style text parsing

## App Inputs

The GUI will collect:

- Excel template workbook path
- 5G UE capability text path
- LTE Only UE capability text path
- Backup UE capability text path
- FW filename or version text
- Output folder

## Output Naming

The app extracts a normalized version token from either:

- a full FW filename such as `sb_rudolf_v1.02.00_single.bin`
- a direct version string such as `v1.02.00`

It then saves a new workbook with this pattern:

- `Rudolf_checklist_v1.02.00_260413.xlsx`

Date format uses `YYMMDD`.

## Workbook Targets

The app updates these sheets:

- `1. 5G SA_n79 Off`
- `3. LTE only`
- `4. Backup`

For all three sheets:

- `E2` is updated with the normalized version
- `Pass/Fail` is written into the existing result column
- `Remark` stores raw parsed evidence, not summarized prose

## Remark Rules

`Remark` must preserve parse evidence in raw form whenever possible.

Examples:

- `dl-256QAM-r12: supported (0)`
- `0101 1100  0000 1101  1101 1000  1000 0110`
- full raw `BandCombinationParameters-r13` block text

If an expected item should be absent:

- missing evidence is acceptable for rules such as `Not set`, `Not support`, or `absent`
- the app can record a plain absence marker such as `not found in parsed scope`

Excel cells that receive multi-line raw text must use wrapped text formatting.

## 5G Sheet Rules

Sheet: `1. 5G SA_n79 Off`

### Existing Checklist Area

The existing checklist rows remain in place.

The app fills:

- `Pass/Fail`
- `Remark`

using parsed values from the uploaded 5G UE capability text.

### CC Information Area

The app uses the existing sheet area starting at `J65` to write parsed 5G band-combination-related data. No separate detail sheet is added.

The target information includes:

- DL CA combination
- UL CA combination
- Smaller SCS
- Larger SCS
- PowerClass
- FullPwrMode
- TAG
- CC bandwidth information

The exact band-combination rendering will be implemented and then reviewed with the user using real outputs.

### 5G Evidence Rules

For 5G checklist items, the parser reads the raw UE capability structure and uses direct evidence where possible.

Examples:

- `pdcch-MonitoringSingleOccasion`
- `pdsch-256QAM-FR1`
- `pusch-256QAM`
- `rateMatchingResrcSetSemi-Static`
- `rateMatchingLTE-CRS`
- raw absence for items expected to be `Not set` or `Not include`

### Smaller SCS

`SmallerSCS` is determined by checking whether the target band combination contains:

- `diffNumerologyWithinPUCCH-GroupSmallerSCS: supported (0)`

from the `supportedBandCombinationList` section.

### Larger SCS

`LargerSCS` is determined by checking whether the target band combination contains:

- `diffNumerologyWithinPUCCH-GroupLargerSCS: supported (0)`

from the `supportedBandCombinationList-v1560` section.

### TAG

`TAG` is determined from the raw evidence:

- `supportedNumberTAG: n2 (0)`

inside the relevant `supportedBandCombinationList` content.

### FullPwrMode

`FullPwrMode` is determined from raw fields such as:

- `ul-FullPwrMode-r16: supported (0)`
- `ul-FullPwrMode1-r16: supported (0)`

### PowerClass and Band Combination

Power class and rendered 5G combinations will be derived from the parsed 3GPP structures already present in the file, then reviewed against actual generated output during implementation validation.

## LTE Only Rules

Sheet: `3. LTE only`

The app keeps the current sheet layout and fills only the existing result cells.

### LTE Evidence Sources

The parser reads evidence such as:

- `featureGroupIndicators`
- `featureGroupIndicators-r9`
- `featureGroupIndRel9Add-r9`
- `featureGroupIndRel10-r10`
- `featureGroupIndRel10-v1060`
- `bandEUTRA-r13`
- `ca-BandwidthClassDL-r13`
- `ca-BandwidthClassUL-r10`
- `skipFallbackCombRequested-r13`
- `dl-256QAM-r12`
- `ul-64QAM-r12`
- `ue-PowerClass-N-r13`

### LTE Pass/Fail Rules

The app compares parsed evidence against the workbook expectations for:

- `FGI-R9`
- `FGI-R9(Add-R9)`
- `FGI-R10(v1060)`
- `Band`
- `WCDMA`
- `dl-256QAM-r12`
- `ul-64QAM-r12`
- `skipFallbackCombRequested`
- `Band Combinations`
- `supportedMIMO-CapabilityUL-r10`
- `PowerClass`

### LTE Remark Rules

`Remark` contains raw parsed evidence.

Examples:

- raw binary FGI text such as `0101 1100  0000 1101  1101 1000  1000 0110`
- raw `BandCombinationParameters-r13` item text for combination rows
- raw single-line evidence such as `skipFallbackCombRequested-r13: true (0)`

## Backup Rules

Sheet: `4. Backup`

The app keeps the current sheet layout and fills only the existing result cells.

### Backup Evidence Sources

The parser reads evidence such as:

- `featureGroupIndicators`
- `featureGroupIndRel9Add-r9`
- `featureGroupIndRel10-r10`
- `bandEUTRA-r13`
- `ca-BandwidthClassDL-r13`
- `ca-BandwidthClassUL-r10`
- `dl-256QAM-r12`
- `ul-64QAM-r12`

### Backup Pass/Fail Rules

The app compares parsed evidence against the workbook expectations for:

- `FGI-R9`
- `FGI-R9(Add-R9)`
- `FGI-R10(v1060)`
- `Band`
- `WCDMA`
- `dl-256QAM-r12`
- `ul-64QAM-r12`
- `Band Combinations`
- `supportedMIMO-CapabilityUL-r10`
- `PowerClass`

### Backup Remark Rules

`Remark` contains raw parsed evidence in the same style as LTE Only.

## Error Handling

The app should fail safely and clearly.

Rules:

- If a required input file is missing, stop before parsing and show a user-facing error.
- If the version string cannot be extracted, stop before saving and ask for corrected input.
- If a single checklist item cannot be parsed, do not abort the whole workbook. Mark that item as failed and record the parse issue in `Remark`.
- If the destination filename already exists, ask before overwriting.

## Internal Structure

Recommended modules:

- `gui`: file upload widgets, version input, execution, save handling
- `parsers`: 5G parser, LTE parser, Backup parser
- `judges`: workbook expectation matching and `Pass/Fail` decisions
- `excel_writer`: workbook loading, cell updates, wrap-text formatting, save logic
- `models`: normalized parsed structures shared between parser and writer

## Testing Strategy

Implementation should include:

- parser tests for 5G, LTE Only, and Backup sample texts
- version extraction tests for both FW filenames and plain version strings
- workbook write tests for:
  - `E2` version update
  - `Pass/Fail` cell writes
  - raw `Remark` text writes
  - wrapped multi-line remark formatting
  - 5G `J65` area writes

Validation must use the supplied sample files in this project folder.

## Scope Guardrails

Included in this project:

- Windows GUI for user uploads
- Rule-based UE capability parsing
- Workbook automation for the three target sheets
- Raw evidence remarks
- Versioned output naming

Not included for the first implementation:

- automatic support for additional checklist sheets
- generalized 3GPP parser for all possible capability files
- cloud upload or server features
- VBA implementation

## Open Review Note

The 5G band-combination rendering logic is intentionally left review-driven: implementation should generate results from real parsed structures, then the output should be reviewed with the user to confirm it matches the expected interpretation.
