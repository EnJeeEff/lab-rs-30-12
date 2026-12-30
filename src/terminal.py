"""Text rendering for the terminal interface."""

from .position import FILES, Position


PIECE_LABELS = {
    "♔": "K",
    "♕": "Q",
    "♖": "R",
    "♗": "B",
    "♘": "N",
    "♙": "P",
    "♚": "k",
    "♛": "q",
    "♜": "r",
    "♝": "b",
    "♞": "n",
    "♟": "p",
    None: ".",
}
TURN_LABELS = {"white": "Ход белых", "black": "Ход чёрных"}


def render_board(position: Position) -> str:
    """Return the current position as a board with coordinates and turn."""
    lines = []
    for rank in range(8, 0, -1):
        pieces = (position.board[f"{file}{rank}"] for file in FILES)
        cells = " ".join(PIECE_LABELS[piece] for piece in pieces)
        lines.append(f"{rank} {cells}")
    lines.append("  " + " ".join(FILES))
    lines.append(TURN_LABELS[position.turn])
    return "\n".join(lines)
