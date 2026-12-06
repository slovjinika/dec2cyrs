import contextlib
import io
import random
import re
import tempfile
import unittest
from pathlib import Path

import dec2cyrs as m
from dec2cyrs import MAX_NUMBER, cyrs2dec, dec2cyrs, main, read_numeral, seal_svg, year_note

# Reference tables with explicit code points (independent of the module).
REF_ONES = "\u0430\u0432\u0433\u0434\u0454\u0455\u0437\u0438\u0473"
REF_TENS = "\u0456\u043a\u043b\u043c\u043d\u046f\u047b\u043f\u0447"
REF_HUNDREDS = "\u0440\u0441\u0442\u0443\u0444\u0445\u0471\u0461\u0446"
REF_MARKS = {"\u20dd": 10**4, "\u0488": 10**5, "\u0489": 10**6,
             "\ua670": 10**7, "\ua671": 10**8, "\ua672": 10**9}
TH, TITLO = "\u0482", "\u0483"


def reference_decode(text: str) -> int:
    """Plain decoder used to cross-check values."""
    text = text.replace(TITLO, "")
    total, i = 0, 0
    while i < len(text):
        ch = text[i]
        if ch == TH:
            ch, mult, i = text[i + 1], 1000, i + 2
        elif i + 1 < len(text) and text[i + 1] in REF_MARKS:
            mult, i = REF_MARKS[text[i + 1]], i + 2
        else:
            mult, i = 1, i + 1
        if ch in REF_ONES:
            value = REF_ONES.index(ch) + 1
        elif ch in REF_TENS:
            value = (REF_TENS.index(ch) + 1) * 10
        else:
            value = (REF_HUNDREDS.index(ch) + 1) * 100
        total += value * mult
    return total


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = main(list(argv))
    return code, out.getvalue(), err.getvalue()


class Tables(unittest.TestCase):
    def test_code_points(self):
        self.assertEqual((m.ONES, m.TENS, m.HUNDREDS), (REF_ONES, REF_TENS, REF_HUNDREDS))
        self.assertEqual({v: 10**p for p, v in m.MARKS.items()}, REF_MARKS)


class Encoding(unittest.TestCase):
    def test_known_values(self):
        cases = {
            1: "а", 11: "аі", 15: "єі", 19: "ѳі", 21: "ка", 99: "чѳ", 111: "раі",
            1000: "҂а", 2026: "҂вкѕ", 10000: "҂і", 12345: "҂в҂ітмє", 32000: "҂л҂в",
            999999: "҂ц҂ч҂ѳцчѳ", 1000000: "а\u0489",
            1234567: "а\u0489҂с҂л҂дфѯз",
            MAX_NUMBER: "ѳ\ua672ѳ\ua671ѳ\ua670ѳ\u0489҂ц҂ч҂ѳцчѳ",
        }
        for number, expected in cases.items():
            with self.subTest(number=number):
                self.assertEqual(dec2cyrs(number), expected)

    def test_titlo(self):
        self.assertEqual(dec2cyrs(1, True), "а" + TITLO)
        self.assertEqual(dec2cyrs(15, True), "є" + TITLO + "і")
        self.assertEqual(dec2cyrs(1000, True), TH + "а" + TITLO)
        self.assertEqual(dec2cyrs(32000, True), TH + "л" + TITLO + TH + "в")

    def test_validation(self):
        for bad in (0, -1, MAX_NUMBER + 1):
            with self.assertRaises(ValueError):
                dec2cyrs(bad)
        for bad in (3.5, "7", None, True):
            with self.assertRaises(TypeError):
                dec2cyrs(bad)


class Decoding(unittest.TestCase):
    def test_round_trip(self):
        for n in range(1, 100_000):
            text = dec2cyrs(n)
            self.assertEqual(reference_decode(text), n)
            self.assertEqual(cyrs2dec(text), n)
            self.assertEqual(cyrs2dec(dec2cyrs(n, True)), n)
        rng = random.Random(0)
        for n in [rng.randint(1, MAX_NUMBER) for _ in range(20_000)] + [MAX_NUMBER]:
            self.assertEqual(cyrs2dec(dec2cyrs(n)), n)

    def test_tolerant_input(self):
        self.assertEqual(cyrs2dec("҂в кѕ"), 2026)
        self.assertEqual(cyrs2dec("еі"), 15)  # plain Cyrillic "е" is read as "є"

    def test_invalid_input(self):
        for text in ("", "   ", "abc", "\u20dd", "а\u20ddа\u20dd\u20dd", "҂", "ѳ\ua672ѳ\ua672"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    cyrs2dec(text)

    def test_count_ambiguity(self):
        r = read_numeral("а\u20dd")
        self.assertEqual((r.small, r.great, r.ambiguous), (10_000, 1_000_000, True))
        self.assertEqual(cyrs2dec("а\u20dd", "great"), 1_000_000)
        r = read_numeral("в\u20dd҂г")
        self.assertEqual((r.small, r.great), (23_000, 2_003_000))
        # other large-number signs are never ambiguous inside the supported range
        self.assertFalse(read_numeral("а\u0488").ambiguous)
        with self.assertRaises(ValueError):
            cyrs2dec("а\u0488", "great")
        self.assertEqual(cyrs2dec("҂в", "great"), 2000)  # no large signs: counts agree


class Notes(unittest.TestCase):
    def test_year_notes(self):
        note = year_note(2026)
        self.assertIn("7534", note)
        self.assertIn("7535", note)
        self.assertIn(dec2cyrs(7535), note)
        note = year_note(7535)
        self.assertIn("2026 AD", note)
        self.assertIn("2027 AD", note)
        for n in (999, 2101, 5509, 7601):
            self.assertIsNone(year_note(n))
        self.assertIsNotNone(year_note(5510))
        self.assertIsNotNone(year_note(7600))


class Seal(unittest.TestCase):
    def test_rings_follow_the_number(self):
        for n, rings in ((7, 1), (2026, 4), (1234567, 7), (MAX_NUMBER, 10)):
            svg = seal_svg(n)
            self.assertEqual(len(re.findall(r"<text ", svg)), 9 * rings + 2, n)
        self.assertIn("Generated by dec2cyrs", seal_svg(2026))
        self.assertIn("Custom &amp; caption", seal_svg(2026, "Custom & caption"))
        self.assertIn("@import", seal_svg(2026))
        self.assertNotIn("@import", seal_svg(2026, font_import=False))

    def test_highlighted_letters_match_digits(self):
        svg = seal_svg(2026)
        # ones 6, tens 2, hundreds 0, thousands 2 -> three highlighted letters
        self.assertEqual(svg.count(m.SEAL_HIGHLIGHT), 3)


class Cli(unittest.TestCase):
    def test_encode_decode(self):
        self.assertEqual(run("2026")[1], "҂вкѕ\n")
        self.assertEqual(run("-t", "15")[1], "є" + TITLO + "і\n")
        self.assertEqual(run("҂вкѕ")[1], "2026\n")
        self.assertEqual(run("9 999")[1].strip(), dec2cyrs(9999))

    def test_notes_go_to_stderr(self):
        code, out, err = run("2026")
        self.assertEqual(code, 0)
        self.assertNotIn("Byzantine", out)
        self.assertIn("Byzantine", err)
        self.assertEqual(run("-q", "2026")[2], "")

    def test_ambiguous_numeral_prints_both_readings(self):
        _, out, _ = run("а\u20dd")
        self.assertEqual(out.splitlines(), ["10000 (small count)", "1000000 (great count)"])
        self.assertEqual(run("--count", "great", "а\u20dd")[1], "1000000\n")
        self.assertEqual(run("--count", "small", "а\u20dd")[1], "10000\n")

    def test_errors_and_exit_codes(self):
        self.assertEqual(run("0")[0], 1)
        self.assertEqual(run("абв")[0], 1)
        code, out, err = run("2026", "bad", "15")
        self.assertEqual(code, 1)
        self.assertEqual(out.splitlines(), ["҂вкѕ", "єі"])
        self.assertIn("error", err)
        self.assertEqual(run()[0], 2)
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as cm:
                main(["--seal", "x.svg", "1", "2"])
        self.assertEqual(cm.exception.code, 2)

    def test_seal_output(self):
        code, out, _ = run("--seal", "-", "1340")
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("<svg"))
        self.assertIn(">1340</text>", out)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "seal.svg"
            self.assertEqual(run("--seal", str(path), "--no-font-import")[0], 0)
            svg = path.read_text(encoding="utf-8")
            self.assertIn(f">{__import__('datetime').date.today().year}</text>", svg)
            self.assertNotIn("@import", svg)


if __name__ == "__main__":
    unittest.main()
