"""WS-03 §3.9 cohort-component demographics: single-year ages 0..100+, two sexes, annual step (M2(a) P1).

pop[runs, sex, age], sex 0 = female, 1 = male. Content schedules come in 5-year bands and are
interpolated to single years so band totals are exact (ECO-081).
"""
import numpy as np
from scipy.optimize import brentq
from params import P

AGES = np.arange(P["ages"])
SEX_GAP = 2.5          # [R] e0 female = e0 + gap, male = e0 - gap


def main():
    pop = np.zeros((1, 2, P["ages"])); pop[:, :, :60] = 1.0
    for year in range(50):
        y = 0.5 * 4 ** (year / 50)                     # income x4 over 50 years
        pop, flows = step(pop, tfr(y, P), e0_target(y, P), P)
    print("TFR end:", round(float(tfr(2.0, P)), 2), "pop:", round(float(pop.sum()), 1))


def step(pop, tfr_now, e0_now, p=P, war_deaths=None, net_mig=None):
    """One year. Returns (pop_next, flows) with births, deaths, war deaths, migration (identity exact, ECO-080)."""
    runs = pop.shape[0]
    tfr_now, e0_now = np.broadcast_to(tfr_now, (runs,)), np.broadcast_to(e0_now, (runs,))
    q = np.stack([np.stack([life_table_q(e + SEX_GAP), life_table_q(e - SEX_GAP)]) for e in e0_now])
    deaths = pop * q
    war = np.zeros_like(pop) if war_deaths is None else np.minimum(war_deaths, pop - deaths)
    mig = np.zeros_like(pop) if net_mig is None else net_mig
    surv = pop - deaths - war
    births = tfr_now[:, None] * (surv[:, 0, :] @ fertility_schedule(p))[:, None] * np.array([1.0, p["sex_ratio"]]) / (1 + p["sex_ratio"])
    nxt = np.zeros_like(pop)
    nxt[:, :, 1:] = surv[:, :, :-1]
    nxt[:, :, -1] += surv[:, :, -1]                     # open age group 100+
    nxt[:, :, 0] = births
    nxt += mig
    return nxt, dict(births=births.sum(axis=1), deaths=deaths.sum(axis=(1, 2)), war=war.sum(axis=(1, 2)), mig=mig.sum(axis=(1, 2)))


def fertility_schedule(p=P):
    """Single-year age shares of births per woman, from 5-year band shares (ages 15-49); sums to 1."""
    f = np.zeros(p["ages"])
    f[15:50] = np.repeat(p["fert_shape_5y"] / p["fert_shape_5y"].sum(), 5) / 5
    return f


def tfr(y_pc, p=P):
    """Total fertility vs. income (logistic in ln y), bounded (ECO-083)."""
    x = -(np.log(y_pc) - np.log(p["y_mid"])) / p["s_f"]
    t = p["tfr_min"] + (p["tfr_max"] - p["tfr_min"]) / (1 + np.exp(-x))
    return np.clip(t, *p["tfr_bounds"])


def e0_target(y_pc, p=P, health=0.0):
    """Preston curve: e0 rises concavely with income and with the WS-05 health-tech index (finding F-1 form)."""
    e_max = p["e0_max"] + 5.0 * health
    return p["e0_min"] + (e_max - p["e0_min"]) * (1 - (1 + y_pc / p["y_ref"]) ** (-p["k_e"]))


def standard_lx():
    """Standard survivorship l_s(x) from a Siler hazard (infant + Makeham + Gompertz) [R parameters]."""
    x = AGES.astype(float)
    mu = 0.06 * np.exp(-1.5 * x) + 0.002 + 0.00005 * np.exp(0.095 * x)
    return np.exp(-np.concatenate([[0.0], np.cumsum(mu[:-1])]))


L_STD = standard_lx()
Y_STD = 0.5 * np.log((1 - L_STD[1:]) / L_STD[1:])         # Brass logit of the standard (ages 1..100)


def lx_from_alpha(alpha):
    """Brass relational model with beta = 1: logit(1 - l(x)) = alpha + logit_s(x)."""
    lx = 1 / (1 + np.exp(2 * (alpha + Y_STD)))
    return np.concatenate([[1.0], lx])


def e0_of(lx):
    """Life expectancy at birth: trapezoid person-years plus an open interval at 100+ (hazard of the last year)."""
    Lx = 0.5 * (lx[:-1] + lx[1:])
    last_q = 1 - lx[-1] / lx[-2]
    return Lx.sum() + lx[-1] / max(-np.log(1 - last_q), 1e-6)


def life_table_q(e0):
    """Single-year death probabilities q(x) whose life table has e0 within 0.1 yr (ECO-082). Last age: open."""
    a = brentq(lambda al: e0_of(lx_from_alpha(al)) - e0, -4.0, 4.0, xtol=1e-6)
    lx = lx_from_alpha(a)
    q = 1 - lx[1:] / lx[:-1]
    return np.append(q, min(1.0, 1 - lx[-1] / lx[-2] if lx[-2] > 0 else 1.0))[: P["ages"]]


def band_totals(pop_single):
    """Aggregate single-year ages to 5-year bands (0-4, ..., 95-99, 100+)."""
    b = pop_single[..., :100].reshape(*pop_single.shape[:-1], 20, 5).sum(axis=-1)
    return np.concatenate([b, pop_single[..., 100:]], axis=-1)


EDU = dict(sec_mid=1.2, ter_mid=6.0, scale=0.6, sex_gap=1.0, age_sec=15, age_ter=20)   # [D] y_pc in model units (F-29)


def attainment_target(y_pc, edu=EDU):
    """Shares of a cohort completing ≥ secondary and tertiary, by sex (axis −2: male, female), from income per head.
    Logistic in ln y_pc; women's log-odds are lower by sex_gap/(1 + y_pc), so the gap closes with income [D]."""
    y = np.asarray(y_pc, float)[..., None]
    shift = np.concatenate([np.zeros_like(y), -edu["sex_gap"] / (1 + y)], axis=-1)
    sec = 1 / (1 + np.exp(-(np.log(y / edu["sec_mid"]) / edu["scale"] + shift)))
    ter = sec / (1 + np.exp(-(np.log(y / edu["ter_mid"]) / edu["scale"] + shift)))
    return np.stack([sec, ter], axis=-1)                                    # (..., sex, level)


def attainment_start(y_pc0, ages=AGES, g_back=0.02, edu=EDU):
    """1955 cohort attainment, back-casting each cohort's income at age 15 at g_back per year [D]."""
    y_at15 = np.asarray(y_pc0, float)[..., None] * np.exp(-g_back * np.maximum(ages - edu["age_sec"], 0))
    att = np.moveaxis(attainment_target(y_at15, edu), -3, -2)             # (..., sex, age, level)
    return np.where((ages < edu["age_sec"])[:, None], 0.0, att)


def attainment_step(att, y_pc, edu=EDU):
    """Age the cohort shares one year; the cohort turning age_sec (age_ter) takes today's secondary (tertiary) target.
    Cohort-embodied: the adult stock changes only as cohorts replace each other (§3.6)."""
    nxt = np.zeros_like(att)
    nxt[..., 1:, :] = att[..., :-1, :]
    nxt[..., -1, :] = att[..., -1, :]
    tgt = attainment_target(y_pc, edu)                                     # (..., sex, level)
    nxt[..., edu["age_sec"], 0] = tgt[..., 0]
    nxt[..., edu["age_ter"], 1] = tgt[..., 1]
    nxt[..., edu["age_sec"]:edu["age_ter"], 1] = 0.0
    return nxt


def attainment_bands(att, pop):
    """P-03o output: population-weighted attainment shares by sex and 5-year band, (..., sex, 21 bands, level)."""
    num = band_totals(np.moveaxis(att * pop[..., None], -1, -3))           # (..., level, sex, band)
    den = band_totals(pop)[..., None, :, :]
    return np.moveaxis(num / np.maximum(den, 1e-12), -3, -1)


if __name__ == "__main__":
    main()
