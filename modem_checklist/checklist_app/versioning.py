import re


VERSION_PATTERN = re.compile(
    r"(?<![A-Za-z0-9])(v\d+\.\d+\.\d+)(?![A-Za-z0-9])",
    re.IGNORECASE,
)


def extract_version(text: str) -> str:
    match = VERSION_PATTERN.search(text.strip())
    if not match:
        raise ValueError("Could not extract version from input")
    return match.group(1).lower()
