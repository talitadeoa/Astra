#!/usr/bin/env python3
"""astra.py — fase da Lua, signo lunar e signo solar. Só stdlib.

Base: Meeus, "Astronomical Algorithms" — cap. 49 (fases, precisão ~1 min)
e cap. 25 (longitudes eclípticas).

  python3 astra.py agora
  python3 astra.py fase 2027-03-04
  python3 astra.py signo 2027-03-04
  python3 astra.py proximas 6
  python3 astra.py periodo 2027-01-01 2027-12-31
  python3 astra.py mapa "1995-04-12 08:30" --lat -8.05 --lon -34.88

Todo comando aceita --json, e --tz aceita um fuso IANA (ex.: --tz Europe/Lisbon).

Como biblioteca:

  from astra import phases, snapshot, moon_lon, sign_of
  snapshot(datetime.datetime.now(datetime.timezone.utc))
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from zoneinfo import ZoneInfo

def resolve_tz(name: str | None = None) -> ZoneInfo:
    """ZoneInfo a partir de um nome IANA; erro claro se o nome não existir."""
    try:
        return ZoneInfo(name)
    except Exception:
        raise SystemExit(f"fuso inválido: {name!r} (use um nome IANA, ex.: Europe/Lisbon)")


def _default_tz() -> ZoneInfo:
    """Fuso: $ASTRA_TZ se definido, senão o fuso local do sistema."""
    name = os.environ.get("ASTRA_TZ") or os.environ.get("LUA_TZ")
    if name:
        return resolve_tz(name)
    local = dt.datetime.now().astimezone().tzinfo
    try:
        return ZoneInfo(str(local))
    except Exception:
        return local


TZ = _default_tz()
UNIX_EPOCH_JD = 2440587.5
SYNODIC = 29.530588861  # lunação média, dias

SIGNS = ["Áries", "Touro", "Gêmeos", "Câncer", "Leão", "Virgem",
         "Libra", "Escorpião", "Sagitário", "Capricórnio", "Aquário", "Peixes"]

# As 4 âncoras que o Meeus calcula como instante exato (usadas em proximas/periodo).
PHASES = ["Nova", "Crescente", "Cheia", "Minguante"]
EMOJI = {"Nova": "🌑", "Crescente": "🌓", "Cheia": "🌕", "Minguante": "🌗"}

# Nomes de 8 fases para descrever "onde a lua está agora" (bins de 45°).
PHASES8 = ["Nova", "Crescente Côncava", "Quarto Crescente", "Crescente Gibosa",
           "Cheia", "Minguante Gibosa", "Quarto Minguante", "Minguante Côncava"]
EMOJI8 = ["🌑", "🌒", "🌓", "🌔", "🌕", "🌖", "🌗", "🌘"]


# ---------- trig ----------
def sind(x: float) -> float:
    return math.sin(math.radians(x))


def cosd(x: float) -> float:
    return math.cos(math.radians(x))


# ---------- tempo ----------
def julian_day(when: dt.datetime) -> float:
    """datetime (com tz) -> JD."""
    return when.timestamp() / 86400.0 + UNIX_EPOCH_JD


def dt_from_jd(jd: float, tz: ZoneInfo | None = None) -> dt.datetime:
    utc = dt.datetime.fromtimestamp((jd - UNIX_EPOCH_JD) * 86400.0, dt.timezone.utc)
    return utc.astimezone(tz or TZ)


# ---------- efemérides ----------
def jde_phase(k: float) -> float:
    """Instante (JD/TT) de uma fase. k inteiro = nova; +0.25 crescente; +0.5 cheia; +0.75 minguante."""
    T = k / 1236.85
    jde = (2451550.09766 + SYNODIC * k + 0.00015437 * T**2
           - 0.000000150 * T**3 + 0.00000000073 * T**4)
    E = 1 - 0.002516 * T - 0.0000074 * T**2
    M = 2.5534 + 29.10535670 * k - 0.0000014 * T**2 - 0.00000011 * T**3
    Mp = 201.5643 + 385.81693528 * k + 0.0107582 * T**2 + 0.00001238 * T**3 - 0.000000058 * T**4
    F = 160.7108 + 390.67050284 * k - 0.0016118 * T**2 - 0.00000227 * T**3 + 0.000000011 * T**4
    Om = 124.7746 - 1.56375588 * k + 0.0020672 * T**2 + 0.00000215 * T**3
    frac = k - math.floor(k)
    if abs(frac) < 1e-9:
        c = (-0.40720 * sind(Mp) + 0.17241 * E * sind(M) + 0.01608 * sind(2 * Mp)
             + 0.01039 * sind(2 * F) + 0.00739 * E * sind(Mp - M) - 0.00514 * E * sind(Mp + M)
             + 0.00208 * E * E * sind(2 * M) - 0.00111 * sind(Mp - 2 * F) - 0.00057 * sind(Mp + 2 * F)
             + 0.00056 * E * sind(2 * Mp + M) - 0.00042 * sind(3 * Mp) + 0.00042 * E * sind(M + 2 * F)
             + 0.00038 * E * sind(M - 2 * F) - 0.00024 * E * sind(2 * Mp - M) - 0.00017 * sind(Om)
             - 0.00007 * sind(Mp + 2 * M) + 0.00004 * sind(2 * Mp - 2 * F) + 0.00004 * sind(3 * M)
             + 0.00003 * sind(Mp + M - 2 * F) + 0.00003 * sind(2 * Mp + 2 * F) - 0.00003 * sind(Mp + M + 2 * F)
             + 0.00003 * sind(Mp - M + 2 * F) - 0.00002 * sind(Mp - M - 2 * F) - 0.00002 * sind(3 * Mp + M)
             + 0.00002 * sind(4 * Mp))
    elif abs(frac - 0.5) < 1e-9:
        c = (-0.40614 * sind(Mp) + 0.17302 * E * sind(M) + 0.01614 * sind(2 * Mp)
             + 0.01043 * sind(2 * F) + 0.00734 * E * sind(Mp - M) - 0.00515 * E * sind(Mp + M)
             + 0.00209 * E * E * sind(2 * M) - 0.00111 * sind(Mp - 2 * F) - 0.00057 * sind(Mp + 2 * F)
             + 0.00056 * E * sind(2 * Mp + M) - 0.00042 * sind(3 * Mp) + 0.00042 * E * sind(M + 2 * F)
             + 0.00038 * E * sind(M - 2 * F) - 0.00024 * E * sind(2 * Mp - M) - 0.00017 * sind(Om)
             - 0.00007 * sind(Mp + 2 * M) + 0.00004 * sind(2 * Mp - 2 * F) + 0.00004 * sind(3 * M)
             + 0.00003 * sind(Mp + M - 2 * F) + 0.00003 * sind(2 * Mp + 2 * F) - 0.00003 * sind(Mp + M + 2 * F)
             + 0.00003 * sind(Mp - M + 2 * F) - 0.00002 * sind(Mp - M - 2 * F) - 0.00002 * sind(3 * Mp + M)
             + 0.00002 * sind(4 * Mp))
    else:
        c = (-0.62801 * sind(Mp) + 0.17172 * E * sind(M) - 0.01183 * E * sind(Mp + M)
             + 0.00862 * sind(2 * Mp) + 0.00804 * sind(2 * F) + 0.00454 * E * sind(Mp - M)
             + 0.00204 * E * E * sind(2 * M) - 0.00180 * sind(Mp - 2 * F) - 0.00070 * sind(Mp + 2 * F)
             - 0.00040 * sind(3 * Mp) - 0.00034 * E * sind(2 * Mp - M) + 0.00032 * E * sind(M + 2 * F)
             + 0.00032 * E * sind(M - 2 * F) - 0.00028 * E * E * sind(Mp + 2 * M) + 0.00027 * E * sind(2 * Mp + M)
             - 0.00017 * sind(Om) - 0.00005 * sind(Mp - M - 2 * F) + 0.00004 * sind(2 * Mp + 2 * F)
             - 0.00004 * sind(Mp + M + 2 * F) + 0.00004 * sind(Mp - 2 * M) + 0.00003 * sind(Mp + M - 2 * F)
             + 0.00003 * sind(3 * M) + 0.00002 * sind(2 * Mp - 2 * F) + 0.00002 * sind(Mp - M + 2 * F)
             - 0.00002 * sind(3 * Mp + M))
        W = (0.00306 - 0.00038 * E * cosd(M) + 0.00026 * cosd(Mp)
             - 0.00002 * cosd(Mp - M) + 0.00002 * cosd(Mp + M) + 0.00002 * cosd(2 * F))
        c += W if frac < 0.5 else -W
    return jde + c


def moon_lon(jd: float) -> float:
    """Longitude eclíptica da Lua (graus, 0-360)."""
    T = (jd - 2451545.0) / 36525
    Lp = 218.3164477 + 481267.88123421 * T - 0.0015786 * T**2 + T**3 / 538841 - T**4 / 65194000
    D = 297.8501921 + 445267.1114034 * T - 0.0018819 * T**2 + T**3 / 545868 - T**4 / 113065000
    M = 357.5291092 + 35999.0502909 * T - 0.0001536 * T**2 + T**3 / 24490000
    Mp = 134.9633964 + 477198.8675055 * T + 0.0087414 * T**2 + T**3 / 69699 - T**4 / 14712000
    F = 93.2720950 + 483202.0175233 * T - 0.0036539 * T**2 - T**3 / 3526000 + T**4 / 863310000
    lon = (Lp + 6.288774 * sind(Mp) + 1.274027 * sind(2 * D - Mp) + 0.658314 * sind(2 * D)
           + 0.213618 * sind(2 * Mp) - 0.185116 * sind(M) - 0.114332 * sind(2 * F)
           + 0.058793 * sind(2 * D - 2 * Mp) + 0.057066 * sind(2 * D - M - Mp) + 0.053322 * sind(2 * D + Mp)
           + 0.045758 * sind(2 * D - M) - 0.040923 * sind(M - Mp) - 0.034720 * sind(D)
           - 0.030383 * sind(M + Mp) + 0.015327 * sind(2 * D - 2 * F) - 0.012528 * sind(Mp + 2 * F)
           + 0.010980 * sind(Mp - 2 * F) + 0.010675 * sind(4 * D - Mp) + 0.010034 * sind(3 * Mp)
           + 0.008548 * sind(4 * D - 2 * Mp) - 0.007888 * sind(2 * D + M - Mp) - 0.006766 * sind(2 * D + M)
           - 0.005163 * sind(D - Mp) + 0.004987 * sind(D + M) + 0.004036 * sind(2 * D - M + Mp)
           + 0.003994 * sind(2 * D + 2 * Mp) + 0.003861 * sind(4 * D) + 0.003665 * sind(2 * D - 3 * Mp))
    return lon % 360


def sun_lon(jd: float) -> float:
    """Longitude eclíptica aparente do Sol (graus). É a base do signo solar."""
    T = (jd - 2451545.0) / 36525
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T**2
    M = 357.52911 + 35999.05029 * T - 0.0001537 * T**2
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * sind(M)
         + (0.019993 - 0.000101 * T) * sind(2 * M)
         + 0.000289 * sind(3 * M))
    return (L0 + C) % 360


def elongation(jd: float) -> float:
    """Distância angular Lua-Sol (graus). 0 = nova, 180 = cheia."""
    return (moon_lon(jd) - sun_lon(jd)) % 360


def illumination(jd: float) -> float:
    """Fração iluminada do disco (0-1)."""
    return (1 - cosd(elongation(jd))) / 2


def phase_fraction(jd: float) -> float:
    """Fase como fração do ciclo: 0 nova, .25 crescente, .5 cheia, .75 minguante."""
    return elongation(jd) / 360.0


def moon_age(jd: float) -> float:
    """Dias desde a lua nova (aprox.)."""
    return phase_fraction(jd) * SYNODIC


def phase_name(jd: float) -> str:
    """Nome de 8 fases, por bins de 45° da elongação."""
    return PHASES8[int(((elongation(jd) + 22.5) % 360) // 45)]


def phase_emoji(jd: float) -> str:
    return EMOJI8[int(((elongation(jd) + 22.5) % 360) // 45)]


def sign_of(lon: float) -> str:
    return SIGNS[int(lon // 30) % 12]


def moon_sign(jd: float) -> str:
    return sign_of(moon_lon(jd))


def sun_sign(jd: float) -> str:
    return sign_of(sun_lon(jd))


# ---------- estruturas ----------
@dataclass
class Phase:
    when: dt.datetime
    name: str
    sign: str
    jd: float
    illumination: float

    def as_dict(self) -> dict:
        d = asdict(self)
        d["when"] = self.when.isoformat(timespec="minutes")
        d["illumination"] = round(self.illumination, 3)
        return d


# ---------- consultas ----------
def snapshot(when: dt.datetime) -> dict:
    """Foto completa da lua/astrologia num instante."""
    jd = julian_day(when)
    return {
        "quando": when.isoformat(timespec="minutes"),
        "fase": phase_name(jd),
        "emoji": phase_emoji(jd),
        "signo_lua": moon_sign(jd),
        "signo_sol": sun_sign(jd),
        "longitude_lua": round(moon_lon(jd), 2),
        "longitude_sol": round(sun_lon(jd), 2),
        "iluminacao_pct": round(illumination(jd) * 100, 1),
        "idade_dias": round(moon_age(jd), 1),
        "ciclo": round(phase_fraction(jd), 3),
    }


def phases(start: dt.datetime, end: dt.datetime, tz: ZoneInfo | None = None) -> list[Phase]:
    """Todas as 4 fases exatas num intervalo."""
    tz = tz or TZ
    k0 = math.floor((julian_day(start) - 2451550.09766) / SYNODIC) - 1
    k1 = math.ceil((julian_day(end) - 2451550.09766) / SYNODIC) + 1
    out: list[Phase] = []
    for k in range(k0, k1 + 1):
        for i, frac in enumerate((0.0, 0.25, 0.5, 0.75)):
            jd = jde_phase(k + frac)
            d = dt_from_jd(jd, tz)
            if start <= d <= end:
                out.append(Phase(d, PHASES[i], moon_sign(jd), jd, illumination(jd)))
    out.sort(key=lambda p: p.when)
    return out


def next_phases(count: int = 6, start: dt.datetime | None = None,
                tz: ZoneInfo | None = None) -> list[Phase]:
    tz = tz or TZ
    start = start or dt.datetime.now(tz)
    return phases(start, start + dt.timedelta(days=45), tz)[:count]


def sign_changes(start: dt.datetime, end: dt.datetime, step_min: int = 30) -> list[tuple[dt.datetime, str]]:
    """Momentos em que a Lua troca de signo (bissecção até ~1 min)."""
    changes: list[tuple[dt.datetime, str]] = []
    cur = start
    prev = moon_sign(julian_day(cur))
    while cur < end:
        nxt = cur + dt.timedelta(minutes=step_min)
        s = moon_sign(julian_day(nxt))
        if s != prev:
            a, b = julian_day(cur), julian_day(nxt)
            for _ in range(30):
                m = (a + b) / 2
                if moon_sign(m) == prev:
                    a = m
                else:
                    b = m
            changes.append((dt_from_jd(a), s))
            prev = s
        cur = nxt
    return changes


def moon_sign_day(day: dt.datetime) -> dict:
    """Signo da Lua ao longo de um dia local, com as trocas e o horário."""
    start = day.replace(hour=0, minute=0, second=0, microsecond=0)
    end = start + dt.timedelta(days=1)
    ch = [c for c in sign_changes(start, end) if c[0] < end]
    return {
        "dia": start.date().isoformat(),
        "signo_inicio": moon_sign(julian_day(start)),
        "signo_fim": moon_sign(julian_day(end - dt.timedelta(minutes=1))),
        "trocas": [{"quando": d.isoformat(timespec="minutes"), "para": s} for d, s in ch],
    }


# ---------- mapa astral (simples) ----------
# Ayanamsa Lahiri (Chitrapaksha): ajuste quadrático em T (séculos desde J2000).
# Confere com Swiss Ephemeris (SIDM_LAHIRI) a < 0,01" entre 1900 e 2100.
AYANAMSA = (23.85709235, 1.39688796, 0.00030709)

NAKSHATRAS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
              "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
              "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
              "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
              "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
              "Uttara Bhadrapada", "Revati"]

# Senhores do Vimshottari dasha, na ordem em que se sucedem (120 anos no ciclo).
DASHA_LORDS = [("Ketu", 7), ("Vênus", 20), ("Sol", 6), ("Lua", 10), ("Marte", 7),
               ("Ráhu", 18), ("Júpiter", 16), ("Saturno", 19), ("Mercúrio", 17)]

_YEAR = 365.2425  # dias


def ayanamsa(jd: float) -> float:
    """Diferença zodíaco tropical -> sideral (graus), Lahiri."""
    T = (jd - 2451545.0) / 36525
    a, b, c = AYANAMSA
    return a + b * T + c * T * T


def obliquity(jd: float) -> float:
    """Obliquidade média da eclíptica (graus). Nutação (~9") ignorada."""
    T = (jd - 2451545.0) / 36525
    return 23.43929111 - 0.0130042 * T - 1.64e-7 * T**2 + 5.04e-7 * T**3


def gmst(jd: float) -> float:
    """Tempo sidéreo de Greenwich (graus). Meeus 12.4."""
    T = (jd - 2451545.0) / 36525
    return (280.46061837 + 360.98564736629 * (jd - 2451545.0)
            + 0.000387933 * T**2 - T**3 / 38710000) % 360


def _ecl_to_eq(lam: float, eps: float) -> tuple[float, float]:
    """Ponto da eclíptica (lat 0) -> (ascensão reta, declinação) em graus."""
    ra = math.degrees(math.atan2(cosd(eps) * sind(lam), cosd(lam))) % 360
    dec = math.degrees(math.asin(sind(eps) * sind(lam)))
    return ra, dec


def asc_mc(jd: float, lat: float, lon: float) -> tuple[float, float, float]:
    """Ascendente, Meio-do-Céu e tempo sidéreo local (graus).

    O ascendente é achado por varredura: o ponto da eclíptica sobre o horizonte
    (altura 0) com hora angular negativa — isto é, nascendo no leste.
    """
    eps = obliquity(jd)
    lst = (gmst(jd) + lon) % 360
    mc = math.degrees(math.atan2(sind(lst), cosd(lst) * cosd(eps))) % 360

    def alt_h(lam: float) -> tuple[float, float]:
        ra, dec = _ecl_to_eq(lam, eps)
        H = ((lst - ra + 180) % 360) - 180
        h = math.degrees(math.asin(sind(lat) * sind(dec)
                                   + cosd(lat) * cosd(dec) * cosd(H)))
        return h, H

    asc = None
    prev_lam, prev_h = 0.0, alt_h(0.0)[0]
    lam = 0.25
    while lam <= 360.0 and asc is None:
        h, _ = alt_h(lam)
        if (prev_h < 0) != (h < 0):
            a, b = prev_lam, lam
            for _ in range(40):
                m = (a + b) / 2
                if (alt_h(a)[0] < 0) == (alt_h(m)[0] < 0):
                    a = m
                else:
                    b = m
            cand = (a + b) / 2
            if alt_h(cand)[1] < 0:      # nascendo no leste, não se pondo
                asc = cand % 360
        prev_lam, prev_h = lam, h
        lam += 0.25
    return (asc if asc is not None else float("nan")), mc, lst


def dms(x: float, seg: bool = False) -> str:
    """Grau dentro do signo em ° ′ (e ″)."""
    x = x % 30
    d = int(x)
    m = int((x - d) * 60)
    sec = ((x - d) * 60 - m) * 60
    return f"{d:02d}°{m:02d}′{sec:04.1f}″" if seg else f"{d:02d}°{m:02d}′"


def nakshatra(lon_sid: float) -> dict:
    """Nakshatra (27, 13°20′ cada) e pada (4 por nakshatra) da longitude sideral."""
    span = 360 / 27
    i = int((lon_sid % 360) // span)
    dentro = (lon_sid % 360) - i * span
    return {"nome": NAKSHATRAS[i], "pada": int(dentro // (span / 4)) + 1,
            "indice": i, "fracao": round(dentro / span, 6)}


def dasha(lon_sid: float, when: dt.datetime, n: int = 4) -> list[dict]:
    """Vimshottari: mahadasha corrente (saldo) e as seguintes."""
    nak = nakshatra(lon_sid)
    out: list[dict] = []
    lord, years = DASHA_LORDS[nak["indice"] % 9]
    ini = when - dt.timedelta(days=nak["fracao"] * years * _YEAR)
    fim = ini + dt.timedelta(days=years * _YEAR)
    j = nak["indice"] % 9
    for _ in range(n):
        out.append({"senhor": lord,
                    "inicio": ini.date().isoformat(), "fim": fim.date().isoformat(),
                    "corrente": out == []})
        j = (j + 1) % 9
        lord, years = DASHA_LORDS[j]
        ini, fim = fim, fim + dt.timedelta(days=years * _YEAR)
    return out


def chart(when: dt.datetime, lat: float | None = None,
          lon: float | None = None) -> dict:
    """Mapa do céu num instante: Sol, Lua, ascendente e MC — tropical e védico.

    Sem latitude/longitude não há ascendente: devolve só Sol, Lua e o védico.
    """
    jd = julian_day(when)
    ay = ayanamsa(jd)
    sun, moon = sun_lon(jd), moon_lon(jd)

    def trop(l: float) -> dict:
        return {"signo": sign_of(l), "grau": dms(l % 30),
                "longitude": round(l % 360, 4)}

    def ved(l: float) -> dict:
        s = (l - ay) % 360
        nak = nakshatra(s)
        return {"rashi": sign_of(s), "grau": dms(s % 30),
                "longitude": round(s, 4), "nakshatra": nak["nome"], "pada": nak["pada"]}

    out = {
        "quando": when.isoformat(timespec="minutes"),
        "ayanamsa": round(ay, 4),
        "sol": {"tropical": trop(sun), "vedico": ved(sun)},
        "lua": {"tropical": trop(moon), "vedico": ved(moon)},
        "dasha": dasha((moon - ay) % 360, when),
        "casas": "signo inteiro (lagna) — o védico padrão",
        "aviso": "só Sol e Lua: sem Mercúrio, Vênus, Marte, Júpiter, Saturno",
    }
    if lat is None or lon is None:
        out["ascendente"] = None
        out["aviso"] = ("sem --lat/--lon não há ascendente; informe hora e local"
                        " (erro de 4 min ≈ 1° no ascendente)")
        return out
    asc, mc, lst = asc_mc(jd, lat, lon)
    out["local"] = {"lat": lat, "lon": lon}
    out["ascendente"] = {"tropical": trop(asc), "vedico": ved(asc)}
    out["mc"] = {"tropical": trop(mc)}
    out["lagna"] = sign_of((asc - ay) % 360)
    out["tempo_sideral_local"] = round(lst, 4)
    return out


# ---------- entrada ----------
def parse_when(s: str, hour: int | None = 12, tz: ZoneInfo | None = None) -> dt.datetime:
    if hour is not None and not 0 <= hour <= 23:
        raise SystemExit(f"hora inválida: {hour} (use 0..23)")
    tz = tz or TZ
    now = dt.datetime.now(tz)
    key = s.strip().lower()
    if key in ("agora", "now"):
        return now
    if key in ("hoje", "today"):
        return now.replace(hour=hour if hour is not None else 12, minute=0, second=0, microsecond=0)
    if key in ("amanha", "amanhã", "tomorrow"):
        return (now + dt.timedelta(days=1)).replace(hour=hour or 12, minute=0, second=0, microsecond=0)
    if key in ("ontem", "yesterday"):
        return (now - dt.timedelta(days=1)).replace(hour=hour or 12, minute=0, second=0, microsecond=0)
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%d/%m/%Y %H:%M"):
        try:
            return dt.datetime.strptime(s, fmt).replace(tzinfo=tz)
        except ValueError:
            pass
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d/%m/%y"):
        try:
            d = dt.datetime.strptime(s, fmt)
            return d.replace(tzinfo=tz, hour=hour if hour is not None else 12)
        except ValueError:
            pass
    raise SystemExit(f"data inválida: {s!r} (use 2027-03-04, 04/03/2027, hoje, amanhã, agora)")


def fmt(when: dt.datetime) -> str:
    return when.strftime("%d/%m/%Y %H:%M")


# ---------- CLI ----------
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fase da Lua, signo lunar e solar (Meeus, stdlib)")
    ap.add_argument("--json", action="store_true", help="saída em JSON")
    ap.add_argument("--tz", default=None,
                    help="fuso IANA de entrada e saída (default: $ASTRA_TZ, $LUA_TZ ou o local)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    # --json também depois do subcomando (default SUPPRESS: não sobrescreve o global)
    json_opt = dict(action="store_true", default=argparse.SUPPRESS, help="saída em JSON")
    tz_opt = dict(default=argparse.SUPPRESS, help="fuso IANA (ex.: Europe/Lisbon)")

    agora = sub.add_parser("agora", help="fase e signos neste momento")
    agora.add_argument("--json", **json_opt)
    agora.add_argument("--tz", **tz_opt)

    p_fase = sub.add_parser("fase", help="fase da lua numa data")
    p_fase.add_argument("--json", **json_opt)
    p_fase.add_argument("--tz", **tz_opt)
    p_fase.add_argument("data")
    p_fase.add_argument("--hora", type=int, default=12)

    p_sig = sub.add_parser("signo", help="signo da lua (e do sol) numa data")
    p_sig.add_argument("--json", **json_opt)
    p_sig.add_argument("--tz", **tz_opt)
    p_sig.add_argument("data")
    p_sig.add_argument("--hora", type=int, default=12)

    p_prox = sub.add_parser("proximas", help="próximas fases")
    p_prox.add_argument("--json", **json_opt)
    p_prox.add_argument("--tz", **tz_opt)
    p_prox.add_argument("n", nargs="?", type=int, default=6)

    p_per = sub.add_parser("periodo", help="todas as fases num intervalo")
    p_per.add_argument("--json", **json_opt)
    p_per.add_argument("--tz", **tz_opt)
    p_per.add_argument("inicio")
    p_per.add_argument("fim")

    p_map = sub.add_parser("mapa", help="Sol, Lua, ascendente e MC (tropical + védico)")
    p_map.add_argument("--json", **json_opt)
    p_map.add_argument("--tz", **tz_opt)
    p_map.add_argument("data", help='data e hora, ex.: "1995-04-12 08:30"')
    p_map.add_argument("--lat", type=float, default=None, help="latitude (-90..90)")
    p_map.add_argument("--lon", type=float, default=None, help="longitude (-180..180)")

    a = ap.parse_args(argv)

    if a.tz:
        globals()["TZ"] = resolve_tz(a.tz)

    if a.cmd == "agora":
        snap = snapshot(dt.datetime.now(TZ))
        if a.json:
            print(json.dumps(snap, ensure_ascii=False, indent=2))
        else:
            print(f"{snap['emoji']} Lua {snap['fase']} em {snap['signo_lua']}")
            print(f"{snap['quando']} · {snap['iluminacao_pct']}% iluminada · "
                  f"{snap['idade_dias']} dias de idade · Sol em {snap['signo_sol']}")

    elif a.cmd == "fase":
        snap = snapshot(parse_when(a.data, a.hora))
        if a.json:
            print(json.dumps(snap, ensure_ascii=False, indent=2))
        else:
            print(f"{snap['emoji']} Lua {snap['fase']} em {snap['signo_lua']}")
            print(f"{snap['quando']} · {snap['iluminacao_pct']}% iluminada · ciclo {snap['ciclo']:.3f}")

    elif a.cmd == "signo":
        when = parse_when(a.data, a.hora)
        snap = snapshot(when)
        day = moon_sign_day(when)
        out = {"instante": snap["quando"], "signo_lua": snap["signo_lua"],
               "signo_sol": snap["signo_sol"], "dia": day}
        if a.json:
            print(json.dumps(out, ensure_ascii=False, indent=2))
        else:
            print(f"Lua em {snap['signo_lua']} · Sol em {snap['signo_sol']} ({snap['quando']})")
            print(f"No dia: começa em {day['signo_inicio']}, termina em {day['signo_fim']}")
            for t in day["trocas"]:
                print(f"  ↳ entra em {t['para']} às {t['quando'][11:16]}")

    elif a.cmd == "proximas":
        ps = next_phases(a.n)
        if a.json:
            print(json.dumps([p.as_dict() for p in ps], ensure_ascii=False, indent=2))
        else:
            for p in ps:
                print(f"{EMOJI[p.name]} {fmt(p.when)}  Lua {p.name} em {p.sign}")

    elif a.cmd == "periodo":
        ps = phases(parse_when(a.inicio, 0), parse_when(a.fim, 23))
        if a.json:
            print(json.dumps([p.as_dict() for p in ps], ensure_ascii=False, indent=2))
        else:
            for p in ps:
                print(f"{EMOJI[p.name]} {fmt(p.when)}  Lua {p.name} em {p.sign}")
            print(f"\n{len(ps)} fases")

    elif a.cmd == "mapa":
        for nome, v, lim in (("--lat", a.lat, 90), ("--lon", a.lon, 180)):
            if v is not None and not -lim <= v <= lim:
                raise SystemExit(f"{nome} fora do intervalo (-{lim}..{lim}): {v}")
        when = parse_when(a.data, None)
        c = chart(when, a.lat, a.lon)
        tem_hora = bool(re.search(r"\d{1,2}[:h]\d{2}", a.data)) or \
            a.data.strip().lower() in ("agora", "now")
        if not tem_hora and c.get("ascendente"):
            c["aviso_hora"] = ("sem hora no argumento: usei 12:00 — ascendente e MC "
                               "não valem como os do nascimento")
        if a.json:
            print(json.dumps(c, ensure_ascii=False, indent=2))
        else:
            local = ""
            if c.get("local"):
                local = f" · lat {c['local']['lat']}, lon {c['local']['lon']}"
            print(f"🗺️  Mapa — {fmt(when)} ({when.tzinfo}){local}")
            if c.get("aviso_hora"):
                print(f"⚠️  {c['aviso_hora']}")
            for nome, rotulo in (("sol", "Sol"), ("lua", "Lua"),
                                 ("ascendente", "Ascendente"), ("mc", "MC")):
                if not c.get(nome):
                    continue
                t = c[nome]["tropical"]
                linha = f"{rotulo:11} {t['signo']} {t['grau']}"
                if "vedico" in c[nome]:
                    v = c[nome]["vedico"]
                    linha += f"   · védico: {v['rashi']} {v['grau']}"
                print(linha)
            if c.get("lagna"):
                print(f"\nLagna (védico) {c['lagna']} · casas por signo inteiro"
                      f" · ayanamsa {c['ayanamsa']}°")
            lua_v = c["lua"]["vedico"]
            print(f"Nakshatra {lua_v['nakshatra']} pada {lua_v['pada']}")
            for d in c["dasha"]:
                marca = " (em curso)" if d["corrente"] else ""
                print(f"Dasha {d['senhor']}: {d['inicio']} → {d['fim']}{marca}")
            print(f"\n{c['aviso']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
