"""Stubs for other workstreams, exactly as PLAN §3 defines them. Nothing here is modelled beyond that table.
WS-03: archetype budgets as GDP shares on GDP growing 3%/yr; R&D cost index 1 + 0.01/yr; fill rate 1.
WS-04: rnd_morale 1.0.  WS-06: two fixed blocs, access 1 within / 0.5 across, intel_q 0 (unused in B2/B4)."""
import numpy as np
from params import P

ARCH = ("superpower", "middle", "developing")
GDP_LEVEL = np.array([1.0, 0.4, 0.15])              # relative GDP per archetype (PLAN gives shares, not levels)
B2_POLITIES = (0, 0, 1, 1, 2, 2)                     # 2 superpowers, 2 middle, 2 developing
# GDP units: a 1955 superpower's defense R&D is 25 B_slot per year, i.e. 5 slots (§4.5.1)
GDP_SCALE = 25 * P["b_slot"] / 0.015
RND_MORALE = 1.0


def budgets(year, arch):
    """Monthly real (civil_rnd, defense_rnd + space_program) per polity, after the R&D cost index."""
    arch = np.asarray(arch)
    gdp = GDP_SCALE * GDP_LEVEL[arch] * 1.03 ** (year - P["start_year"]) / 12
    space = 0.004 * np.clip((year - 1957) / 10, 0, 1)
    half = np.where(arch == 1, 0.5, 1.0)
    civil = np.where(arch == 2, 0.0005, 0.005 * half)
    defense = np.where(arch == 2, 0.0005, (0.015 + space) * half)
    index = cost_index(year)
    return gdp * civil / index, gdp * defense / index


def cost_index(year):
    return 1 + 0.01 * (year - P["start_year"])

