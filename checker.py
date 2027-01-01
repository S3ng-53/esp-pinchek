from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from parser import PinUsage


@dataclass
class Issue:
    severity: str  # "ERROR" | "WARN"
    pin: int
    line: int
    rule: str
    message: str


def load_board(board_id: str, boards_dir: str | Path = "boards") -> dict:
    board_path = Path(boards_dir) / f"{board_id}.json"
    if not board_path.exists():
        raise FileNotFoundError(f"Kart bulunamadı: {board_path}")
    return json.loads(board_path.read_text(encoding="utf-8"))


def check_usages(usages: list[PinUsage], board: dict) -> list[Issue]:
    issues: list[Issue] = []
    pins_info: dict[str, dict] = board.get("pins", {})

    pin_symbols: dict[int, set[str]] = {}

    for u in usages:
        pin_key = str(u.pin)
        info = pins_info.get(pin_key, {})

        label = u.symbol or f"raw({u.pin})"
        pin_symbols.setdefault(u.pin, set()).add(label)

        if info.get("flash"):
            issues.append(Issue(
                severity="ERROR",
                pin=u.pin,
                line=u.line,
                rule="FLASH_CONFLICT",
                message=info.get("note", "SPI Flash pini kullanılamaz.")
            ))

        if info.get("psram"):
            issues.append(Issue(
                severity="WARN",
                pin=u.pin,
                line=u.line,
                rule="PSRAM_CONFLICT",
                message=info.get("note", "WROVER/PSRAM modüllerde çakışabilir.")
            ))

        if info.get("input_only"):
            if u.usage_type in ("OUTPUT", "WRITE"):
                issues.append(Issue(
                    severity="ERROR",
                    pin=u.pin,
                    line=u.line,
                    rule="INPUT_ONLY_OUTPUT",
                    message=f"GPIO {u.pin} sadece giriştir; OUTPUT/WRITE yapılamaz."
                ))
            elif u.usage_type in ("INPUT_PULLUP", "INPUT_PULLDOWN"):
                issues.append(Issue(
                    severity="ERROR",
                    pin=u.pin,
                    line=u.line,
                    rule="INPUT_ONLY_NO_PULL",
                    message=f"GPIO {u.pin} dahili pull-up/pull-down direncine sahip değildir."
                ))

        if info.get("strapping"):
            issues.append(Issue(
                severity="WARN",
                pin=u.pin,
                line=u.line,
                rule="STRAPPING_PIN",
                message=info.get("note", "Boot sırasını etkileyen strapping pini.")
            ))

    for pin, syms in pin_symbols.items():
        if len(syms) > 1:
            issues.append(Issue(
                severity="WARN",
                pin=pin,
                line=0,
                rule="DUPLICATE_PIN",
                message=f"GPIO {pin} birden fazla farklı adla kullanılmış: {', '.join(sorted(syms))}"
            ))

    return sorted(issues, key=lambda i: (0 if i.severity == "ERROR" else 1, i.pin, i.line))
