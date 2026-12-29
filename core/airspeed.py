"""Prevody rychlosti letu: CAS / EAS / TAS / Mach (subsonicke, stlacitelne).

Definice:
  TAS - skutecna vzdusna rychlost
  EAS - ekvivalentni: 1/2 rho0 EAS^2 = 1/2 rho TAS^2  =>  EAS = TAS*sqrt(sigma)
  CAS - kalibrovana: rychlost, ktera by na hladine more ve standardni
        atmosfere dala stejny impaktni tlak q_c (kompresibilni Bernoulli);
        IAS = CAS + pristrojova a polohova chyba (nelze obecne spocitat)
  M   - Machovo cislo TAS/a
  q   - dynamicky tlak 1/2 rho TAS^2 (= gamma/2 p M^2)
  q_c - impaktni tlak (celkovy minus staticky, to co meri pitot)

Vzorce (izentropicke, plati pro M <= 1):
  q_c = p*[(1 + (gamma-1)/2 M^2)^(gamma/(gamma-1)) - 1]
  CAS = a0*sqrt( 2/(gamma-1) * [(q_c/p0 + 1)^((gamma-1)/gamma) - 1] )

Pro M > 1 by bylo nutne pouzit Rayleighovu pitotovu formuli (razova
vlna pred snimacem) - mimo rozsah teto aplikace. Totez plati pro CAS nad
rychlosti zvuku u hladiny more, coz pod hladinou more nastane i pri M < 1.
"""

import math
from dataclasses import dataclass

from core.isa import IsaResult, AtmosphereError, GAMMA, P0, RHO0, T0, R

A0 = math.sqrt(GAMMA * R * T0)     # rychlost zvuku na hladine more (340.294 m/s)

_MACH_TOL = 1e-9

KINDS = ["TAS", "EAS", "CAS", "Mach"]


@dataclass(frozen=True)
class SpeedResult:
    tas: float     # [m/s]
    eas: float     # [m/s]
    cas: float     # [m/s]
    mach: float    # [-]
    q: float       # dynamicky tlak [Pa]
    qc: float      # impaktni tlak [Pa]


# log1p/expm1: (1 + x)^n - 1 by pri malych rychlostech ztratilo vsechny cislice
def _qc_from_mach(mach: float, p: float) -> float:
    return p * math.expm1(GAMMA / (GAMMA - 1)
                          * math.log1p((GAMMA - 1) / 2 * mach**2))


def _mach_from_qc(qc: float, p: float) -> float:
    return math.sqrt(2 / (GAMMA - 1)
                     * math.expm1((GAMMA - 1) / GAMMA * math.log1p(qc / p)))


def _subsonic(mach: float, key: str) -> float:
    """Pusti M <= 1; zaokrouhlovaci chybu tesne nad 1 srovna na 1."""
    if mach > 1.0 + _MACH_TOL:
        raise AtmosphereError(key)
    return min(mach, 1.0)


def speeds(atm: IsaResult, value: float, kind: str) -> SpeedResult:
    """Prepocet rychlosti v dane atmosfere (vystup z isa()/isa_h()).

    value: rychlost [m/s], u kind="Mach" Machovo cislo [-]
    kind:  "TAS" | "EAS" | "CAS" | "Mach"
    """
    if not (0 <= value < math.inf):          # chyti i nan
        raise AtmosphereError("as_err_negative")
    sqrt_sigma = math.sqrt(atm.sigma)

    if kind == "TAS":
        mach = value / atm.a
    elif kind == "EAS":
        mach = value / sqrt_sigma / atm.a
    elif kind == "Mach":
        mach = value
    elif kind == "CAS":
        m0 = _subsonic(value / A0, "as_cas_range")
        qc = _qc_from_mach(m0, P0)           # q_c z definice CAS
        mach = _mach_from_qc(qc, atm.p)
    else:
        raise AtmosphereError("as_err_kind", kind=kind)

    mach = _subsonic(mach, "as_supersonic")

    tas = mach * atm.a
    eas = tas * sqrt_sigma
    qc = _qc_from_mach(mach, atm.p)
    cas = A0 * _subsonic(_mach_from_qc(qc, P0), "as_cas_range")
    q = 0.5 * atm.rho * tas**2
    return SpeedResult(tas=tas, eas=eas, cas=cas, mach=mach, q=q, qc=qc)
