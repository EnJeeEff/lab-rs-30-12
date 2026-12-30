"""Chess board state, independent of input and display."""

from collections.abc import Iterator, Mapping


FILES = "abcdefgh"
EMPTY_RANK = (None,) * len(FILES)
STARTING_RANKS = (
    tuple("♖♘♗♕♔♗♘♖"),
    tuple("♙♙♙♙♙♙♙♙"),
    EMPTY_RANK,
    EMPTY_RANK,
    EMPTY_RANK,
    EMPTY_RANK,
    tuple("♟♟♟♟♟♟♟♟"),
    tuple("♜♞♝♛♚♝♞♜"),
)


class Board(Mapping[str, str | None]):
    """A fixed set of squares whose contents can be changed."""

    def __init__(self) -> None:
        self._squares = {
            f"{file}{rank}": piece
            for rank, pieces in enumerate(STARTING_RANKS, start=1)
            for file, piece in zip(FILES, pieces)
        }

    def __getitem__(self, square: str) -> str | None:
        return self._squares[square]

    def __setitem__(self, square: str, piece: str | None) -> None:
        if square not in self._squares:
            raise KeyError(square)
        self._squares[square] = piece

    def __iter__(self) -> Iterator[str]:
        return iter(self._squares)

    def __len__(self) -> int:
        return len(self._squares)


class Position:
    """The board and side to move for one game."""

    def __init__(self) -> None:
        self.board = Board()
        self.turn = "white"
