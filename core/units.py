"""
AE_UNITS - definice jednotek a konverze.

Princip: kazda kategorie ma referencni jednotku (vetsinou SI) a faktor
splnuje: hodnota_v_referencni = hodnota * factor.
Faktory vychazeji z presnych definic (SI, dohoda 1959, konvencni g0);
ulozene jsou jako float, takze treba pi/180 je zaokrouhlene.
Teplota je afinni - resi se dvojici funkci to_base / from_base.
"""

from dataclasses import dataclass
from typing import Callable, Optional
import math
import unicodedata


@dataclass(frozen=True)
class Unit:
    symbol:  str
    name:    str            # cesky nazev
    name_en: str = ""       # anglicky nazev (prazdny = pouzit name)
    factor:  float = 1.0
    to_base:   Optional[Callable[[float], float]] = None
    from_base: Optional[Callable[[float], float]] = None


@dataclass(frozen=True)
class Category:
    name:    str            # cesky nazev
    name_en: str            # anglicky nazev
    base_symbol: str
    units:   tuple

    def unit(self, symbol: str) -> Unit:
        for u in self.units:
            if u.symbol == symbol:
                return u
        raise KeyError(f"Neznama jednotka '{symbol}' v kategorii '{self.name}'")


class ConversionError(ValueError):
    """Prevod nema smysluplny vysledek; `key` je i18n klic."""

    def __init__(self, key: str):
        self.key = key
        super().__init__(key)


def check_value(category: Category, value: float, symbol: str) -> None:
    """Odmitne nekonecna cisla a teploty pod absolutni nulou."""
    if not math.isfinite(value):
        raise ConversionError("conv_err_range")
    if category is TEPLOTA:
        u = category.unit(symbol)
        kelvin = u.to_base(value) if u.to_base else value * u.factor
        if kelvin < 0:
            raise ConversionError("conv_err_below_zero")


def convert(category: Category, value: float, from_sym: str, to_sym: str) -> float:
    fu = category.unit(from_sym)
    tu = category.unit(to_sym)
    check_value(category, value, from_sym)
    if fu is tu:
        return value
    if fu.to_base is not None or tu.from_base is not None:
        base = fu.to_base(value) if fu.to_base else value * fu.factor
        out = tu.from_base(base) if tu.from_base else base / tu.factor
        if not math.isfinite(out):
            raise ConversionError("conv_err_range")
        # 32 °F -> °C musi dat 0, ne zbytek po odecteni 273.15
        return 0.0 if abs(out) < 1e-15 * abs(base) else out
    out = value * fu.factor / tu.factor
    if not math.isfinite(out):          # pretekl jen mezivysledek?
        out = value * (fu.factor / tu.factor)
    if not math.isfinite(out) or (out == 0 and value != 0):
        raise ConversionError("conv_err_range")
    return out


def search_key(text: str) -> str:
    """Tvar pro hledani: bez diakritiky a velikosti pismen, m² = m2, · = . """
    text = unicodedata.normalize("NFKD", text.casefold())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.replace("·", ".").replace("*", ".").replace("μ", "u").strip()


# ---------------------------------------------------------------------------
# Zakladni faktory (presne dle NIST SP 811 / mezinarodni dohody 1959)
# ---------------------------------------------------------------------------
IN = 0.0254
FT = 0.3048
LB = 0.45359237
G0 = 9.80665
LBF = LB * G0
SLUG = LBF / FT
PSI = LBF / IN**2
PSF = LBF / FT**2
HP = 550 * LBF * FT             # mechanicka konska sila
PS = 75 * G0                    # metricky kun
BTU = 1055.05585262             # International Table
GAL_US = 231 * IN**3
GAL_UK = 4.54609e-3


CATEGORIES: list = []


def _cat(name: str, name_en: str, base_symbol: str, units: list) -> Category:
    c = Category(name=name, name_en=name_en,
                 base_symbol=base_symbol, units=tuple(units))
    CATEGORIES.append(c)
    return c


# --- Delka ------------------------------------------------------------------
DELKA = _cat("Délka", "Length", "m", [
    Unit("m",   "metr",                            "meter"),
    Unit("mm",  "milimetr",                        "millimeter",  1e-3),
    Unit("µm",  "mikrometr",                       "micrometer",  1e-6),
    Unit("cm",  "centimetr",                       "centimeter",  1e-2),
    Unit("km",  "kilometr",                        "kilometer",   1e3),
    Unit("in",  "palec",                           "inch",        IN),
    Unit("mil", "mil / thou (0.001 in)",           "mil / thou (0.001 in)", IN / 1000),
    Unit("ft",  "stopa",                           "foot",        FT),
    Unit("yd",  "yard",                            "yard",        0.9144),
    Unit("mi",  "anglická míle (pozemní)",                    "statute mile", 1609.344),
    Unit("NM",  "námořní míle",                    "nautical mile", 1852.0),
])

# --- Plocha -----------------------------------------------------------------
PLOCHA = _cat("Plocha", "Area", "m²", [
    Unit("m²",  "metr čtvereční",                  "square meter"),
    Unit("mm²", "milimetr čtvereční",              "square millimeter", 1e-6),
    Unit("cm²", "centimetr čtvereční",             "square centimeter", 1e-4),
    Unit("in²", "palec čtvereční",                 "square inch",  IN**2),
    Unit("ft²", "stopa čtvereční",                 "square foot",  FT**2),
    Unit("yd²", "yard čtvereční",                  "square yard",  0.9144**2),
])

# --- Objem ------------------------------------------------------------------
OBJEM = _cat("Objem", "Volume", "m³", [
    Unit("m³",     "metr krychlový",               "cubic meter"),
    Unit("mm³",    "milimetr krychlový",            "cubic millimeter",  1e-9),
    Unit("cm³",    "centimetr krychlový",           "cubic centimeter",  1e-6),
    Unit("mL",     "mililitr (= cm³)",             "milliliter (= cm³)", 1e-6),
    Unit("L",      "litr",                          "liter",             1e-3),
    Unit("in³",    "palec krychlový",               "cubic inch",        IN**3),
    Unit("ft³",    "stopa krychlová",               "cubic foot",        FT**3),
    Unit("qt US",  "americký kvart (1/4 galonu)",   "US liquid quart (1/4 gallon)", GAL_US / 4),
    Unit("gal US", "americký galon (kapalina)",                "US liquid gallon",         GAL_US),
    Unit("gal UK", "britský (imperiální) galon",                 "imperial (UK) gallon",         GAL_UK),
])

# --- Hmotnost ---------------------------------------------------------------
HMOTNOST = _cat("Hmotnost", "Mass", "kg", [
    Unit("kg",     "kilogram",                        "kilogram"),
    Unit("g",      "gram",                            "gram",              1e-3),
    Unit("mg",     "miligram",                        "milligram",         1e-6),
    Unit("t",      "tuna (metrická)",                 "metric ton (tonne)", 1e3),
    Unit("lb",     "libra (avoirdupois)",             "pound (avoirdupois)", LB),
    Unit("oz",     "unce",                            "ounce",             LB / 16),
    Unit("slug",   "slug",                            "slug",              SLUG),
    Unit("slinch", "slinch (lbf·s²/in)",              "slinch (lbf·s²/in)", LBF / IN),
])

# --- Sila -------------------------------------------------------------------
SILA = _cat("Síla", "Force", "N", [
    Unit("N",   "newton",                           "newton"),
    Unit("kN",  "kilonewton",                       "kilonewton",        1e3),
    Unit("MN",  "meganewton",                       "meganewton",        1e6),
    Unit("daN", "dekanewton",                       "decanewton",        10.0),
    Unit("kgf", "kilogram-síla (kp)",               "kilogram-force (kp)", G0),
    Unit("lbf", "libra-síla",                       "pound-force",       LBF),
    Unit("kip", "kip (1000 lbf)",                   "kip (1000 lbf)",    1000 * LBF),
])

# --- Tlak / Napeti ----------------------------------------------------------
TLAK = _cat("Tlak / Napětí", "Pressure / Stress", "Pa", [
    Unit("Pa",      "pascal",                       "pascal"),
    Unit("kPa",     "kilopascal",                   "kilopascal",        1e3),
    Unit("hPa",     "hektopascal (= mbar)",         "hectopascal (= mbar)", 100.0),
    Unit("MPa",     "megapascal (N/mm²)",           "megapascal (N/mm²)", 1e6),
    Unit("GPa",     "gigapascal",                   "gigapascal",        1e9),
    Unit("N/mm²",   "newton na mm² (= MPa)",        "newton per mm² (= MPa)", 1e6),
    Unit("N/cm²",   "newton na cm²",                "newton per cm²",    1e4),
    Unit("daN/mm²", "dekanewton na mm² (= hbar)",   "decanewton per mm² (= hbar)", 1e7),
    Unit("bar",     "bar",                          "bar",               1e5),
    Unit("mbar",    "milibar (= hPa)",              "millibar (= hPa)",  100.0),
    Unit("atm",     "atmosféra standardní",         "standard atmosphere", 101325.0),
    Unit("psi",     "libra-síla na palec čtvereční",     "pound-force per square inch", PSI),
    Unit("ksi",     "tisíc psi (kip/in²)", "thousand psi (kip/in²)", 1000 * PSI),
    Unit("Msi",     "milion psi",                   "million psi",       1e6 * PSI),
    Unit("psf",     "libra-síla na stopu čtvereční",     "pound-force per square foot", PSF),
    Unit("kgf/cm²", "kilogram-síla na cm²",         "kilogram-force per cm²", G0 / 1e-4),
    Unit("kgf/mm²", "kilogram-síla na mm²",         "kilogram-force per mm²", G0 / 1e-6),
    Unit("mmHg",    "milimetr rtuti (konvenční)",         "millimeter of mercury (conventional)", 133.322387415),
    Unit("Torr",    "torr (1/760 atm)",             "torr (1/760 atm)",  101325.0 / 760),
    Unit("inHg",    "palec rtuti (konvenční)",            "inch of mercury (conventional)", 3386.388640341),
    Unit("mmH₂O",   "milimetr vodního sloupce (konvenční)", "millimeter of water (conventional)", G0),
    Unit("inH₂O",   "palec vodního sloupce (konvenční)", "inch of water (conventional)", 1000 * G0 * IN),
])

# --- Rychlost ---------------------------------------------------------------
RYCHLOST = _cat("Rychlost", "Speed", "m/s", [
    Unit("m/s",    "metr za sekundu",               "meter per second"),
    Unit("km/h",   "kilometr za hodinu",            "kilometer per hour", 1 / 3.6),
    Unit("mm/s",   "milimetr za sekundu",           "millimeter per second", 1e-3),
    Unit("mm/ms",  "milimetr za milisekundu (= m/s)", "millimeter per millisecond (= m/s)", 1.0),
    Unit("kt",     "uzel (námořní míle za hodinu)", "knot (nautical mile per hour)", 1852.0 / 3600),
    Unit("mph",    "míle za hodinu",                "mile per hour",     1609.344 / 3600),
    Unit("ft/s",   "stopa za sekundu",              "foot per second",   FT),
    Unit("in/s",   "palec za sekundu",              "inch per second",   IN),
    Unit("ft/min", "stopa za minutu (stoupavost)",  "foot per minute (climb rate)", FT / 60),
])

# --- Zrychleni --------------------------------------------------------------
ZRYCHLENI = _cat("Zrychlení", "Acceleration", "m/s²", [
    Unit("m/s²",  "metr za sekundu na druhou",      "meter per second squared"),
    Unit("g",     "normální tíhové zrychlení (9.80665 m/s²)",       "standard gravity (9.80665 m/s²)", G0),
    Unit("mm/s²", "milimetr za sekundu na druhou",  "millimeter per second squared", 1e-3),
    Unit("mm/ms²", "milimetr za milisekundu na druhou", "millimeter per millisecond squared", 1e3),
    Unit("ft/s²", "stopa za sekundu na druhou",     "foot per second squared", FT),
    Unit("in/s²", "palec za sekundu na druhou",     "inch per second squared", IN),
])

# --- Hustota ----------------------------------------------------------------
HUSTOTA = _cat("Hustota", "Density", "kg/m³", [
    Unit("kg/m³",    "kilogram na metr krychlový",  "kilogram per cubic meter"),
    Unit("g/cm³",    "gram na cm³",                 "gram per cubic centimeter", 1e3),
    Unit("kg/L",     "kilogram na litr",            "kilogram per liter",    1e3),
    Unit("g/mm³",    "gram na mm³ (mm-g-ms)",       "gram per cubic millimeter (mm-g-ms)", 1e6),
    Unit("t/mm³",    "tuna na mm³ (Abaqus mm-t-s)", "tonne per cubic millimeter (Abaqus)", 1e3 / 1e-9),
    Unit("kg/mm³",   "kilogram na mm³",             "kilogram per cubic millimeter", 1 / 1e-9),
    Unit("lb/in³",   "libra na palec krychlový",    "pound per cubic inch",  LB / IN**3),
    Unit("lb/ft³",   "libra na stopu krychlovou",   "pound per cubic foot",  LB / FT**3),
    Unit("slug/ft³", "slug na stopu krychlovou",    "slug per cubic foot",   SLUG / FT**3),
    Unit("slinch/in³", "slinch na palec krychlový (lbf·s²/in⁴)", "slinch per cubic inch (lbf·s²/in⁴)", LBF / IN**4),
    Unit("lb/gal US", "libra na americký galon",    "pound per US gallon",   LB / GAL_US),
    Unit("lb/gal UK", "libra na britský galon",     "pound per imperial gallon", LB / GAL_UK),
])

# --- Moment sily ------------------------------------------------------------
MOMENT = _cat("Moment síly", "Moment / Torque", "N·m", [
    Unit("N·m",    "newtonmetr",                    "newton meter"),
    Unit("N·mm",   "newtonmilimetr",                "newton millimeter",  1e-3),
    Unit("kN·m",   "kilonewtonmetr",                "kilonewton meter",   1e3),
    Unit("daN·m",  "dekanewtonmetr",                "decanewton meter",   10.0),
    Unit("kgf·m",  "kilogram-síla metr",            "kilogram-force meter", G0),
    Unit("lbf·in", "libra-síla palec",              "pound-force inch",   LBF * IN),
    Unit("lbf·ft", "libra-síla stopa",              "pound-force foot",   LBF * FT),
    Unit("kip·in", "kip palec",                     "kip inch",           1000 * LBF * IN),
    Unit("kip·ft", "kip stopa",                     "kip foot",           1000 * LBF * FT),
    Unit("ozf·in", "unce-síla palec",               "ounce-force inch",   LBF / 16 * IN),
])

# --- Energie ----------------------------------------------------------------
ENERGIE = _cat("Energie / Práce", "Energy / Work", "J", [
    Unit("J",      "joule",                         "joule"),
    Unit("kJ",     "kilojoule",                     "kilojoule",          1e3),
    Unit("MJ",     "megajoule",                     "megajoule",          1e6),
    Unit("mJ",     "milijoule (= N·mm)",            "millijoule (= N·mm)", 1e-3),
    Unit("kWh",    "kilowatthodina",                "kilowatt hour",      3.6e6),
    Unit("Wh",     "watthodina",                    "watt hour",          3600.0),
    Unit("ft·lbf", "stopa libra-síla",              "foot pound-force",   LBF * FT),
    Unit("in·lbf", "palec libra-síla",              "inch pound-force",   LBF * IN),
    Unit("BTU",    "britská tepelná jednotka (IT)", "British thermal unit (IT)", BTU),
    Unit("cal",    "kalorie (IT)",                  "calorie (IT)",       4.1868),
    Unit("kcal",   "kilokalorie (IT)",              "kilocalorie (IT)",   4186.8),
])

# --- Vykon ------------------------------------------------------------------
VYKON = _cat("Výkon", "Power", "W", [
    Unit("W",        "watt",                        "watt"),
    Unit("kW",       "kilowatt",                    "kilowatt",           1e3),
    Unit("MW",       "megawatt",                    "megawatt",           1e6),
    Unit("hp",       "mechanická koňská síla (550 ft·lbf/s)", "horsepower (550 ft·lbf/s)", HP),
    Unit("PS",       "metrický kůň, k (75 kgf·m/s)",  "metric horsepower (75 kgf·m/s)", PS),
    Unit("ft·lbf/s", "stopa libra-síla za sekundu", "foot pound-force per second", LBF * FT),
    Unit("BTU/h",    "BTU (IT) za hodinu",               "BTU (IT) per hour",       BTU / 3600),
])

# --- Teplota (afinni) -------------------------------------------------------
TEPLOTA = _cat("Teplota", "Temperature", "K", [
    Unit("K",  "kelvin",                            "kelvin"),
    Unit("°C", "stupeň Celsia",                     "degree Celsius",
         to_base=lambda c: c + 273.15, from_base=lambda k: k - 273.15),
    Unit("°F", "stupeň Fahrenheita",                "degree Fahrenheit",
         to_base=lambda f: (f + 459.67) * 5 / 9,
         from_base=lambda k: k * 9 / 5 - 459.67),
    Unit("°R", "stupeň Rankina",                    "degree Rankine",
         to_base=lambda r: r * 5 / 9, from_base=lambda k: k * 9 / 5),
])

# --- Rozdil teplot (linearni, bez offsetu!) ---------------------------------
ROZDIL_TEPLOT = _cat("Rozdíl teplot (ΔT)", "Temperature Difference (ΔT)", "K", [
    Unit("K",  "kelvin (rozdíl)",                  "kelvin (difference)"),
    Unit("°C", "stupeň Celsia (rozdíl)",           "degree Celsius (difference)", 1.0),
    Unit("°F", "stupeň Fahrenheita (rozdíl)",      "degree Fahrenheit (difference)", 5 / 9),
    Unit("°R", "stupeň Rankina (rozdíl)",          "degree Rankine (difference)",    5 / 9),
])

# --- Kvadraticky moment prurezu ---------------------------------------------
KVADR_MOMENT = _cat("Kvadr. moment průřezu (I)", "Second Moment of Area (I)", "m⁴", [
    Unit("m⁴",  "metr na čtvrtou",                 "meter to the fourth"),
    Unit("cm⁴", "centimetr na čtvrtou",            "centimeter to the fourth", 1e-8),
    Unit("mm⁴", "milimetr na čtvrtou",             "millimeter to the fourth", 1e-12),
    Unit("in⁴", "palec na čtvrtou",                "inch to the fourth",   IN**4),
    Unit("ft⁴", "stopa na čtvrtou",                "foot to the fourth",   FT**4),
])

# --- Modul prurezu ----------------------------------------------------------
MODUL_PRUREZU = _cat("Modul průřezu (W, S)", "Section Modulus (W, S)", "m³", [
    Unit("m³",  "metr krychlový",                  "cubic meter"),
    Unit("cm³", "centimetr krychlový",             "cubic centimeter",    1e-6),
    Unit("mm³", "milimetr krychlový",              "cubic millimeter",    1e-9),
    Unit("in³", "palec krychlový",                 "cubic inch",          IN**3),
    Unit("ft³", "stopa krychlová",                 "cubic foot",          FT**3),
])

# --- Lomova houzevnatost ----------------------------------------------------
LOMOVA = _cat("Lomová houževnatost (K)", "Fracture Toughness (K)", "MPa·√m", [
    Unit("MPa·√m",   "megapascal odmocnina metru",  "megapascal root meter"),
    Unit("ksi·√in",  "ksi odmocnina palce",         "ksi root inch",
         factor=(1000 * PSI / 1e6) * math.sqrt(IN)),
    Unit("psi·√in",  "psi odmocnina palce",         "psi root inch",
         factor=(PSI / 1e6) * math.sqrt(IN)),
    Unit("N/mm^(3/2)", "newton na mm^(3/2)",          "newton per mm^(3/2)",
         factor=1 / math.sqrt(1000)),
])

# --- Plosna hmotnost --------------------------------------------------------
PLOSNA_HMOTNOST = _cat("Plošná hmotnost", "Areal Mass", "kg/m²", [
    Unit("kg/m²",  "kilogram na metr čtvereční",   "kilogram per square meter"),
    Unit("g/m²",   "gram na m² (gramáž tkaniny)",  "gram per square meter (fabric)", 1e-3),
    Unit("t/mm²",  "tuna na mm² (Abaqus mm-t-s)",  "tonne per mm² (Abaqus mm-t-s)", 1e9),
    Unit("lb/ft²", "libra na stopu čtvereční",      "pound per square foot", LB / FT**2),
    Unit("oz/yd²", "unce na yard čtvereční",        "ounce per square yard", (LB / 16) / 0.9144**2),
])

# --- Tuhost pruziny ---------------------------------------------------------
TUHOST = _cat("Tuhost (lineární)", "Linear Stiffness", "N/m", [
    Unit("N/m",    "newton na metr",                "newton per meter"),
    Unit("N/mm",   "newton na milimetr",            "newton per millimeter", 1e3),
    Unit("kN/m",   "kilonewton na metr",            "kilonewton per meter",  1e3),
    Unit("kN/mm",  "kilonewton na milimetr",        "kilonewton per millimeter", 1e6),
    Unit("lbf/in", "libra-síla na palec",           "pound-force per inch",  LBF / IN),
    Unit("lbf/ft", "libra-síla na stopu",           "pound-force per foot",  LBF / FT),
    Unit("kip/in", "kip na palec",                  "kip per inch",          1000 * LBF / IN),
])

# --- Liniove zatizeni / smykovy tok -----------------------------------------
LINIOVE_ZATIZENI = _cat("Liniové zatížení / smykový tok", "Running Load / Shear Flow", "N/m", [
    Unit("N/m",    "newton na metr",               "newton per meter"),
    Unit("N/mm",   "newton na milimetr (smyk. tok q)", "newton per millimeter (shear flow q)", 1e3),
    Unit("kN/m",   "kilonewton na metr",           "kilonewton per meter",  1e3),
    Unit("N/cm",   "newton na centimetr",          "newton per centimeter", 100.0),
    Unit("daN/mm", "dekanewton na milimetr",       "decanewton per millimeter", 1e4),
    Unit("lbf/in", "libra-síla na palec",          "pound-force per inch",  LBF / IN),
    Unit("lbf/ft", "libra-síla na stopu",          "pound-force per foot",  LBF / FT),
    Unit("kip/in", "kip na palec",                 "kip per inch",          1000 * LBF / IN),
    Unit("kip/ft", "kip na stopu",                 "kip per foot",          1000 * LBF / FT),
])

# --- Hmotnostni moment setrvacnosti ----------------------------------------
HMOT_MOMENT = _cat("Hmotnostní moment setrvačnosti", "Mass Moment of Inertia", "kg·m²", [
    Unit("kg·m²",    "kilogram metr čtvereční",     "kilogram square meter"),
    Unit("kg·mm²",   "kilogram milimetr čtvereční", "kilogram square millimeter", 1e-6),
    Unit("t·mm²",    "tuna milimetr čtvereční (Abaqus)", "tonne square millimeter (Abaqus)", 1e-3),
    Unit("g·cm²",    "gram centimetr čtvereční",    "gram square centimeter", 1e-7),
    Unit("lb·in²",   "libra palec čtvereční",       "pound square inch",     LB * IN**2),
    Unit("lb·ft²",   "libra stopa čtvereční",       "pound square foot",     LB * FT**2),
    Unit("slug·ft²", "slug stopa čtvereční",        "slug square foot",      SLUG * FT**2),
    Unit("slinch·in²", "slinch palec čtvereční (lbf·in·s²)", "slinch square inch (lbf·in·s²)", LBF * IN),
])

# --- Uhel -------------------------------------------------------------------
UHEL = _cat("Úhel", "Angle", "rad", [
    Unit("rad",  "radián",                          "radian"),
    Unit("°",    "stupeň",                          "degree",              math.pi / 180),
    Unit("mrad", "miliradián",                      "milliradian",         1e-3),
    Unit("′",    "úhlová minuta",                   "arcminute",           math.pi / 180 / 60),
    Unit("″",    "úhlová vteřina",                  "arcsecond",           math.pi / 180 / 3600),
    Unit("rev",  "otáčka",                          "revolution",          2 * math.pi),
])

# --- Uhlova rychlost --------------------------------------------------------
UHLOVA_RYCHLOST = _cat("Úhlová rychlost", "Angular Velocity", "rad/s", [
    Unit("rad/s", "radián za sekundu",              "radian per second"),
    Unit("°/s",   "stupeň za sekundu",              "degree per second",   math.pi / 180),
    Unit("rpm",   "otáčky za minutu",               "revolutions per minute", 2 * math.pi / 60),
    Unit("rps",   "otáčky za sekundu",              "revolutions per second", 2 * math.pi),
])

# --- Viskozita dynamicka ----------------------------------------------------
VISK_DYN = _cat("Viskozita dynamická (μ)", "Dynamic Viscosity (μ)", "Pa·s", [
    Unit("Pa·s",      "pascalsekunda",              "pascal second"),
    Unit("mPa·s",     "milipascalsekunda (= cP)",   "millipascal second (= cP)", 1e-3),
    Unit("P",         "poise",                      "poise",               0.1),
    Unit("cP",        "centipoise",                 "centipoise",          1e-3),
    Unit("lbf·s/ft²", "libra-síla sekunda na ft²",  "pound-force second per sq. ft", PSF),
    Unit("kg/(m·s)",  "kilogram na metr a sekundu (= Pa·s)", "kilogram per meter second (= Pa·s)", 1.0),
    Unit("lb/(ft·s)", "libra na stopu a sekundu",   "pound per foot second", LB / FT),
    Unit("slug/(ft·s)", "slug na stopu a sekundu (= lbf·s/ft²)", "slug per foot second (= lbf·s/ft²)", PSF),
])

# --- Viskozita kinematicka --------------------------------------------------
VISK_KIN = _cat("Viskozita kinematická (ν)", "Kinematic Viscosity (ν)", "m²/s", [
    Unit("m²/s",  "metr čtvereční za sekundu",      "square meter per second"),
    Unit("mm²/s", "milimetr čtvereční za s (= cSt)", "square millimeter per second (= cSt)", 1e-6),
    Unit("St",    "stokes",                         "stokes",              1e-4),
    Unit("cSt",   "centistokes",                    "centistokes",         1e-6),
    Unit("ft²/s", "stopa čtvereční za sekundu",     "square foot per second", FT**2),
])


# --- Hmotnostni prutok -------------------------------------------------------
HMOT_PRUTOK = _cat("Hmotnostní průtok", "Mass Flow Rate", "kg/s", [
    Unit("kg/s",   "kilogram za sekundu",           "kilogram per second"),
    Unit("g/s",    "gram za sekundu",               "gram per second",     1e-3),
    Unit("kg/min", "kilogram za minutu",            "kilogram per minute", 1 / 60),
    Unit("kg/h",   "kilogram za hodinu",            "kilogram per hour",   1 / 3600),
    Unit("lb/s",   "libra za sekundu",              "pound per second",    LB),
    Unit("lb/min", "libra za minutu",               "pound per minute",    LB / 60),
    Unit("lb/h",   "libra za hodinu",               "pound per hour",      LB / 3600),
])

# --- Merna spotreba tahova (TSFC, proudove motory) ---------------------------
SFC_TAH = _cat("Měrná spotřeba — tah (TSFC)", "Thrust SFC (TSFC)", "g/(kN·s)", [
    Unit("g/(kN·s)",   "gram na kilonewton a sekundu", "gram per kilonewton second"),
    Unit("mg/(N·s)",   "miligram na newton a sekundu", "milligram per newton second", 1.0),
    Unit("kg/(kN·h)",  "kilogram na kilonewton a hodinu", "kilogram per kilonewton hour", 1e3 / 3600),
    Unit("lb/(lbf·h)", "libra na libru-sílu a hodinu", "pound per pound-force hour",
         factor=1e6 * LB / (LBF * 3600)),
    Unit("kg/(kgf·h)", "kilogram na kilopond a hodinu", "kilogram per kilogram-force hour",
         factor=1e6 / (G0 * 3600)),
])

# --- Merna spotreba vykonova (BSFC, pistove motory) ---------------------------
SFC_VYKON = _cat("Měrná spotřeba — výkon (BSFC)", "Power SFC (BSFC)", "g/(kW·h)", [
    Unit("g/(kW·h)",  "gram na kilowatthodinu",       "gram per kilowatt hour"),
    Unit("kg/(kW·h)", "kilogram na kilowatthodinu",   "kilogram per kilowatt hour", 1e3),
    Unit("lb/(hp·h)", "libra na mechanickou koňskou sílu a hodinu", "pound per horsepower hour",
         factor=1e6 * LB / (HP)),
    Unit("g/(PS·h)",  "gram na koně (metr.) a hodinu", "gram per metric horsepower hour",
         factor=1e3 / (PS)),
])


# --- Delkova hmotnost ---------------------------------------------------------
DELKOVA_HMOTNOST = _cat("Délková hmotnost", "Linear Mass Density", "kg/m", [
    Unit("kg/m",    "kilogram na metr",             "kilogram per meter"),
    Unit("g/m",     "gram na metr",                 "gram per meter",      1e-3),
    Unit("kg/mm",   "kilogram na milimetr",         "kilogram per millimeter", 1e3),
    Unit("t/mm",    "tuna na milimetr (Abaqus mm-t-s)", "tonne per millimeter (Abaqus mm-t-s)", 1e6),
    Unit("lb/ft",   "libra na stopu",               "pound per foot",      LB / FT),
    Unit("lb/in",   "libra na palec",               "pound per inch",      LB / IN),
    Unit("slug/ft", "slug na stopu",                "slug per foot",       SLUG / FT),
    Unit("tex",     "tex (g/km, vlákna)",           "tex (g/km, fibres)",  1e-6),
])

# --- Torzni (rotacni) tuhost --------------------------------------------------
ROTACNI_TUHOST = _cat("Tuhost (rotační)", "Rotational Stiffness", "N·m/rad", [
    Unit("N·m/rad",    "newtonmetr na radián",      "newton meter per radian"),
    Unit("N·m/°",      "newtonmetr na stupeň",      "newton meter per degree", 180 / math.pi),
    Unit("N·mm/rad",   "newtonmilimetr na radián",  "newton millimeter per radian", 1e-3),
    Unit("lbf·in/rad", "libra-síla palec na radián", "pound-force inch per radian", LBF * IN),
    Unit("lbf·in/°",   "libra-síla palec na stupeň", "pound-force inch per degree", LBF * IN * 180 / math.pi),
    Unit("lbf·ft/rad", "libra-síla stopa na radián", "pound-force foot per radian", LBF * FT),
])

# --- Ohybova a torzni tuhost prurezu ------------------------------------------
TUHOST_PRUREZU = _cat("Tuhost průřezu (EI, GJ)", "Section Rigidity (EI, GJ)", "N·m²", [
    Unit("N·m²",    "newton metr čtvereční",        "newton square meter"),
    Unit("N·mm²",   "newton milimetr čtvereční",    "newton square millimeter", 1e-6),
    Unit("kN·m²",   "kilonewton metr čtvereční",    "kilonewton square meter", 1e3),
    Unit("lbf·in²", "libra-síla palec čtvereční",   "pound-force square inch", LBF * IN**2),
    Unit("lbf·ft²", "libra-síla stopa čtvereční",   "pound-force square foot", LBF * FT**2),
    Unit("kip·in²", "kip palec čtvereční",          "kip square inch",     1000 * LBF * IN**2),
])

# --- Pomerna deformace ----------------------------------------------------------
DEFORMACE = _cat("Poměrná deformace (ε)", "Strain (ε)", "m/m", [
    Unit("m/m", "bezrozměrně (mm/mm, in/in)",       "dimensionless (mm/mm, in/in)"),
    Unit("µε",  "mikrostrain (µm/m)",               "microstrain (µm/m)",  1e-6),
    Unit("%",   "procento",                         "percent",             1e-2),
    Unit("‰",   "promile (mm/m)",                   "per mille (mm/m)",    1e-3),
])

# --- Lomova energie -------------------------------------------------------------
LOMOVA_ENERGIE = _cat("Lomová energie (G)", "Fracture Energy (G)", "J/m²", [
    Unit("J/m²",       "joule na metr čtvereční",   "joule per square meter"),
    Unit("kJ/m²",      "kilojoule na metr čtvereční (= N/mm)", "kilojoule per square meter (= N/mm)", 1e3),
    Unit("N/mm",       "newton na milimetr (mJ/mm²)", "newton per millimeter (mJ/mm²)", 1e3),
    Unit("in·lbf/in²", "palec libra-síla na palec čtvereční", "inch pound-force per square inch", LBF / IN),
    Unit("ft·lbf/in²", "stopa libra-síla na palec čtvereční", "foot pound-force per square inch", LBF * FT / IN**2),
])

# --- Frekvence ------------------------------------------------------------------
FREKVENCE = _cat("Frekvence", "Frequency", "Hz", [
    Unit("Hz",    "hertz (cyklus za sekundu)",      "hertz (cycle per second)"),
    Unit("rad/s", "úhlová frekvence ω = 2πf",       "angular frequency ω = 2πf", 1 / (2 * math.pi)),
    Unit("kHz",   "kilohertz",                      "kilohertz",           1e3),
    Unit("1/min", "cyklů za minutu (CPM)",          "cycles per minute (CPM)", 1 / 60),
])

# --- Objemovy prutok ------------------------------------------------------------
OBJ_PRUTOK = _cat("Objemový průtok", "Volumetric Flow Rate", "m³/s", [
    Unit("m³/s",       "metr krychlový za sekundu", "cubic meter per second"),
    Unit("m³/h",       "metr krychlový za hodinu",  "cubic meter per hour", 1 / 3600),
    Unit("L/s",        "litr za sekundu",           "liter per second",    1e-3),
    Unit("L/min",      "litr za minutu",            "liter per minute",    1e-3 / 60),
    Unit("L/h",        "litr za hodinu",            "liter per hour",      1e-3 / 3600),
    Unit("gal US/min", "americký galon za minutu (GPM)", "US gallon per minute (GPM)", GAL_US / 60),
    Unit("gal US/h",   "americký galon za hodinu (GPH)", "US gallon per hour (GPH)", GAL_US / 3600),
    Unit("ft³/min",    "stopa krychlová za minutu (CFM)", "cubic foot per minute (CFM)", FT**3 / 60),
])

# --- Teplotni roztaznost --------------------------------------------------------
ROZTAZNOST = _cat("Teplotní roztažnost (α)", "Thermal Expansion (α)", "1/K", [
    Unit("1/K",         "na kelvin (= 1/°C)",       "per kelvin (= 1/°C)"),
    Unit("µm/(m·K)",    "mikrometr na metr a kelvin (10⁻⁶/K)", "micrometer per meter kelvin (10⁻⁶/K)", 1e-6),
    Unit("1/°F",        "na stupeň Fahrenheita (= 1/°R)", "per degree Fahrenheit (= 1/°R)", 9 / 5),
    Unit("µin/(in·°F)", "mikropalec na palec a °F (10⁻⁶/°F)", "microinch per inch °F (10⁻⁶/°F)", 1e-6 * 9 / 5),
])

# --- Merna energie --------------------------------------------------------------
MERNA_ENERGIE = _cat("Měrná energie / výhřevnost", "Specific Energy / Heating Value", "J/kg", [
    Unit("J/kg",      "joule na kilogram (= m²/s²)", "joule per kilogram (= m²/s²)"),
    Unit("kJ/kg",     "kilojoule na kilogram",      "kilojoule per kilogram", 1e3),
    Unit("MJ/kg",     "megajoule na kilogram",      "megajoule per kilogram", 1e6),
    Unit("Wh/kg",     "watthodina na kilogram",     "watt hour per kilogram", 3600.0),
    Unit("BTU/lb",    "BTU (IT) na libru",          "BTU (IT) per pound",  BTU / LB),
    Unit("ft·lbf/lb", "stopa libra-síla na libru",  "foot pound-force per pound", LBF * FT / LB),
])

# --- Merna tepelna kapacita -----------------------------------------------------
MERNE_TEPLO = _cat("Měrné teplo (c), plyn. konst. (r)", "Specific Heat (c), Gas Constant (R)", "J/(kg·K)", [
    Unit("J/(kg·K)",       "joule na kilogram a kelvin", "joule per kilogram kelvin"),
    Unit("kJ/(kg·K)",      "kilojoule na kilogram a kelvin", "kilojoule per kilogram kelvin", 1e3),
    Unit("BTU/(lb·°R)",    "BTU (IT) na libru a °R (= °F)", "BTU (IT) per pound °R (= °F)", BTU / LB * 9 / 5),
    Unit("ft·lbf/(lb·°R)", "stopa libra-síla na libru a °R", "foot pound-force per pound °R", LBF * FT / LB * 9 / 5),
    Unit("ft·lbf/(slug·°R)", "stopa libra-síla na slug a °R", "foot pound-force per slug °R", LBF * FT / SLUG * 9 / 5),
])

# --- Tepelna vodivost -----------------------------------------------------------
TEP_VODIVOST = _cat("Tepelná vodivost (λ)", "Thermal Conductivity (k)", "W/(m·K)", [
    Unit("W/(m·K)",        "watt na metr a kelvin (= mW/(mm·K))", "watt per meter kelvin (= mW/(mm·K))"),
    Unit("BTU/(h·ft·°F)",  "BTU (IT) na hodinu, stopu a °F", "BTU (IT) per hour foot °F", BTU / 3600 / FT * 9 / 5),
    Unit("BTU·in/(h·ft²·°F)", "BTU (IT) palec na hodinu, ft² a °F", "BTU (IT) inch per hour sq. ft °F",
         BTU * IN / 3600 / FT**2 * 9 / 5),
    Unit("W/(mm·K)",       "watt na milimetr a kelvin", "watt per millimeter kelvin", 1e3),
])

# --- Hustota tepelneho toku -----------------------------------------------------
TEPELNY_TOK = _cat("Hustota tepelného toku", "Heat Flux", "W/m²", [
    Unit("W/m²",        "watt na metr čtvereční",   "watt per square meter"),
    Unit("kW/m²",       "kilowatt na metr čtvereční", "kilowatt per square meter", 1e3),
    Unit("W/cm²",       "watt na centimetr čtvereční", "watt per square centimeter", 1e4),
    Unit("W/mm²",       "watt na milimetr čtvereční", "watt per square millimeter", 1e6),
    Unit("BTU/(h·ft²)", "BTU (IT) na hodinu a ft²", "BTU (IT) per hour sq. ft", BTU / 3600 / FT**2),
    Unit("BTU/(s·ft²)", "BTU (IT) na sekundu a ft²", "BTU (IT) per second sq. ft", BTU / FT**2),
])

# --- Impuls -----------------------------------------------------------------------
IMPULS = _cat("Impuls síly", "Impulse", "N·s", [
    Unit("N·s",   "newtonsekunda (= kg·m/s)",       "newton second (= kg·m/s)"),
    Unit("kN·s",  "kilonewtonsekunda",              "kilonewton second",   1e3),
    Unit("lbf·s", "libra-síla sekunda",             "pound-force second",  LBF),
])

# --- Specificky impuls --------------------------------------------------------------
SPEC_IMPULS = _cat("Specifický impuls (Isp)", "Specific Impulse (Isp)", "m/s", [
    Unit("s",      "sekunda (Isp = v/g₀)",          "second (Isp = v/g₀)", G0),
    Unit("m/s",    "efektivní výtoková rychlost v (= N·s/kg)", "effective exhaust velocity v (= N·s/kg)"),
    Unit("km/s",   "efektivní výtoková rychlost v", "effective exhaust velocity v", 1e3),
    Unit("ft/s",   "efektivní výtoková rychlost v", "effective exhaust velocity v", FT),
])


# ---------------------------------------------------------------------------
# Skupiny pro seznam v prevodniku (cesky, anglicky, kategorie)
# ---------------------------------------------------------------------------
GROUPS = [
    ("Geometrie", "Geometry",
     [DELKA, PLOCHA, OBJEM, UHEL, KVADR_MOMENT, MODUL_PRUREZU]),
    ("Hmotnost", "Mass",
     [HMOTNOST, HUSTOTA, DELKOVA_HMOTNOST, PLOSNA_HMOTNOST, HMOT_MOMENT]),
    ("Síly a tuhosti", "Forces and Stiffness",
     [SILA, MOMENT, LINIOVE_ZATIZENI, TUHOST, ROTACNI_TUHOST, TUHOST_PRUREZU]),
    ("Napětí a lom", "Stress and Fracture",
     [TLAK, DEFORMACE, LOMOVA, LOMOVA_ENERGIE]),
    ("Pohyb", "Motion",
     [RYCHLOST, ZRYCHLENI, UHLOVA_RYCHLOST, FREKVENCE]),
    ("Proudění", "Flow",
     [VISK_DYN, VISK_KIN, HMOT_PRUTOK, OBJ_PRUTOK]),
    ("Energie a teplo", "Energy and Heat",
     [ENERGIE, VYKON, TEPLOTA, ROZDIL_TEPLOT, ROZTAZNOST, MERNA_ENERGIE,
      MERNE_TEPLO, TEP_VODIVOST, TEPELNY_TOK]),
    ("Pohon", "Propulsion",
     [SFC_TAH, SFC_VYKON, IMPULS, SPEC_IMPULS]),
]
