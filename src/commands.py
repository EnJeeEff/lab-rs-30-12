"""Parse terminal commands and coordinate move notation."""

import re
from dataclasses import dataclass

from .position import FILES


COMMANDS = frozenset({"help", "new", "quit"})
SQUARE = rf"[{FILES}][1-8]"
MOVE_PATTERN = re.compile(rf"({SQUARE})({SQUARE})([qrbn])?")


@dataclass(frozen=True)
class Move:
    source: str
    target: str
    promotion: str | None = None


def parse_command(text: str) -> str | Move:
    """Return a command or move without consulting the board."""
    text = text.strip().lower()
    if not text:
        raise ValueError("Пустой ввод. Введите команду или ход.")
    if text in COMMANDS:
        return text

    match = MOVE_PATTERN.fullmatch(text)
    if match is None:
        raise ValueError(
            "Ожидается команда help, new или quit, либо ход в формате e2e4. "
            "Можно добавить суффикс q, r, b или n, например a7a8q."
        )

    source, target, promotion = match.groups()
    if source == target:
        raise ValueError("Начальное и конечное поля совпадают.")
    return Move(source, target, promotion)
