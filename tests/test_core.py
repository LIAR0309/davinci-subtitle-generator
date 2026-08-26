import unittest

from TextPlusSubtitleGenerator import (
    frames_to_timecode,
    parse_srt,
    parse_timestamp,
    seconds_to_frames,
    wrap_text,
)


class SubtitleCoreTests(unittest.TestCase):
    def test_parse_timestamp_accepts_comma_and_dot(self) -> None:
        self.assertAlmostEqual(parse_timestamp("01:02:03,250"), 3723.25)
        self.assertAlmostEqual(parse_timestamp("00:00:01.5"), 1.5)

    def test_parse_srt_keeps_multiline_text(self) -> None:
        subtitles = parse_srt(
            "1\n00:00:01,000 --> 00:00:02,500\nfirst line\nsecond line\n"
        )
        self.assertEqual(len(subtitles), 1)
        self.assertEqual(subtitles[0].index, 1)
        self.assertEqual(subtitles[0].text, "first line\nsecond line")
        self.assertAlmostEqual(subtitles[0].start_seconds, 1.0)
        self.assertAlmostEqual(subtitles[0].end_seconds, 2.5)

    def test_wrap_text_respects_limit(self) -> None:
        wrapped = wrap_text("abcdefghij", {"wrap_enabled": True, "max_chars_per_line": 4})
        self.assertEqual(wrapped, "abcd\nefgh\nij")

    def test_frame_conversion(self) -> None:
        self.assertEqual(seconds_to_frames(1.5, 30), 45)
        self.assertEqual(frames_to_timecode(45, 30), "00:00:01:15")


if __name__ == "__main__":
    unittest.main()
