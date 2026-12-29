"""Spolecna prace s ciselnymi vstupy (prevodnik, ISA, rychlosti)."""

from core import i18n
from core.parsing import parse_number
from gui import theme


def read_entry(entry):
    """Hodnota pole, nebo None. Neplatny (ne prazdny) vstup oznaci cervene."""
    text = entry.get().strip()
    value = parse_number(text).value
    theme.mark_invalid(entry, value is None and text not in ("", "-", "+"))
    return value


def ambiguity_note(*entries) -> str:
    """Upozorneni na vsechna pole typu '1,234'; jinak prazdny text."""
    notes = []
    for entry in entries:
        text = entry.get()
        parsed = parse_number(text)
        if parsed.ambiguous:
            notes.append(i18n.t("num_ambiguous", v=f"{parsed.value:.9g}",
                                alt=text.replace(",", "").strip()))
    return "  ".join(dict.fromkeys(notes))
