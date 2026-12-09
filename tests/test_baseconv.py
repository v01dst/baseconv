import io
import unittest
from contextlib import redirect_stdout

import baseconv
from baseconv import convert


class TestBaseconv(unittest.TestCase):
    def test_integers(self):
        self.assertEqual(convert("255", 10, 16), "ff")
        self.assertEqual(convert("ff", 16, 10), "255")
        self.assertEqual(convert("FF", 16, 2), "11111111")
        self.assertEqual(convert("1010", 2, 10), "10")
        self.assertEqual(convert("z", 36, 10), "35")
        self.assertEqual(convert("0", 10, 2), "0")

    def test_sign_and_underscores(self):
        self.assertEqual(convert("-255", 10, 16), "-ff")
        self.assertEqual(convert("+42", 10, 10), "42")
        self.assertEqual(convert("1_000", 10, 10), "1000")
        self.assertEqual(convert("  42  ", 10, 16), "2a")

    def test_fractions_exact(self):
        self.assertEqual(convert("0.5", 10, 2), "0.1")
        self.assertEqual(convert("0.1", 2, 10), "0.5")
        self.assertEqual(convert("1.5", 10, 2), "1.1")
        self.assertEqual(convert("-0.5", 10, 2), "-0.1")
        self.assertEqual(convert(".5", 10, 10), "0.5")
        self.assertEqual(convert("12.", 10, 10), "12")

    def test_fraction_precision(self):
        self.assertEqual(convert("0.1", 10, 2, precision=8), "0.00011001")

    def test_big_integers_roundtrip(self):
        big = 2 ** 100
        self.assertEqual(convert(str(big), 10, 16), hex(big)[2:])
        self.assertEqual(convert(hex(big)[2:], 16, 10), str(big))

    def test_errors(self):
        for args in [("255", 1, 10), ("255", 10, 37), ("2", 2, 10),
                     ("", 10, 2), ("1.2.3", 10, 2), (".", 10, 2), ("12a", 10, 16)]:
            with self.assertRaises(ValueError, msg=str(args)):
                convert(*args)
        with self.assertRaises(ValueError):
            convert("1.5", 10, 2, precision=-1)

    def test_auto_detect_base(self):
        self.assertEqual(convert("0xff", 0, 10), "255")
        self.assertEqual(convert("0b101", 0, 16), "5")
        self.assertEqual(convert("-0x10", 0, 10), "-16")
        self.assertEqual(convert("42", 0, 10), "42")

    def test_cli(self):
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(baseconv.main(["255", "--to", "16"]), 0)
        self.assertEqual(out.getvalue().strip(), "ff")
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(baseconv.main(["ff", "--from", "16", "--to", "2"]), 0)
        self.assertEqual(out.getvalue().strip(), "11111111")
        self.assertEqual(baseconv.main(["2", "--from", "2"]), 1)


if __name__ == "__main__":
    unittest.main()
