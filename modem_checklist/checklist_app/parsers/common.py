from pathlib import Path


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8", errors="ignore").splitlines()


def find_first_line(lines: list[str], needle: str) -> str:
    for line in lines:
        if needle in line:
            return line.strip()
    raise KeyError(f"Missing line for {needle}")


def find_binary_value(line: str) -> str:
    start = line.find(",")
    end = line.find("decimal value")
    if start != -1 and end != -1:
        return line[start + 1 : end].strip()
    raise ValueError(f"Could not extract binary value from {line}")


def capture_item_block(lines: list[str], item_label: str) -> str:
    first_block = None
    for index, line in enumerate(lines):
        if line.strip() == item_label:
            indent = len(line) - len(line.lstrip(" "))
            block = [line.strip()]
            for next_line in lines[index + 1 :]:
                if not next_line.strip():
                    break
                next_indent = len(next_line) - len(next_line.lstrip(" "))
                if next_indent <= indent and next_line.strip().startswith("Item "):
                    break
                block.append(next_line.strip())
            block_text = "\n".join(block)
            if "bandEUTRA-r13: 42" in block_text:
                return block_text
            if first_block is None:
                first_block = block_text
    if first_block is not None:
        return first_block
    raise KeyError(f"Missing block for {item_label}")
