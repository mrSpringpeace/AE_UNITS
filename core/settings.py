"""Perzistence uzivatelskych nastaveni."""

import ctypes
import json
import locale

from core import paths
from core.formatting import MODES, valid_digits

_PATH = paths.writable_dir() / "settings.json"

THEMES = ("grey", "light", "dark", "system")
LANGS = ("cs", "en")


def lang_for(lcid: int) -> str:
    """Jazyk programu pro jazyk Windows: cestina a slovenstina CS, ostatni EN."""
    return "cs" if lcid & 0x3FF in (0x05, 0x1B) else "en"    # primarni jazyk


def system_lang() -> str:
    """Jazyk, ve kterem se program otevre poprve."""
    try:
        return lang_for(ctypes.windll.kernel32.GetUserDefaultUILanguage())
    except AttributeError:                       # mimo Windows
        name = (locale.getlocale()[0] or "").lower()
        return "cs" if name.startswith(("cs", "sk")) else "en"


_DEFAULTS = {
    "theme":      "grey",
    "fmt_mode":   "auto",
    "fmt_digits": 6,
    "lang":       system_lang(),
}

# Migrace starych cesky/anglicky psanych klicu na interni
_FMT_MIGRATE = {
    "Auto": "auto",
    "Vědecký (1.23e+05)": "sci",
    "Pevný (123456.79)":  "fixed",
}

_THEME_MIGRATE = {
    "Tmavý": "dark",
    "Světlý": "light",
    "Dark":  "dark",
    "Light": "light",
}


def _clean(data: dict) -> dict:
    """Doplni chybejici klice, prevede stare a neplatne hodnoty vrati na vychozi."""
    out = {**_DEFAULTS, **data}
    out["fmt_mode"] = _FMT_MIGRATE.get(out["fmt_mode"], out["fmt_mode"])
    out["theme"] = _THEME_MIGRATE.get(out["theme"], out["theme"])
    for key, ok in (("fmt_mode", out["fmt_mode"] in MODES),
                    ("theme", out["theme"] in THEMES),
                    ("lang", out["lang"] in LANGS),
                    ("fmt_digits", valid_digits(out["fmt_digits"]))):
        if not ok:
            out[key] = _DEFAULTS[key]
    return out


def load() -> dict:
    try:
        return _clean(json.loads(_PATH.read_text(encoding="utf-8")))
    except (ValueError, TypeError, OSError):     # vadny JSON, kodovani, soubor
        return dict(_DEFAULTS)


def save(data: dict):
    paths.atomic_write(
        _PATH,
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
    )
