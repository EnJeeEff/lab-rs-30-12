import re
import unittest
from importlib import import_module
from importlib.util import find_spec

from src.position import Position


class TestTerminalBoard(unittest.TestCase):
    """CH-02: текстовое представление позиции для игрока."""

    def setUp(self):
        self.assertIsNotNone(
            find_spec("src.terminal"),
            "CH-02: отсутствует модуль src.terminal с render_board(position)",
        )
        terminal = import_module("src.terminal")
        self.render_board = getattr(terminal, "render_board", None)
        self.assertTrue(callable(self.render_board), "CH-02: отсутствует render_board")

    def read_ranks(self, output):
        self.assertIsInstance(output, str)
        rows = []
        files_visible = False
        for line in output.splitlines():
            # Пробелы и рамки не влияют на порядок координат и клеток.
            compact = re.sub(r"[\s|+:─-╿-]", "", line)
            if compact.lower() == "abcdefgh":
                files_visible = True
            row = re.fullmatch(r"([1-8])?([KQRBNPkqrbnp.]{8})([1-8])?", compact)
            if row:
                left, cells, right = row.groups()
                if left and right:
                    self.assertEqual(left, right, f"Несогласованные метки: {line!r}")
                rows.append((left or right, cells))

        self.assertTrue(files_visible, f"Не видны координаты a–h:\n{output}")
        self.assertEqual(
            [rank for rank, _ in rows],
            list("87654321"),
            f"Горизонтали должны идти от 8 к 1:\n{output}",
        )
        return dict(rows)

    def assert_side_to_move(self, output, side):
        names = {
            "white": r"\b(?:whites?|бел(?:ые|ых|ым|ыми))\b",
            "black": r"\b(?:blacks?|ч[её]рн(?:ые|ых|ым|ыми))\b",
        }
        color_name = "(?:" + "|".join(names.values()) + ")"
        # Распознаём объявление хода, а не произвольное упоминание цвета.
        declaration = re.compile(
            rf"""^\s*(?:
                (?: (?:сейчас\s+)? (?:текущий\s+)? (?:ход(?:ят|ит)?|очередь(?:\s+хода)?)
                  | (?:current\s+)? (?:turn|(?:side\s+)?to\s+move)
                )\b\s*[:=–—-]?\s*(?:(?:у|за)\s+)?{color_name}
              | (?:it(?:\s+is|['’]s)\s+)?{color_name}(?:['’]s)?\s+
                (?:turn|(?:is\s+)?to\s+move|moves|ход(?:ят|ит|ить))\b
            )""",
            re.IGNORECASE | re.VERBOSE,
        )
        indicated_sides = [
            color
            for line in output.splitlines()
            if declaration.match(line)
            for color, pattern in names.items()
            if re.search(pattern, line, re.IGNORECASE)
        ]
        self.assertEqual(
            indicated_sides, [side],
            f"Ожидалось ровно одно указание очереди хода ({side}):\n{output}",
        )

    def test_starting_board_shows_coordinates_pieces_and_white_turn(self):
        output = self.render_board(Position())
        ranks = self.read_ranks(output)

        self.assertEqual(
            ranks,
            {
                "8": "rnbqkbnr",
                "7": "pppppppp",
                "6": "........",
                "5": "........",
                "4": "........",
                "3": "........",
                "2": "PPPPPPPP",
                "1": "RNBQKBNR",
            },
        )
        self.assert_side_to_move(output, "white")

    def test_rerender_after_e2_e4_shows_black_turn_without_mutation(self):
        position = Position()
        before = (dict(position.board), position.turn)
        starting_output = self.render_board(position)
        self.assertEqual((dict(position.board), position.turn), before)
        starting_ranks = self.read_ranks(starting_output)
        self.assertEqual(starting_ranks["2"][4], "P")
        self.assertEqual(starting_ranks["4"][4], ".")
        self.assert_side_to_move(starting_output, "white")

        position.board["e4"] = position.board["e2"]
        position.board["e2"] = None
        position.turn = "black"
        before = (dict(position.board), position.turn)
        output = self.render_board(position)

        self.assertEqual((dict(position.board), position.turn), before)
        ranks = self.read_ranks(output)
        self.assertEqual(ranks["2"][4], ".")
        self.assertEqual(ranks["4"][4], "P")
        self.assert_side_to_move(output, "black")

        position.turn = "white"
        before = (dict(position.board), position.turn)
        white_output = self.render_board(position)

        self.assertEqual((dict(position.board), position.turn), before)
        self.assertEqual(self.read_ranks(white_output), ranks)
        self.assertNotEqual(white_output, output)
        self.assert_side_to_move(white_output, "white")

    def test_asymmetric_corners_show_a8_top_left_and_h1_bottom_right(self):
        position = Position()
        for square in position.board:
            position.board[square] = None
        position.board["a8"] = "♖"
        position.board["c5"] = "♝"
        position.board["h1"] = "♞"

        ranks = self.read_ranks(self.render_board(position))

        self.assertEqual(ranks["8"], "R.......")
        self.assertEqual(ranks["5"], "..b.....")
        self.assertEqual(ranks["1"], ".......n")
