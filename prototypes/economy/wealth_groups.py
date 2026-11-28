"""WS-03 §3.5 (v0.3) five-group wealth stock-flow, vectorized over runs (M2(a) P1).

State: W[runs, 5] = mean real net wealth per household of B50, M40, U9, T09, T01 (fixed population shares).
One call of `step` is one fiscal year. Every flow is returned so the breakdown sums exactly (ECO-140).
"""
import numpy as np
from params import P, GROUP_POP

LOW_MIDDLE = np.array([1.0, 1.0, 0.0, 0.0, 0.0])      # groups whose saving pensions crowd out


def main():
    """Demo: stationary shares under a 1955-style top rate, then the 1980s cut (ECO-147 scenario)."""
    w, lab = start_state(P, runs=1)
    w55 = run_years(w, lab, P, years=150, top_rate=0.70)
    path = run_years(w55, lab, P, years=120, top_rate=0.28, keep_path=True)
    s = shares(path)
    print("T01 share at 0/20/40/80/120 years:", np.round(s[[0, 20, 40, 80, 119], 0, 4], 4))
    print("half-life (years):", half_life(s[:, 0, 4]))


def step(w, inp, p=P):
    """Advance one year. inp: dict of arrays broadcastable to (runs, 5) or (runs,). Returns (w_next, flows, clamp_hits)."""
    pf = portfolio(p, inp.get("own_mult", 1.0), inp.get("lev_mult", 1.0))
    h, e, b, m = (np.broadcast_to(pf[k], w.shape) for k in "hebm")
    wbar = (w @ GROUP_POP)[:, None]
    gross = np.maximum(w, 1e-3 * wbar) / (1 - m)
    r_assets = h * p["r_H"] + e * p["r_E"] + b * p["r_B"]
    ded = col(inp.get("deductibility", 0.0)) * inp.get("tau_ded", 0.3)
    flows = dict(
        saving=(p["s0"] - (p["beta_p"] * col(inp.get("pens_gen", 0.0))
                           + p["beta_lev"] * (col(inp.get("lev_mult", 1.0)) - 1)) * LOW_MIDDLE) * inp["Yd"],
        returns=(1 - inp.get("tau_k", 0.0)) * r_assets * gross - p["r_M"] * m * gross * (1 - ded),
        gains=(h * col(inp.get("dlnqH", 0.0)) + e * col(inp.get("dlnqE", 0.0))) * gross,
        wealth_tax=-inp.get("tau_w", 0.0) * np.maximum(w, 0),
        estates=-p["mortality"] * np.maximum(w, 0) * inp.get("tau_e", 0.0),
        mobility=mobility(w, p["mu"]),
    )
    w_pre = w + sum(flows.values())
    scale = col(inp["W_hh_next"]) / (w_pre @ GROUP_POP)[:, None]
    flows["rescale"] = (scale - 1) * w_pre
    w_next = w_pre + flows["rescale"]
    clamp_hits = int(np.sum(np.any(np.diff(w_next, axis=1) <= 0, axis=1)))
    return w_next, flows, clamp_hits


def mobility(w, mu):
    """Exchange (diffusion) flux across each group boundary: households swap ranks, so wealth flows down
    in proportion to the gap between neighbouring means. mu[g] is the rate at the boundary below group g
    (mu[0] unused). Conserves Σ pop·W exactly."""
    flux = mu[1:] * GROUP_POP[1:] * (w[:, 1:] - w[:, :-1])   # wealth crossing each boundary downward
    net = np.zeros_like(w)
    net[:, :-1] += flux
    net[:, 1:] -= flux
    return net / GROUP_POP


def portfolio(p, own_mult=1.0, lev_mult=1.0):
    """Group portfolio shares with homeownership and leverage multipliers on B50/M40 (bonds absorb the change)."""
    pf = {k: np.array(v, float) for k, v in p["portfolio"].items()}
    own, lev = col(own_mult), col(lev_mult)
    h = pf["h"] * np.where(LOW_MIDDLE > 0, own, 1.0)
    m = np.minimum(pf["m"] * np.where(LOW_MIDDLE > 0, own * lev, 1.0), 0.95)
    b = 1 - h - pf["e"]
    return dict(h=h, e=np.broadcast_to(pf["e"], h.shape), b=b, m=m)


def own_target(ltv_cap=0.8, deductibility=0.0, social_housing=0.0, price_income=4.0):
    """Homeownership target (§3.5 v0.3): more mortgage credit raises it, social housing and dear housing lower it [D]."""
    x = 0.6 + 0.8 * (ltv_cap - 0.8) + 0.1 * deductibility - 8.0 * social_housing - 0.03 * (price_income - 4.0)
    return np.clip(x, 0.2, 0.9)


def shares(w):
    """Wealth share of each group; w may be (runs, 5) or (years, runs, 5)."""
    tot = w * GROUP_POP
    return tot / tot.sum(axis=-1, keepdims=True)


def start_state(p, runs=1):
    """1955-style start from the panel's 3-parameter marginal; lab = labor income per household by group (stub)."""
    from panel import start_groups
    w = np.tile(start_groups(p), (runs, 1))
    lab = np.tile(np.array([0.6, 1.0, 2.0, 4.0, 10.0]), (runs, 1)) / (GROUP_POP @ np.array([0.6, 1.0, 2.0, 4.0, 10.0]))
    return w, lab


def run_years(w, lab, p, years, top_rate=0.5, g=0.02, keep_path=False, **policy):
    """Stub economy: constant labor profile, capital income from returns, a top rate on T09/T01 income."""
    path = []
    tau_top = np.array([0.15, 0.25, 0.35, top_rate, top_rate])
    w_hh = w @ GROUP_POP
    lab_scale = w_hh / p["beta_wy"]                      # labor income grows with the economy (W/Y held at beta)
    for _ in range(years):
        r = group_net_returns(p)
        y = lab * lab_scale[:, None] + r * w
        pol = dict(dlnqH=np.log(1 + g))                  # house prices track income in the stub [D]
        pol.update(policy)
        inp = dict(Yd=(1 - tau_top) * y, tau_k=tau_top * 0.8, W_hh_next=w_hh * (1 + g), **pol)
        w, _, _ = step(w, inp, p)
        w_hh = w @ GROUP_POP
        lab_scale = lab_scale * (1 + g)
        if keep_path:
            path.append(w.copy())
    return np.array(path) if keep_path else w


def group_net_returns(p):
    pf = p["portfolio"]
    return (pf["h"] * p["r_H"] + pf["e"] * p["r_E"] + pf["b"] * p["r_B"] - pf["m"] * p["r_M"]) / (1 - pf["m"])


def half_life(series):
    """Years until half of the eventual change (last value) is reached."""
    d = series - series[0]
    target = 0.5 * d[-1]
    idx = np.argmax(np.sign(d[-1]) * d >= np.sign(d[-1]) * target)
    return int(idx)


def col(x):
    """Broadcast a scalar or (runs,) array to (runs, 1); pass (runs, 5) through."""
    x = np.asarray(x, float)
    return x[:, None] if x.ndim == 1 else x


if __name__ == "__main__":
    main()
