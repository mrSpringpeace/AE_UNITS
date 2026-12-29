"""Kontrola prevodnich faktoru proti znamym hodnotam z literatury (Niu app. A, Bruhn)."""

import math
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from core.units import (CATEGORIES, GROUPS, ConversionError, convert, search_key, DELKA, RYCHLOST, TLAK, SILA,
                        HUSTOTA, TEPLOTA, VYKON, LOMOVA, HMOTNOST,
                        PLOSNA_HMOTNOST, ZRYCHLENI, ROZDIL_TEPLOT,
                        LINIOVE_ZATIZENI, HMOT_PRUTOK, SFC_TAH, SFC_VYKON)
from reference_factors import FACTORS

CHECKS = [
    # (kategorie, hodnota, z, do, ocekavani, tolerance_rel)
    (DELKA, 1, "in", "mm", 25.4, 0),
    (DELKA, 1, "ft", "m", 0.3048, 0),
    (DELKA, 1, "NM", "km", 1.852, 0),
    (RYCHLOST, 100, "kt", "m/s", 51.4444, 1e-4),       # ten KTAS dotaz z rozhovoru
    (RYCHLOST, 1, "kt", "km/h", 1.852, 1e-12),
    (RYCHLOST, 1000, "ft/min", "m/s", 5.08, 1e-12),
    (TLAK, 1, "ksi", "MPa", 6.894757, 1e-6),
    (TLAK, 1, "MPa", "psi", 145.0377, 1e-6),
    (TLAK, 1, "atm", "psi", 14.69595, 1e-6),
    (TLAK, 1, "bar", "psi", 14.50377, 1e-6),
    (SILA, 1, "lbf", "N", 4.4482216152605, 0),
    (SILA, 1, "kip", "kN", 4.4482216152605, 1e-12),
    (HMOTNOST, 1, "slug", "kg", 14.5939, 1e-5),
    (HMOTNOST, 1, "lb", "kg", 0.45359237, 0),
    (HMOTNOST, 1, "slinch", "kg", 175.1268, 1e-4),
    (HUSTOTA, 1, "lb/in³", "kg/m³", 27679.9, 1e-5),    # hlinik 0.101 lb/in3 = 2796 kg/m3
    (HUSTOTA, 0.101, "lb/in³", "g/cm³", 2.79567, 1e-4),
    (HUSTOTA, 1, "slug/ft³", "kg/m³", 515.3788, 1e-6),
    (TEPLOTA, 15, "°C", "K", 288.15, 0),
    (TEPLOTA, 15, "°C", "°F", 59.0, 1e-12),
    (TEPLOTA, 288.15, "K", "°R", 518.67, 1e-10),
    (VYKON, 1, "hp", "kW", 0.7456999, 1e-6),
    (VYKON, 1, "PS", "W", 735.49875, 0),
    (LOMOVA, 1, "ksi·√in", "MPa·√m", 1.098843, 1e-5),
    (LOMOVA, 1, "MPa·√m", "N/mm^(3/2)", 31.6227766, 1e-9),
    (PLOSNA_HMOTNOST, 1, "oz/yd²", "g/m²", 33.9057, 1e-5),
    (ZRYCHLENI, 1, "g", "ft/s²", 32.17405, 1e-6),
    # rozdil teplot (linearni, bez offsetu)
    (ROZDIL_TEPLOT, 18, "°F", "K", 10.0, 1e-12),
    (ROZDIL_TEPLOT, 10, "°C", "°F", 18.0, 1e-12),
    # liniove zatizeni / shear flow
    (LINIOVE_ZATIZENI, 1, "lbf/in", "N/mm", 0.175126835, 1e-8),
    (LINIOVE_ZATIZENI, 1, "kN/m", "lbf/ft", 68.5218, 1e-5),
    # hmotnostni prutok
    (HMOT_PRUTOK, 1, "lb/h", "kg/s", 1.259979e-4, 1e-6),
    (HMOT_PRUTOK, 1, "kg/h", "lb/min", 0.03674371, 1e-6),
    # SFC: znama hodnota 1 lb/(lbf·h) = 28.3255 g/(kN·s); kg/(kgf·h) je totez
    (SFC_TAH, 1, "lb/(lbf·h)", "g/(kN·s)", 28.32545, 1e-6),
    # kg/(kgf·h) = lb/(lbf·h) exaktne (LBF = LB*G0)
    (SFC_TAH, 1, "kg/(kgf·h)", "lb/(lbf·h)", 1.0, 1e-12),
    # BSFC: 1 lb/(hp·h) = 608.277 g/(kW·h)
    (SFC_VYKON, 1, "lb/(hp·h)", "g/(kW·h)", 608.2774, 1e-6),
    (SFC_VYKON, 250, "g/(kW·h)", "lb/(hp·h)", 0.4110, 2e-4),
    # nulove vysledky musi byt presne 0, ne zbytek po zaokrouhleni
    (TEPLOTA, 32, "°F", "°C", 0.0, 0),
    (TEPLOTA, 0, "°F", "°F", 0.0, 0),
    (TEPLOTA, -273.15, "°C", "K", 0.0, 0),
    (TEPLOTA, -459.67, "°F", "K", 0.0, 0),
    (TEPLOTA, 0, "K", "°F", -459.67, 1e-12),
    (TEPLOTA, 0, "°R", "°C", -273.15, 1e-12),
    # zaporny rozdil teplot je v poradku
    (ROZDIL_TEPLOT, -500, "°C", "°F", -900.0, 1e-12),
    # ocel v jednotkach resicu: hodnoty z tabulky Solver systemy
    (HUSTOTA, 7850, "kg/m³", "slinch/in³", 7.34544492961e-4, 1e-11),
    (HUSTOTA, 7850, "kg/m³", "t/mm³", 7.85e-9, 1e-14),
    (ZRYCHLENI, 1, "g", "mm/s²", 9806.65, 1e-14),
    (TLAK, 760, "Torr", "Pa", 101325.0, 1e-15),
    (TLAK, 760, "mmHg", "Pa", 101325.0144354, 1e-12),
    # mezivysledek pretece, vysledek ne
    (DELKA, 1e308, "km", "km", 1e308, 0),
    (DELKA, 1e308, "km", "NM", 1e308 / 1.852, 1e-14),
]

# (kategorie, hodnota, z, do, ocekavany klic chyby)
REJECTED = [
    (TEPLOTA, -300, "°C", "K", "conv_err_below_zero"),
    (TEPLOTA, -1, "K", "K", "conv_err_below_zero"),
    (TEPLOTA, -460, "°F", "°C", "conv_err_below_zero"),
    (TEPLOTA, -1e-10, "K", "K", "conv_err_below_zero"),
    (TEPLOTA, 1.7e308, "K", "°F", "conv_err_range"),
    (DELKA, math.nan, "m", "m", "conv_err_range"),
    (DELKA, math.inf, "m", "mm", "conv_err_range"),
    (DELKA, 1e308, "km", "mm", "conv_err_range"),
]


def main():
    failed = 0
    for cat, val, f, t, expected, tol in CHECKS:
        got = convert(cat, val, f, t)
        ok = math.isclose(got, expected, rel_tol=max(tol, 1e-15))
        status = "OK  " if ok else "FAIL"
        if not ok:
            failed += 1
        print(f"{status} {val} {f} -> {t}: {got:.10g} (ocekavano {expected})")

    # kruhovy test: tam a zpet pres vsechny jednotky vsech kategorii
    for cat in CATEGORIES:
        base = cat.units[0].symbol
        for u in cat.units:
            x = convert(cat, 123.456, base, u.symbol)
            back = convert(cat, x, u.symbol, base)
            if not math.isclose(back, 123.456, rel_tol=1e-12):
                print(f"FAIL roundtrip {cat.name}: {base} <-> {u.symbol}")
                failed += 1

    def check(cond, msg):
        nonlocal failed
        if not cond:
            print(f"FAIL {msg}")
            failed += 1

    # kazda linearni jednotka proti nezavislemu faktoru
    n_ref = 0
    for cat in CATEGORIES:
        if cat is TEPLOTA:
            continue
        ref = FACTORS.get(cat.name_en, {})
        check(set(ref) == {u.symbol for u in cat.units},
              f"{cat.name}: katalog a reference_factors.py nemaji stejne jednotky")
        for u in cat.units:
            if u.symbol in ref:
                n_ref += 1
                check(math.isclose(u.factor, ref[u.symbol], rel_tol=1e-13),
                      f"faktor {cat.name} / {u.symbol}: {u.factor!r} vs {ref[u.symbol]!r}")

    for cat, val, f, t, key in REJECTED:
        try:
            got = convert(cat, val, f, t)
            check(False, f"{val} {f} -> {t} melo selhat, vyslo {got}")
        except ConversionError as e:
            check(e.key == key, f"{val} {f} -> {t}: klic {e.key}, cekan {key}")

    # katalog: jednoznacne symboly a nazvy, referencni jednotka, skupiny
    for cat in CATEGORIES:
        symbols = [u.symbol for u in cat.units]
        check(len(set(symbols)) == len(symbols), f"{cat.name}: opakovany symbol")
        check(cat.base_symbol in symbols, f"{cat.name}: chybi referencni jednotka")
        check(cat.unit(cat.base_symbol).factor == 1.0, f"{cat.name}: referencni faktor neni 1")
        check(all(u.name and u.name_en and u.factor > 0 for u in cat.units),
              f"{cat.name}: chybi nazev nebo je spatny faktor")
    grouped = [c.name for _, _, cats in GROUPS for c in cats]
    check(sorted(grouped) == sorted(c.name for c in CATEGORIES),
          "kazda kategorie musi byt prave v jedne skupine")

    # hledani bez diakritiky, hornich indexu a stredovych tecek
    for typed, symbol in (("kg/m3", "kg/m³"), ("N.mm", "N·mm"), ("mm4", "mm⁴"),
                          ("MPA", "MPa"), ("um", "µm"), ("inH2O", "inH₂O")):
        check(search_key(typed) == search_key(symbol), f"hledani {typed} -> {symbol}")
    check(search_key("Délka") == "delka", "hledani bez diakritiky")

    print(f"\n{'VSE OK' if failed == 0 else f'{failed} CHYB'} "
          f"({len(CHECKS)} kontrol, {n_ref} nezavislych faktoru + roundtrip vsech jednotek)")
    return failed


if __name__ == "__main__":
    sys.exit(main())
