"""Cteni cisel z textovych poli (sdilene vsemi taby).

Desetinny oddelovac je tecka i carka. Tisice smi oddelovat mezera (i pevna
a uzka), nebo ten druhy znak: 1 234,5 / 1,234.5 / 1.234,5 / 1,234,567.

Samotne "1,234" nelze rozhodnout. Cte se jako desetinne 1.234 (ceska
konvence) a vysledek ma priznak `ambiguous`, aby na to GUI upozornilo.
"""

import math
import re
from typing import NamedTuple, Optional

_SPACES = re.compile("[\u00a0\u2007\u2009\u202f]")
_SHAPE = re.compile(r"([+-]?)([0-9., ]+)(?:[eE]([+-]?[0-9]+))?")
_SPACED = re.compile(r"\d{1,3}(?: \d{3})+(?:[.,](?:\d{3} )*\d*)?"   # 1 234,567 8
                     r"|\d*[.,](?:\d{3} )+\d{1,3}")                 # 0.453 592 37
_AMBIGUOUS = re.compile(r"[1-9]\d{0,2},\d{3}")


class Parsed(NamedTuple):
    value: Optional[float]      # None = prazdne nebo neplatne
    ambiguous: bool = False     # carka mohla byt i oddelovac tisicu


_INVALID = Parsed(None)


def _grouped(body: str, sep: str, tail: str) -> bool:
    return re.fullmatch(rf"\d{{1,3}}(?:{re.escape(sep)}\d{{3}})+{tail}", body) is not None


def parse_number(text: str) -> Parsed:
    s = _SPACES.sub(" ", text).strip().replace("\u2212", "-")
    m = _SHAPE.fullmatch(s)
    if not m:
        return _INVALID
    sign, body, exp = m.groups()

    if " " in body:
        if not _SPACED.fullmatch(body):
            return _INVALID
        body = body.replace(" ", "")

    ambiguous = False
    commas, dots = body.count(","), body.count(".")
    if commas and dots:
        dec = max(",.", key=body.rfind)
        sep = "." if dec == "," else ","
        if not _grouped(body, sep, rf"{re.escape(dec)}\d*"):
            return _INVALID
        body = body.replace(sep, "").replace(dec, ".")
    elif commas > 1 or dots > 1:
        sep = "," if commas else "."
        if not _grouped(body, sep, ""):
            return _INVALID
        body = body.replace(sep, "")
    else:
        ambiguous = exp is None and _AMBIGUOUS.fullmatch(body) is not None
        body = body.replace(",", ".")

    if not re.search(r"\d", body):
        return _INVALID
    value = float(f"{sign}{body}e{exp or 0}")
    if not math.isfinite(value) or (value == 0 and re.search("[1-9]", body)):
        return _INVALID         # preteceni / podteceni rozsahu float
    return Parsed(value, ambiguous)
