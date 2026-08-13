import tempfile
import unittest
from pathlib import Path

from synora import subtitles


class _Word:
    def __init__(self, start, end, word):
        self.start = start
        self.end = end
        self.word = word


class _Segment:
    def __init__(self, words):
        self.words = words


def _words(*items):
    return [_Word(s, e, w) for s, e, w in items]


class ChunkingTests(unittest.TestCase):
    def test_short_sequence_is_one_caption(self):
        caps = subtitles.build_captions([_Segment(_words(
            (0.0, 0.3, " Hello"), (0.4, 0.7, " world"),
        ))])
        self.assertEqual(caps, [(0.0, 0.7, "Hello world")])

    def test_breaks_on_punctuation(self):
        caps = subtitles.build_captions([_Segment(_words(
            (0.0, 0.3, "Hello."), (0.4, 0.7, "world"),
        ))])
        self.assertEqual(len(caps), 2)
        self.assertEqual(caps[0][2], "Hello.")
        self.assertEqual(caps[1][2], "world")

    def test_breaks_on_long_gap(self):
        caps = subtitles.build_captions([_Segment(_words(
            (0.0, 0.3, "Hello"), (1.5, 1.8, "world"),
        ))])
        self.assertEqual(len(caps), 2)

    def test_caps_word_count(self):
        words = _words(*[(i * 0.4, i * 0.4 + 0.3, f"w{i}") for i in range(7)])
        caps = subtitles.build_captions([_Segment(words)])
        self.assertTrue(all(c[2].count(" ") < 6 for c in caps))
        self.assertGreaterEqual(len(caps), 2)

    def test_caps_duration(self):
        words = _words(*[(i * 1.2, i * 1.2 + 0.9, f"w{i}") for i in range(3)])
        caps = subtitles.build_captions([_Segment(words)])
        self.assertTrue(all((e - s) <= subtitles.MAX_CAP_DURATION + 1e-6 for s, e, _ in caps))

    def test_caps_word_count_strict(self):
        words = _words(*[(i * 0.1, i * 0.1 + 0.08, f"w{i}") for i in range(7)])
        caps = subtitles.build_captions([_Segment(words)])
        self.assertTrue(all(c[2].count(" ") < subtitles.MAX_CAP_WORDS for c in caps))

    def test_fallback_segment_without_words(self):
        seg = type("S", (), {"words": [], "text": "plain segment", "start": 0.0, "end": 2.0})
        caps = subtitles.build_captions([seg])
        self.assertEqual(caps, [(0.0, 2.0, "plain segment")])


class TimestampTests(unittest.TestCase):
    def test_format_timestamp(self):
        self.assertEqual(subtitles.format_timestamp(0.0), "00:00:00,000")
        self.assertEqual(subtitles.format_timestamp(3661.5), "01:01:01,500")
        self.assertEqual(subtitles.format_timestamp(1.234), "00:00:01,234")


class SrtTests(unittest.TestCase):
    def test_write_srt_bom_and_content(self):
        caps = [(0.0, 0.7, "Hello world")]
        with tempfile.TemporaryDirectory() as tmp:
            path = subtitles.write_srt(caps, Path(tmp) / "subs.srt")
            data = path.read_bytes()
        self.assertTrue(data.startswith(b"\xef\xbb\xbf"))
        text = data.decode("utf-8-sig")
        self.assertIn("00:00:00,000 --> 00:00:00,700", text)
        self.assertIn("Hello world", text)


if __name__ == "__main__":
    unittest.main()
