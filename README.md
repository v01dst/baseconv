# baseconv

Convert integers and fractions between any bases 2–36. Arbitrary-precision
integers, exact fractional arithmetic (via `fractions.Fraction`), zero
dependencies.

```python
from baseconv import convert

convert("255", 10, 16)     # "ff"
convert("ff", 16, 2)       # "11111111"
convert("-1010.1", 2, 10)  # "-10.5"
convert("0.1", 10, 2, precision=8)   # "0.00011001"
convert(str(2**100), 10, 16)         # arbitrary precision
convert("0xff", 0, 10)                 # from_base=0 auto-detects 0x/0b/0o prefixes
```

Invalid digits for the base, bases outside 2–36, and malformed numbers raise
`ValueError`. Underscores in numbers are ignored (`1_000` → `1000`).

## CLI

```bash
baseconv 255 --to 16
baseconv ff --from 16 --to 2
baseconv 255 511 --to 16              # multiple values print "input -> output"
baseconv 0.1 --to 2 --precision 16
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see `LICENSE`.
