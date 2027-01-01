from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PinUsage:
    pin: int
    line: int
    usage_type: str  # "OUTPUT", "INPUT", "INPUT_PULLUP", "READ", "WRITE", "ANALOG"
    raw_code: str
    symbol: str | None = None


DEFINE_PATTERN = re.compile(r"^\s*#define\s+([A-Za-z_]\w*)\s+(?:GPIO_NUM_)?(\d+)\b")
CONST_PIN_PATTERN = re.compile(
    r"^\s*(?:constexpr|const)\s+(?:int|uint8_t|byte)\s+([A-Za-z_]\w*)\s*=\s*(?:GPIO_NUM_)?(\d+)\s*;"
)
PINMODE_PATTERN = re.compile(
    r"\bpinMode\s*\(\s*([A-Za-z0-9_]+)\s*,\s*(OUTPUT|INPUT_PULLUP|INPUT_PULLDOWN|INPUT)\s*\)"
)
DIGITAL_WRITE_PATTERN = re.compile(r"\bdigitalWrite\s*\(\s*([A-Za-z0-9_]+)\s*,")
DIGITAL_READ_PATTERN = re.compile(r"\bdigitalRead\s*\(\s*([A-Za-z0-9_]+)\s*\)")
ANALOG_READ_PATTERN = re.compile(r"\banalogRead\s*\(\s*([A-Za-z0-9_]+)\s*\)")


def _resolve_pin(token: str, symbols: dict[str, int]) -> tuple[int | None, str | None]:
    if token.isdigit():
        return int(token), None
    if token.startswith("GPIO_NUM_") and token[9:].isdigit():
        return int(token[9:]), token
    if token in symbols:
        return symbols[token], token
    return None, None


def parse_file(file_path: str | Path) -> list[PinUsage]:
    path = Path(file_path)
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()

    symbols: dict[str, int] = {}
    usages: list[PinUsage] = []

    for line in lines:
        stripped = line.split("//", 1)[0]
        if m := DEFINE_PATTERN.match(stripped):
            symbols[m.group(1)] = int(m.group(2))
        elif m := CONST_PIN_PATTERN.match(stripped):
            symbols[m.group(1)] = int(m.group(2))

    for idx, line in enumerate(lines, start=1):
        code = line.split("//", 1)[0].strip()
        if not code:
            continue

        for m in PINMODE_PATTERN.finditer(code):
            pin, sym = _resolve_pin(m.group(1), symbols)
            if pin is not None:
                usages.append(PinUsage(pin, idx, m.group(2), code, sym))

        for m in DIGITAL_WRITE_PATTERN.finditer(code):
            pin, sym = _resolve_pin(m.group(1), symbols)
            if pin is not None:
                usages.append(PinUsage(pin, idx, "WRITE", code, sym))

        for m in DIGITAL_READ_PATTERN.finditer(code):
            pin, sym = _resolve_pin(m.group(1), symbols)
            if pin is not None:
                usages.append(PinUsage(pin, idx, "READ", code, sym))

        for m in ANALOG_READ_PATTERN.finditer(code):
            pin, sym = _resolve_pin(m.group(1), symbols)
            if pin is not None:
                usages.append(PinUsage(pin, idx, "ANALOG", code, sym))

    return usages
