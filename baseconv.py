"""baseconv — convert numbers between bases 2..36, integers and fractions.

Integers are arbitrary precision. Fractions are exact (rational) until the
requested output precision truncates them.
"""

import argparse
import sys
from fractions import Fraction

__version__ = "0.2.0"
__all__ = ["convert", "main", "__version__"]

_DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def _check_base(base):
    if not isinstance(base, int) or isinstance(base, bool) or not 2 <= base <= 36:
        raise ValueError(f"base must be an integer between 2 and 36, got {base!r}")


def _digit_value(ch, base):
    idx = _DIGITS.find(ch.lower())
    if idx == -1 or idx >= base:
        raise ValueError(f"invalid digit {ch!r} for base {base}")
    return idx


def _parse(value, base):
    if not isinstance(value, str):
        value = str(value)
    s = value.strip().replace("_", "")
    if not s:
        raise ValueError("empty number")
    sign = 1
    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        s = s[1:]
    if not s:
        raise ValueError(f"invalid number {value!r}")
    if s.count(".") > 1:
        raise ValueError(f"invalid number {value!r}: more than one radix point")
    int_part, dot, frac_part = s.partition(".")
    if not int_part and not frac_part:
        raise ValueError(f"invalid number {value!r}")
    result = Fraction(0)
    for ch in int_part:
        result = result * base + _digit_value(ch, base)
    if dot and frac_part:
        frac_value = 0
        for ch in frac_part:
            frac_value = frac_value * base + _digit_value(ch, base)
        result += Fraction(frac_value, base ** len(frac_part))
    return sign * result


def _format_int(n, base):
    if n == 0:
        return "0"
    out = []
    while n:
        n, rem = divmod(n, base)
        out.append(_DIGITS[rem])
    return "".join(reversed(out))


def _format(value, base, precision):
    sign = "-" if value < 0 else ""
    v = abs(value)
    int_part = v.numerator // v.denominator
    rem = v - int_part
    frac_digits = []
    for _ in range(precision):
        if rem == 0:
            break
        rem *= base
        digit = rem.numerator // rem.denominator
        frac_digits.append(_DIGITS[digit])
        rem -= digit
    while frac_digits and frac_digits[-1] == "0":
        frac_digits.pop()
    text = _format_int(int_part, base)
    if frac_digits:
        text += "." + "".join(frac_digits)
    return sign + text


def _detect_base(value):
    """Resolve base 0 from a 0x/0b/0o prefix (decimal when there is none)."""
    text = str(value).strip()
    sign = ""
    body = text
    if text[:1] in "+-":
        sign, body = text[0], text[1:]
    low = body.lower()
    for prefix, base in (("0x", 16), ("0b", 2), ("0o", 8)):
        if low.startswith(prefix):
            return sign + body[len(prefix):], base
    return value, 10


def convert(value, from_base, to_base, precision=32):
    """Convert `value` (str or int) from `from_base` to `to_base`.

    `precision` caps fractional digits in the output (trailing zeros trimmed).
    """
    _check_base(to_base)
    if from_base == 0:
        value, from_base = _detect_base(value)
    _check_base(from_base)
    if precision < 0:
        raise ValueError("precision must be >= 0")
    return _format(_parse(value, from_base), to_base, precision)


def main(argv=None):
    p = argparse.ArgumentParser(prog="baseconv", description=__doc__)
    p.add_argument("values", nargs="+", help="numbers to convert")
    p.add_argument("--from", dest="from_base", type=int, default=10)
    p.add_argument("--to", dest="to_base", type=int, default=10)
    p.add_argument("--precision", type=int, default=32, help="max fractional digits (default 32)")
    args = p.parse_args(argv)
    try:
        results = [convert(v, args.from_base, args.to_base, args.precision) for v in args.values]
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if len(results) == 1:
        print(results[0])
    else:
        for value, result in zip(args.values, results):
            print(f"{value} -> {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
