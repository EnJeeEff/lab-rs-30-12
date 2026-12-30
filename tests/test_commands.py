import re
import unittest
from importlib import import_module
from importlib.util import find_spec


# Распознаём смысловые признаки, а не конкретный текст или язык сообщения.
EMPTY_INPUT = (
    r"пуст\w*\s+(?:ввод\w*|строк\w*|команд\w*)|"
    r"(?:ввод|строка|команда)\s+пуст\w*|"
    r"ничего не введено|не введен[аоы]?\s+(?:команд\w*|ход\w*|текст\w*)|"
    r"(?:нет|отсутств\w*)\s+(?:ввода|команд\w*)|"
    r"введите\s+(?:команд\w*|ход\w*)|"
    r"\b(?:empty|blank|missing|no)\s+(?:input|command|move|line|string)\b|"
    r"\b(?:input|command|move)\s+(?:is\s+)?(?:empty|blank|missing|required)\b|"
    r"\benter\s+(?:a\s+)?(?:command|move)\b"
)
SAME_SQUARE = (
    r"совпада\w*|совпадение\s+полей|одинаков\w*|то\s+же\s+поле|ту\s+же\s+клетку|"
    r"должн\w*\s+(?:быть\s+разн\w*|различаться)|"
    r"\bsame\s+(?:square|cell|coordinates?)\b|"
    r"\b(?:source|target|squares?|coordinates?)\b.*"
    r"\b(?:identical|equal|the same|must differ|must be different|cannot match)\b"
)
FORMAT_HINT = (
    r"(?:формат\w*|пример\w*|например|ожида\w*|"
    r"\b(?:format|example|expected|like)\b).{0,35}"
    r"\b[a-h][1-8][a-h][1-8][qrbn]?\b|"
    r"\b(?:two|2)\s+(?:squares?|coordinates?)\b|"
    r"(?:две|два|2)\s+(?:координат\w*|пол[яе])|"
    r"\b(?:four|4)\b.{0,30}\b(?:char\w*|digits?|letters?)\b|"
    r"(?:четыре|4)\s+символ\w*"
)
BAD_COORDINATE = (
    r"(?:пол[еяй]|клетк\w*|координат\w*|вертикал\w*|горизонтал\w*|"
    r"\b(?:square|cell|coordinate|file|rank)s?\b).{0,30}"
    r"(?:неверн\w*|недопустим\w*|не существ\w*|invalid|out of|outside)|"
    r"(?:неверн\w*|недопустим\w*|некорректн\w*|invalid|bad|unknown).{0,30}"
    r"(?:пол[еяй]|клетк\w*|координат\w*|вертикал\w*|горизонтал\w*|"
    r"\b(?:square|cell|coordinate|file|rank)s?\b)|"
    r"(?:за пределами|вне) доски|\b(?:outside|off)\s+(?:the\s+)?board\b|"
    r"\ba\s*[-–—]\s*h\b|\b1\s*[-–—]\s*8\b"
)
BAD_SUFFIX = r"суффикс\w*|превращени\w*|\b(?:suffix|promotion)s?\b"
EXTRA_TEXT = (
    r"лишн\w*|избыточн\w*|пробел\w*|слишком длин\w*|"
    r"\b(?:extra|trailing|unexpected)\s+(?:text|input|characters?|suffix|arguments?|tokens?)\b|"
    r"\b(?:whitespace|spaces?|too long|too many characters)\b"
)


class TestCommands(unittest.TestCase):
    """CH-03: синтаксический разбор команд и записей ходов."""

    def setUp(self):
        # Отсутствие нового модуля — падение теста; ошибки внутри него не скрываем.
        self.assertIsNotNone(
            find_spec("src.commands"),
            "CH-03: отсутствует модуль src.commands с parse_command(text)",
        )
        commands = import_module("src.commands")
        self.parse_command = getattr(commands, "parse_command", None)
        self.assertTrue(callable(self.parse_command), "CH-03: отсутствует parse_command")

    def assert_move(self, text, source, target, promotion=None):
        move = self.parse_command(text)
        for field in ("source", "target", "promotion"):
            self.assertTrue(hasattr(move, field), f"У результата для {text!r} нет {field}")
        self.assertEqual((move.source, move.target, move.promotion), (source, target, promotion))

    def assert_invalid(self, text, explanation, *patterns):
        with self.assertRaises(ValueError) as raised:
            self.parse_command(text)
        message = str(raised.exception).strip()
        # Цитирование отвергнутого ввода само по себе не объясняет ошибку.
        explanation_text = message
        if stripped := text.strip():
            explanation_text = re.sub(re.escape(stripped), "", message, flags=re.IGNORECASE)
        self.assertRegex(
            explanation_text,
            re.compile("|".join(patterns), re.IGNORECASE),
            f"Для {text!r} ожидалось объяснение ({explanation}), получено {message!r}",
        )

    def test_move_parses_with_case_and_outer_whitespace_normalized(self):
        for text in ("e2e4", " \tE2e4  ", "e2E4"):
            with self.subTest(text=text):
                self.assert_move(text, "e2", "e4")

    def test_control_commands_return_canonical_strings(self):
        for plain, mixed in (("help", "HeLp"), ("new", "NeW"), ("quit", "QuIt")):
            for text in (plain, f" \t{mixed}  "):
                with self.subTest(text=text):
                    result = self.parse_command(text)
                    self.assertIsInstance(result, str)
                    self.assertEqual(result, plain)

    def test_castling_notation_parses_as_a_move(self):
        self.assert_move("e1g1", "e1", "g1")

    def test_all_promotion_suffixes_are_normalized(self):
        for suffix in "qrbn":
            for text in (f"a7a8{suffix}", f" A7a8{suffix.upper()} "):
                with self.subTest(text=text):
                    self.assert_move(text, "a7", "a8", suffix)

    def test_board_boundary_squares_are_accepted(self):
        self.assert_move("a1h8", "a1", "h8")

    def test_move_is_parsed_without_checking_chess_legality(self):
        self.assert_move("e2e5", "e2", "e5")

    def test_blank_input_raises_value_error_with_message(self):
        for text in ("", " \t "):
            with self.subTest(text=text):
                self.assert_invalid(text, "отсутствует ввод или команда", EMPTY_INPUT)

    def test_invalid_move_components_raise_value_error_with_message(self):
        for text in ("e9e4", "e2e9", "e2i4"):
            with self.subTest(text=text):
                self.assert_invalid(
                    text, "неверное поле или формат хода", BAD_COORDINATE, FORMAT_HINT
                )
        with self.subTest(text="a1a1"):
            self.assert_invalid("a1a1", "начальное и конечное поля совпадают", SAME_SQUARE)
        for text in ("a7a8k", "a7a8qq"):
            with self.subTest(text=text):
                self.assert_invalid(
                    text, "суффикс, лишний текст или формат", BAD_SUFFIX, EXTRA_TEXT, FORMAT_HINT
                )

    def test_extra_text_and_internal_whitespace_raise_value_error_with_message(self):
        for text in ("e2e4 extra", "help extra", "e2 e4"):
            with self.subTest(text=text):
                self.assert_invalid(text, "лишний текст, пробел или формат", EXTRA_TEXT, FORMAT_HINT)
