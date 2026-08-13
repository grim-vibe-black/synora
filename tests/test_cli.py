import unittest
from unittest import mock

from synora.cli import _split_command


class SplitCommandTests(unittest.TestCase):
    def test_positional_args_default_to_combine(self):
        self.assertEqual(_split_command(["a.mp4", "b.mp3"]), ("combine", ["a.mp4", "b.mp3"]))

    def test_flags_first_default_to_combine(self):
        self.assertEqual(
            _split_command(["--verbose", "a.mp4", "b.mp3"]),
            ("combine", ["--verbose", "a.mp4", "b.mp3"]),
        )

    def test_explicit_combine(self):
        self.assertEqual(_split_command(["combine", "a.mp4", "b.mp3"]), ("combine", ["a.mp4", "b.mp3"]))

    def test_run_is_alias(self):
        self.assertEqual(_split_command(["run", "a.mp4", "b.mp3"]), ("run", ["a.mp4", "b.mp3"]))

    def test_captions(self):
        self.assertEqual(_split_command(["captions", "a.mp4"]), ("captions", ["a.mp4"]))

    def test_mute(self):
        self.assertEqual(_split_command(["mute", "a.mp4"]), ("mute", ["a.mp4"]))

    def test_doctor(self):
        self.assertEqual(_split_command(["doctor"]), ("doctor", []))

    def test_version(self):
        self.assertEqual(_split_command(["version"]), ("version", []))

    def test_empty(self):
        self.assertEqual(_split_command([]), ("combine", []))


if __name__ == "__main__":
    unittest.main()
