"""Testy load/save nastaveni vcetne migrace theme/fmt klicu."""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    failed = 0

    def check(cond, msg):
        nonlocal failed
        if not cond:
            print(f"FAIL {msg}")
            failed += 1

    with tempfile.TemporaryDirectory() as td:
        sp = Path(td) / "settings.json"

        # patch writable path used by settings module
        import core.paths as paths
        import importlib
        import core.settings as settings

        with mock.patch.object(paths, "writable_dir", return_value=Path(td)):
            importlib.reload(settings)

            # default when missing
            d = settings.load()
            check(d["theme"] == "grey", "default theme grey")
            check(d["fmt_mode"] == "auto", "default fmt")

            # jazyk prvniho spusteni podle jazyka Windows
            for lcid, want in ((0x0405, "cs"), (0x041B, "cs"), (0x0409, "en"),
                               (0x0809, "en"), (0x0407, "en"), (0, "en")):
                got = settings.lang_for(lcid)
                check(got == want, f"jazyk pro {lcid:#06x}: {got}")
            check(settings.system_lang() in settings.LANGS, "jazyk systemu")
            for system in settings.LANGS:
                with mock.patch.dict(settings._DEFAULTS, lang=system):
                    sp.unlink(missing_ok=True)
                    check(settings.load()["lang"] == system,
                          f"prvni spusteni {system}")
                    # ulozena volba ma prednost pred jazykem systemu
                    for saved in settings.LANGS:
                        sp.write_text(json.dumps({"lang": saved}), encoding="utf-8")
                        check(settings.load()["lang"] == saved,
                              f"ulozeny {saved}, system {system}")

            # migrate old Czech theme labels
            sp.write_text(json.dumps({
                "theme": "Tmavý",
                "fmt_mode": "Vědecký (1.23e+05)",
                "fmt_digits": 8,
                "lang": "en",
            }), encoding="utf-8")
            d = settings.load()
            check(d["theme"] == "dark", f"migrate Tmavý -> dark (got {d['theme']})")
            check(d["fmt_mode"] == "sci", f"migrate fmt sci (got {d['fmt_mode']})")
            check(d["fmt_digits"] == 8, "digits")
            check(d["lang"] == "en", "lang")

            sp.write_text(json.dumps({"theme": "Light"}), encoding="utf-8")
            d = settings.load()
            check(d["theme"] == "light", "migrate Light -> light")

            # neplatne hodnoty se vrati na vychozi, platne zustanou
            for bad in ({"fmt_digits": 0}, {"fmt_digits": -1}, {"fmt_digits": 13},
                        {"fmt_digits": "6"}, {"fmt_digits": True}, {"fmt_digits": None},
                        {"theme": "purple"}, {"theme": None}, {"lang": "de"},
                        {"fmt_mode": "xyz"}, {"fmt_mode": []}):
                sp.write_text(json.dumps(bad), encoding="utf-8")
                check(settings.load() == settings._DEFAULTS, f"neplatne {bad}")
            for good in ({"theme": "system"}, {"theme": "dark", "fmt_digits": 12}):
                sp.write_text(json.dumps(good), encoding="utf-8")
                check(settings.load() == {**settings._DEFAULTS, **good}, f"platne {good}")
            for junk in (b"[1, 2]", b"{", b"\xff\xfe\x00", b""):
                sp.write_bytes(junk)
                check(settings.load() == settings._DEFAULTS, f"vadny soubor {junk!r}")

            # save writes canonical keys
            settings.save({"theme": "light", "fmt_mode": "fixed",
                           "fmt_digits": 4, "lang": "cs"})
            raw = json.loads(sp.read_text(encoding="utf-8"))
            check(raw["theme"] == "light", "saved theme light")
            check(raw["fmt_mode"] == "fixed", "saved fmt fixed")

        importlib.reload(settings)

    # stejne klice v obou jazycich
    from lang import cs, en
    check(set(cs.STRINGS) == set(en.STRINGS),
          f"rozdilne klice CS/EN: {set(cs.STRINGS) ^ set(en.STRINGS)}")

    # doplneni textu, ktery ma sam pole {key}
    from core import i18n
    i18n.set_lang("en")
    check(i18n.t("dlg_err_required", key="Name") == "Field 'Name' is required.",
          "text s polem {key}")

    # preklad vsech velicin v tabulkach resicu (EN)
    from data.solver_systems import SOLVERS
    from lang.en import QUANTITY_MAP
    missing = [row[0] for solver in SOLVERS.values() for row in solver["rows"]
               if row[0] not in QUANTITY_MAP]
    check(not missing, f"QUANTITY_MAP missing: {missing}")

    # slinch in mass category
    from core.units import HMOTNOST, convert
    check(any(u.symbol == "slinch" for u in HMOTNOST.units), "slinch unit present")
    # 1 slinch = LBF/IN ≈ 175.1268 kg
    got = convert(HMOTNOST, 1, "slinch", "kg")
    check(abs(got - 175.1268) < 1e-3, f"slinch factor {got}")

    print("VSE OK (settings)" if failed == 0 else f"{failed} CHYB (settings)")
    return failed


if __name__ == "__main__":
    sys.exit(main())
