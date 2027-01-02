<h1>
  <img src="icon.png" alt="" width="44" valign="middle">
  AE_UNITS
</h1>

Desktop utility for aerospace engineers and designers. Replaces ad-hoc Google searches for unit conversions, atmospheric data, and FEM/CFD solver unit systems. Bilingual — CS / EN; the first start follows the Windows display language.

[![Tests](https://github.com/mrSpringpeace/AE_UNITS/actions/workflows/tests.yml/badge.svg)](https://github.com/mrSpringpeace/AE_UNITS/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)
[![Discord](https://img.shields.io/badge/Discord-join%20server-5865F2?logo=discord&logoColor=white)](https://discord.gg/qHYEwrkfWm)

![AE_UNITS screenshot](docs/screenshot.png)

---

## Features

### Unit Converter
42 categories, 282 units — SI and imperial, covering the units found in Niu and Bruhn literature. Categories are grouped by field: geometry, mass, forces and stiffness, stress and fracture, motion, flow, energy and heat, propulsion.

Live recalculation as you type. Entire table of all units updated at once — one glance answers "100 KTAS = ? m/s = ? km/h = ? ft/s". Click a table row to make it the target unit, double-click to copy the value. Type a unit into the search box (e.g. `psi`, `kg/m3`) to jump straight to its category.

Input accepts a decimal point or comma and grouped thousands (`1,234.5`, `1.234,5`, `1 234,5`). A lone `210,000` is read as 210 and the app says so, instead of silently being off by a factor of 1000. Temperatures below absolute zero are rejected, and the fixed format switches to scientific notation rather than showing steel density in t/mm³ as `0.000000`.

| Category | Notable units |
|---|---|
| Length | m, mm, µm, in, mil, ft, NM |
| Speed | m/s, mm/s, mm/ms, kt, ft/min, mph |
| Pressure / Stress | Pa, hPa, MPa, psi, ksi, Msi, psf, daN/mm², inHg, inH₂O |
| Force | N, kN, lbf, kip, kgf |
| Mass | kg, slug, slinch (lbf·s²/in) |
| Density | kg/m³, t/mm³ (Abaqus), g/mm³, slinch/in³, lb/in³, slug/ft³, lb/gal |
| Second Moment of Area | m⁴, mm⁴, in⁴ |
| Strain | m/m, µε, % |
| Fracture Toughness / Energy | MPa·√m, ksi·√in · J/m², in·lbf/in² |
| Stiffness | N/mm, lbf/in · N·m/rad, lbf·in/° · EI/GJ in N·mm², lbf·in² |
| Areal / Linear Mass | kg/m · kg/m², g/m², oz/yd² (fabric) |
| Temperature | K, °C, °F, °R — plus a separate ΔT category (no offset!) |
| Running Load / Shear Flow | N/mm, kN/m, lbf/in, lbf/ft |
| Mass / Volumetric Flow | kg/s, kg/h, lb/h · L/min, GPM, GPH, CFM |
| Heat | α in µm/(m·K), specific heat, conductivity, heat flux |
| SFC | TSFC g/(kN·s), lb/(lbf·h) · BSFC g/(kW·h), lb/(hp·h) |
| Impulse / Isp | N·s, lbf·s · s, m/s |
| … and more | moment, energy, power, viscosity, frequency, angular velocity… |

### Solver Unit Systems
Pick a solver → see consistent unit system combinations with reference material values:

- **Abaqus** — SI (m), SI (mm/t/s), US (in/slinch), US (ft/slug)
- **Nastran** — same + `WTMASS` note for lb/in³ density models
- **OpenFOAM** — SI (the default); note on kinematic pressure p/ρ for incompressible solvers
- **PAM-CRASH** — (mm/g/ms) → MPa and (mm/kg/ms) → GPa crash systems

Each table includes reference material properties (steel, aluminium) in every unit system.

### ISA Atmosphere
ISA / US Standard Atmosphere 1976, −2 to 86 km.

- Input: altitude in m / ft / km / FL — **geometric or pressure altitude** (toggle), optional ΔISA offset
- Output: T, p, ρ, speed of sound (m/s + kt), dynamic and kinematic viscosity, σ, δ, θ, **1/√σ** (TAS↔EAS factor), geometric / geopotential / **density altitude**
- Built-in **σ/δ/θ profile plot** with a marker at the current altitude (native canvas — no plotting library needed)

### Airspeed Calculator
Compressible subsonic conversions tied to the ISA model:

- Input: altitude (pressure or geometric) + ΔISA + speed as **CAS / EAS / TAS / Mach** in kt, km/h, m/s, mph, ft/s
- Output: all four speed definitions side by side, dynamic pressure **q = ½ρV²** (Pa + psf), impact pressure q_c, speed of sound, 1/√σ
- Honest about IAS: IAS = CAS + instrument/position error — the app says "IAS ≈ CAS" instead of pretending to know your calibration curve

### Materials Reference
29 common aerospace materials with **SI and imperial side by side**, full-text search, and user-editable library:

Al 2024-T3, 2014-T6, 6061-T6, 6082-T6, 7075-T6/-T73, 7050-T7451, 5052-H32 · Mg AZ31B · Ti-6Al-4V, Ti-3Al-2.5V, Ti Grade 2 · Steel 4130, 4340, 300M, 17-4PH, 15-5PH, 304 · Inconel 718 · C/epoxy UD, fabric and quasi-isotropic · E-glass/epoxy · Kevlar 49/epoxy · Sitka spruce · Birch ply · Rohacell 51 IG · Divinycell H80 · Balsa

Add your own materials — saved automatically to `user_materials.json`. Export/import JSON libraries to share with colleagues.

### Table export
Any table (converter, solver systems, ISA, airspeed, materials) can be copied to the clipboard as TSV (pastes straight into Excel) or saved as CSV — two toolbar buttons, always acting on the active tab.

> ⚠️ Indicative typical values only. For structural substantiation use MMPDS / CMH-17 or the material data sheet.

---

## Installation

**Requirements:** Python 3.11+, Windows (primary); Linux/macOS may work for development.

```bash
pip install -r requirements.txt
python main.py
```

User settings and custom materials are stored next to the sources in development, or in `%APPDATA%\AE_UNITS` for frozen builds. Place an empty file named `portable` next to the `.exe` to keep data beside the executable instead.

### Standalone executable (no Python required)
Pre-built `.exe` releases are available on the [Releases](../../releases) page.

To build yourself (PyInstaller):
```bash
pip install -r requirements-build.txt
BUILD_EXE.bat
```
Or equivalently:
```bash
python -m PyInstaller --noconfirm main.spec
```
(`main.spec` collects CustomTkinter assets and produces `dist\AE_UNITS.exe`.)

Nuitka alternative: `BUILD_EXE_NUIT.bat`

---

## Project structure

```
AE_UNITS/
├── main.py
├── requirements.txt
├── requirements-build.txt
├── main.spec              # PyInstaller (collects CustomTkinter)
├── core/
│   ├── units.py           # unit definitions and conversion engine
│   ├── isa.py             # ISA 1976 model + pressure/density altitude inversion
│   ├── airspeed.py        # CAS/EAS/TAS/Mach compressible conversions
│   ├── parsing.py         # reading numbers from input fields
│   ├── formatting.py      # global number format state
│   ├── i18n.py            # localization engine (CS / EN)
│   ├── paths.py           # resource / writable dirs (dev, PyInstaller, Nuitka)
│   ├── settings.py        # persistent user settings (settings.json)
│   └── user_materials.py  # custom material persistence
├── data/
│   ├── solver_systems.py  # FEM/CFD unit system tables
│   └── materials.py       # built-in material database (CS + EN)
├── lang/
│   ├── cs.py              # Czech UI strings
│   └── en.py              # English UI strings + quantity map
├── gui/
│   ├── app.py             # main window, toolbar (format, theme, language, export)
│   ├── theme.py           # grey/light/dark palettes, fonts, widget colours
│   ├── inputs.py          # shared numeric input handling
│   ├── export.py          # table → CSV / clipboard
│   ├── tab_converter.py
│   ├── tab_solvers.py
│   ├── tab_isa.py
│   ├── tab_airspeed.py
│   ├── tab_materials.py
│   └── dialog_material.py
├── docs/
│   └── screenshot.png
└── tests/
    ├── reference_factors.py   # independent factors (generated with pint)
    ├── test_units.py
    ├── test_numbers.py
    ├── test_isa.py
    ├── test_airspeed.py
    ├── test_materials.py
    ├── test_user_materials.py
    └── test_settings.py
```

---

## Conversion accuracy

Conversion factors follow the exact definitions (SI, NIST SP 811) where they exist:

| Factor | Value |
|---|---|
| 1 in | = 0.0254 m (exact) |
| 1 lb | = 0.45359237 kg (exact) |
| 1 lbf | = 4.4482216152605 N (exact) |
| g₀ | = 9.80665 m/s² (exact) |

The test suite compares every linear unit with an independent factor generated by the [pint](https://pint.readthedocs.io) library, checks known values from aerospace literature (Niu, Bruhn), runs a roundtrip test across all units, and validates the airspeed calculator against the classic M 0.80 / FL350 ≈ 272 KCAS reference point.

---

## Roadmap

- [x] Dynamic pressure calculator (q = ½ρV²) from ISA + airspeed → **Airspeed tab**
- [x] Export table to CSV / clipboard
- [x] Pressure-altitude input and density altitude in the ISA tab
- [x] Unit search across categories
- [x] ISA atmosphere profile plot (σ/δ/θ, native canvas)
- [x] More materials (29 entries: further Al alloys, Ti, steels, composites, cores)
- [x] v0.42 — ISA endpoint/ΔISA fixes, EN materials & OpenFOAM labels, portable/APPDATA data dir, packaging fixes
- [x] v0.43 — 14 new categories and 122 more units, safer number input and display, grey/light/dark themes shared with BEAMER and SECTIONER
- [x] v0.43.1 — the first start follows the Windows display language

---

## Community

Questions, feedback, or feature ideas? Join the [AE_UNITS Discord server](https://discord.gg/qHYEwrkfWm).

---

## License

MIT
