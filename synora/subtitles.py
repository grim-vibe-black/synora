"""Caption generation: word-level timestamps → short, readable SRT blocks."""

from pathlib import Path

SUBTITLE_STYLE = "Alignment=2,MarginV=30,FontSize=18,FontName=Arial"

MAX_CAP_DURATION = 2.2
MAX_CAP_WORDS = 6
MAX_CAP_CHARS = 42
CAP_GAP_BREAK = 0.7


class _FallbackWord:
    __slots__ = ("start", "end", "word")

    def __init__(self, start, end, word):
        self.start = start
        self.end = end
        self.word = word


def build_captions(segments):
    words = []
    for seg in segments:
        seg_words = getattr(seg, "words", None) or []
        if seg_words:
            words.extend(seg_words)
        else:
            text = (seg.text or "").strip()
            if text:
                words.append(_FallbackWord(seg.start, seg.end, text))
    return _chunk_captions(words)


def _breaks_after(word):
    return word.rstrip().endswith((",", ".", "!", "?", ";", ":"))


def _chunk_captions(words):
    captions = []
    current = []

    def push():
        nonlocal current
        if not current:
            return
        start = current[0].start
        end = current[-1].end
        text = "".join(word.word for word in current).strip()
        if text:
            captions.append((start, end, text))
        current = []

    for word in words:
        if current:
            would_len = len(current) + 1
            would_text = "".join(item.word for item in current) + word.word
            would_duration = word.end - current[0].start
            if (
                word.start - current[-1].end > CAP_GAP_BREAK
                or _breaks_after(current[-1].word)
                or would_len > MAX_CAP_WORDS
                or would_duration >= MAX_CAP_DURATION
                or len(would_text.strip()) >= MAX_CAP_CHARS
            ):
                push()
        current.append(word)
    push()
    return captions


def format_timestamp(seconds):
    ms = int(seconds * 1000)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_srt(captions, path):
    lines = []
    for i, (start, end, text) in enumerate(captions, start=1):
        lines.extend((
            str(i),
            f"{format_timestamp(start)} --> {format_timestamp(end)}",
            text,
            "",
        ))
    srt = Path(path)
    srt.write_text("\n".join(lines), encoding="utf-8-sig")
    return srt
