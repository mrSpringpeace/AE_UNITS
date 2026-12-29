"""Kontrola cteni (core/parsing.py) a zapisu (core/formatting.py) cisel."""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from core import formatting
from core.formatting import fmt, set_format
from core.parsing import parse_number

READ = [
    ("1", 1.0), ("1.25", 1.25), ("1,25", 1.25), (".5", 0.5), ("5.", 5.0), ("+3", 3.0),
    ("0,125", 0.125), ("1e-3", 1e-3), ("1,25e-3", 1.25e-3), ("7.85E-9", 7.85e-9),
    (" 42 ", 42.0), ("0", 0.0), ("0e5", 0.0),
    # oddelovace tisicu
    ("210 000", 210000.0), ("1 234,5", 1234.5), ("1 234.5", 1234.5),
    ("1,234.5", 1234.5), ("1.234,5", 1234.5), ("1,234,567", 1234567.0),
    ("1.234.567", 1234567.0), ("1,234,567.89", 1234567.89), ("0.453 592 37", 0.45359237),
    # znaky z Excelu a PDF: pevna a uzka mezera, typograficke minus
    ("1\u00a0234,5", 1234.5), ("1\u202f234,5", 1234.5), ("1\u2009234", 1234.0),
    ("\u221212,5", -12.5),
]
REFUSED = ["", " ", "-", "+", ".", ",", "abc", "nan", "inf", "-Infinity", "1_000", "0x10",
           "1e400", "1e-400", "1 2", "12 34", "1 00 000", "1,23,4", "1,234.5,6",
           "1.2.3", "12,34.5", "1 e 3", "--1", "1e", "e5", "١٢"]
AMBIGUOUS = {"1,234": 1.234, "210,000": 210.0, "-12,500": -12.5}
CLEAR = ["0,125", "1.234", "1234,567", "1,2345", "1,234.0", "1 234,567", "1,234e3"]

WRITTEN = [
    # (rezim, cislic, hodnota, ocekavany text)
    ("auto", 6, 0.0, "0"),
    ("auto", 6, 25.4, "25.4"),
    ("auto", 6, 145.03773773, "145.038"),
    ("auto", 6, 1234567.89, "1234570"),
    ("auto", 3, 123456.78, "123000"),
    ("auto", 3, 1234.567, "1230"),
    ("auto", 6, 210000.0, "210000"),
    ("auto", 6, 9999999.0, "1e7"),
    ("auto", 6, 2.1e11, "2.1e11"),
    ("auto", 6, 7.85e-9, "7.85e-9"),
    ("auto", 6, 0.000123456, "0.000123456"),
    ("auto", 6, 0.00009999999, "0.0001"),
    ("auto", 1, 0.96, "1"),
    ("auto", 12, 1234567.89, "1234567.89"),
    ("auto", 6, -5.5, "-5.5"),
    ("sci", 3, 0.0025, "2.500e-03"),
    ("fixed", 2, 3.14159, "3.14"),
    ("fixed", 2, 0.05, "0.05"),
    ("fixed", 6, 0.0, "0.000000"),
    # pevny format nesmi schovat platne cislice
    ("fixed", 6, 7.85e-9, "7.85e-9"),
    ("fixed", 8, 7.85e-9, "7.85e-9"),
    ("fixed", 2, 0.001, "1e-3"),
    ("fixed", 1, 0.149, "1.49e-1"),
    ("fixed", 1, 0.5, "0.5"),
    ("fixed", 2, 1e300, "1e300"),
    ("auto", 6, float("nan"), "—"),
    ("auto", 6, float("inf"), "—"),
]


def main():
    failed = 0

    def check(got, want, what):
        nonlocal failed
        if got != want:
            print(f"FAIL {what}: {got!r}, ocekavano {want!r}")
            failed += 1

    for text, want in READ:
        check(parse_number(text).value, want, f"cteni {text!r}")
    for text in REFUSED:
        check(parse_number(text).value, None, f"odmitnuti {text!r}")
    for text, want in AMBIGUOUS.items():
        check(tuple(parse_number(text)), (want, True), f"nejednoznacne {text!r}")
    for text in CLEAR:
        check(parse_number(text).ambiguous, False, f"jednoznacne {text!r}")

    before = formatting.get_format()
    for mode, digits, value, want in WRITTEN:
        set_format(mode=mode, digits=digits)
        check(fmt(value), want, f"zapis {value} ({mode} {digits})")

    # neplatne nastaveni se ignoruje, jinak by fmt() padal
    set_format(mode="auto", digits=6)
    for bad in (0, -1, 13, "6", True, 2.5):
        set_format(digits=bad)
        check(formatting.get_format(), ("auto", 6), f"digits={bad!r}")

    # co se zapise, musi jit zase precist (jen s chybou zaokrouhleni)
    for digits in range(1, 13):
        for mode in formatting.MODES:
            set_format(mode=mode, digits=digits)
            for e in range(-15, 15):
                x = 3.7654321 * 10.0 ** e
                back = parse_number(fmt(x)).value
                if back is None or abs(back / x - 1) > 0.5:
                    check(fmt(x), x, f"zapis a cteni ({mode} {digits})")
    set_format(*before)

    print("VSE OK (cisla)" if failed == 0 else f"{failed} CHYB (cisla)")
    return failed


if __name__ == "__main__":
    sys.exit(main())
