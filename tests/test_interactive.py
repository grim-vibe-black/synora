import unittest
from unittest import mock

from synora.interactive import _prompt


class PromptTests(unittest.TestCase):
    def test_strips_surrounding_quotes(self):
        with mock.patch("builtins.input", return_value='"C:\\a b\\v.mp4"'):
            self.assertEqual(_prompt("> "), "C:\\a b\\v.mp4")

    def test_strips_utf8_bom(self):
        with mock.patch("builtins.input", return_value="\ufeffaudio.mp3"):
            self.assertEqual(_prompt("> "), "audio.mp3")

    def test_strips_whitespace(self):
        with mock.patch("builtins.input", return_value="  q  "):
            self.assertEqual(_prompt("> "), "q")

    def test_eof_returns_none(self):
        with mock.patch("builtins.input", side_effect=EOFError):
            self.assertIsNone(_prompt("> "))

    def test_empty_is_empty(self):
        with mock.patch("builtins.input", return_value=""):
            self.assertEqual(_prompt("> "), "")


if __name__ == "__main__":
    unittest.main()
