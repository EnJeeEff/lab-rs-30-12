import unittest
from importlib import import_module
from importlib.util import find_spec


class TestStartingPosition(unittest.TestCase):
    """CH-01: Position() exposes a square-keyed board and the side to move."""

    def setUp(self):
        self.assertIsNotNone(
            find_spec("src.position"),
            "CH-01: отсутствует модуль модели позиции src.position",
        )
        module = import_module("src.position")
        self.assertTrue(hasattr(module, "Position"), "CH-01: отсутствует Position")
        self.position_type = module.Position

    def test_starting_board_and_white_to_move(self):
        position = self.position_type()
        ranks = (
            "♖♘♗♕♔♗♘♖",  # 1
            "♙♙♙♙♙♙♙♙",
            "........",
            "........",
            "........",
            "........",
            "♟♟♟♟♟♟♟♟",
            "♜♞♝♛♚♝♞♜",  # 8
        )
        expected_board = {
            f"{file}{rank}": None if piece == "." else piece
            for rank, row in enumerate(ranks, start=1)
            for file, piece in zip("abcdefgh", row)
        }
        self.assertEqual(dict(position.board), expected_board)
        self.assertEqual(position.turn, "white")

    def test_corner_squares_and_independent_positions(self):
        first = self.position_type()
        second = self.position_type()
        self.assertIn("a1", first.board)
        self.assertIn("h8", first.board)
        original_second = dict(second.board)
        self.assertEqual(first.board["e2"], "♙")
        self.assertIsNone(first.board["e4"])
        self.assertEqual(original_second["e2"], "♙")
        self.assertIsNone(original_second["e4"])

        first.board["e4"] = first.board["e2"]
        first.board["e2"] = None

        self.assertIsNone(first.board["e2"])
        self.assertEqual(first.board["e4"], "♙")
        self.assertEqual(dict(second.board), original_second)

    def test_rejects_out_of_board_coordinates(self):
        board = self.position_type().board
        for square in ("a0", "i1"):
            with self.subTest(square=square):
                with self.assertRaises(KeyError):
                    _ = board[square]
