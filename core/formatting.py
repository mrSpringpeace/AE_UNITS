"""Globalni nastaveni formatovani cisel (sdilene vsemi taby).

mode (interni klic):
  "auto"  - obecny format, `digits` = pocet platnych cislic
  "sci"   - vedecky zapis, `digits` = pocet desetinnych mist mantisy
  "fixed" - pevny pocet desetinnych mist, `digits` = pocet mist;
            hodnota, ze ktere by nezbyly aspon dve platne cislice
            (ocel 7.85e-9 t/mm3), se vypise vedecky
"""

import math

MODES = ["auto", "sci", "fixed"]   # interni klice
DIGITS_MIN, DIGITS_MAX = 1, 12
_FALLBACK_SIG = 6                  # platne cislice nahradniho vedeckeho zapisu

_state = {"mode": "auto", "digits": 6}


def valid_digits(digits) -> bool:
    return (isinstance(digits, int) and not isinstance(digits, bool)
            and DIGITS_MIN <= digits <= DIGITS_MAX)


def set_format(mode: str = None, digits: int = None):
    if mode in MODES:
        _state["mode"] = mode
    if valid_digits(digits):
        _state["digits"] = digits


def get_format():
    return _state["mode"], _state["digits"]


def _trim(s: str) -> str:
    return s.rstrip("0").rstrip(".") if "." in s else s


def _sci(x: float, sig: int) -> str:
    mant, exp = f"{x:.{sig - 1}e}".split("e")
    return f"{_trim(mant)}e{int(exp)}"


def format_auto(x: float, sig: int = 6) -> str:
    """Zapis na `sig` platnych cislic; mimo 1e-4 az 1e7 vedecky."""
    if x == 0:
        return "0"
    exp = int(f"{x:.{sig - 1}e}".split("e")[1])   # rad az po zaokrouhleni
    if exp < -4 or exp >= max(7, sig):
        return _sci(x, sig)
    places = sig - 1 - exp
    return _trim(f"{round(x, places):.{max(0, places)}f}")


def _fixed_hides(x: float, places: int) -> bool:
    """True, kdyz by pevny format z nenulove hodnoty nechal nejvys jednu cislici."""
    shown = round(x, places)
    if shown == 0:
        return x != 0
    return (abs(x) < 10.0 ** (1 - places)
            and not math.isclose(shown, x, rel_tol=1e-9))


def fmt(x: float) -> str:
    if not math.isfinite(x):
        return "—"
    mode, d = _state["mode"], _state["digits"]
    if mode == "sci":
        return f"{x:.{d}e}"
    if mode == "fixed":
        if abs(x) >= 1e15 or _fixed_hides(x, d):
            return _sci(x, _FALLBACK_SIG)
        return f"{x:.{d}f}"
    return format_auto(x, d)
