"""Science, discovery, gate hints and pooled belief emission (spec §4.2.2, §4.2.8, §4.3, §4.4).
State arrays are (worlds, polities, techs); beliefs carry a trailing (3,) component axis. Every draw is keyed
(truth.keyed_u) by (seed, world, polity x tech, purpose, tick), so policy variants see common random numbers."""
from types import SimpleNamespace
import numpy as np
from scipy.special import ndtri
import belief as B
import truth as T
from params import P

UNKNOWN, KNOWN, DEV, PAUSED, PROVEN = range(5)
LN_PROOF = np.log(1e4)


def premature(D, year):
    """exp(max(0, D - year) / tau_p)  (§4.3)."""
    return np.exp(np.maximum(0.0, D - year) / P["tau_p"])


def science_step(s, c, tr, e_field, year, tick, draws, info=None):
    """Split field effort over Known, not Proven techs (priority 1), accrue maturity and precision, draw gate hints.
    Returns e_t (W, Pol, T), the effort each tech received this month."""
    info = info or P["info"]
    active = (s.status >= KNOWN) & (s.status < PROVEN)
    onehot = (c.tech_field[:, None] == np.arange(P["n_fields"])[None]).astype(float)        # (T, F)
    weight = active.astype(float)
    total = weight @ onehot                                                                  # (W, Pol, F)
    with np.errstate(invalid="ignore", divide="ignore"):
        e_t = np.where(active, (e_field / total)[..., c.tech_field], 0.0)
    frac = e_t / (P["phi_sci"] * c.tech_base_dev * premature(c.tech_D, year))               # e_t / E_sci
    s.m = np.minimum(s.m + frac, 1.0)
    member = c.tech_basis >= 0
    dv = info["viability"] * frac
    s.acc[..., 0] += np.where(member, 0.5 * dv, dv)                                         # members: half to own subject
    for b in range(len(c.basis_id)):                                                        # ... and half to the basis (§4.2.8)
        s.acc_b[..., b] += 0.5 * dv[..., c.tech_basis == b].sum(-1)
    s.acc[..., 1] += info["perf"] * frac
    s.acc[..., 2] += info["cost"] * frac
    s.cum_effort += e_t / c.tech_base_dev                                   # money / base_dev (RND-013 deciles)
    # gate hints (§4.4): only gated techs have one, so a hint is never produced for an ungated tech
    p_hint = 1 - np.exp(-P["kappa_g"] * frac)
    idx = np.nonzero(tr.gated[:, None, :] & active & (p_hint > 0))
    s.hint[idx] |= draws.u(5, tick, idx) < p_hint[idx]
    pen = ~tr.requires[idx[0], idx[2]]
    s.factor[idx] |= pen & (draws.u(6, tick, idx) < p_hint[idx] / 2)
    return e_t


def discovery_step(s, c, year, tick, draws, e_ref):
    """Hidden first generations become Known at hazard 1 - exp(-kappa_d (effort_f / e_ref) r(year))  (§4.4)."""
    r = np.clip((year - (c.tech_D - 10)) / 10, 0, 1) ** 2
    h = 1 - np.exp(-P["kappa_d"] * (s.ema / e_ref)[..., c.tech_field] * r)
    cand = (s.status == UNKNOWN) & (c.tech_gen == 1)[None, None] & (h > 0)
    idx = np.nonzero(cand)
    found = np.zeros_like(cand)
    found[idx] = draws.u(4, tick, idx) < h[idx]
    make_known(s, c, found)


def make_known(s, c, mask):
    """Known with the §4.2.5 counts prior over earlier generations of the line: (a + s) / (a + b + s + f).
    In B2 a later generation becomes Known only when every earlier one is Proven, so s and f never change
    while it is Known and the late-update LR of §4.2.5 is never needed here."""
    w, p, t = np.nonzero(mask)
    if not len(t):
        return
    a, b = P["beta_ab"][c.tech_cls[t]].T
    earlier = c.line_tech[c.tech_line[t]]                                    # (n, maxgen)
    is_earlier = (earlier >= 0) & (np.arange(earlier.shape[1])[None] < (c.tech_gen[t] - 1)[:, None])
    e = np.maximum(earlier, 0)
    n_s = ((s.status[w[:, None], p[:, None], e] == PROVEN) & is_earlier).sum(-1)
    n_f = (s.dead_counted[w[:, None], p[:, None], e] & is_earlier).sum(-1)
    for cur, new in zip(s.bv, B.prior_viability((a + n_s) / (a + b + n_s + n_f))):
        cur[w, p, t] = new
    s.status[w, p, t] = KNOWN


def emit(s, tr, mask, draws, tick, purpose):
    """Pooled emission (§4.2.2): every subject with accrued precision at `mask` yields one observation, acc resets."""
    idx = np.nonzero(mask & (s.acc.max(-1) > 0))
    if not len(idx[0]):
        return
    w = idx[0]
    truths = (tr.v_own[w, idx[2]], tr.ln_perf[w, idx[2]], tr.ln_kappa[w, idx[2]])
    for k, (name, truth) in enumerate(zip(("bv", "bp", "bk"), truths)):
        acc = s.acc[idx + (k,)]
        on = acc > 0
        sd = 1 / np.sqrt(np.where(on, acc, 1.0))
        y = truth + sd * ndtri(draws.u(purpose + k, tick, idx))
        cur = getattr(s, name)
        sub = tuple(x[idx] for x in cur)
        upd = B.observe(sub, y, sd)
        for x, old, new in zip(cur, sub, upd):
            x[idx] = np.where(on[:, None], new, old)
    s.acc[idx] = 0.0


def emit_basis(s, tr, draws, tick):
    """Quarterly basis-subject emission: observes the basis truth (+-1) at the precision members' science sent it."""
    on = s.acc_b > 0
    if not on.any():
        return
    sd = 1 / np.sqrt(np.where(on, s.acc_b, 1.0))
    y = np.where(tr.basis_true, 1.0, -1.0)[:, None, :] + sd * ndtri(draws.ub(3, tick))
    upd = B.observe(s.bb, y, sd)
    s.bb = tuple(np.where(on[..., None], n, o) for n, o in zip(upd, s.bb))
    s.acc_b[:] = 0.0


def push_viability(s, c, ln_lr):
    """Binary evidence with ln LR on each tech (0 = none), §4.2.3; basis members also move their basis, §4.2.8."""
    idx = np.nonzero(ln_lr != 0)
    if not len(idx[0]):
        return
    lr = ln_lr[idx]
    sub = tuple(x[idx] for x in s.bv)
    tb = c.tech_basis[idx[2]]
    mem = tb >= 0
    if mem.any():
        p_j = B.p_works(sub)[mem]
        with np.errstate(divide="ignore"):
            f = np.logaddexp(np.log(p_j) + lr[mem], np.log1p(-p_j))
        total = np.zeros(s.acc_b.shape)
        np.add.at(total, (idx[0][mem], idx[1][mem], tb[mem]), f)
        bi = np.nonzero(total != 0)
        bsub = tuple(x[bi] for x in s.bb)
        for x, new in zip(s.bb, B.observe_binary(bsub, total[bi])):
            x[bi] = new
    for x, new in zip(s.bv, B.observe_binary(sub, lr)):
        x[idx] = new


def p_works(s, c):
    """Own outcome times basis premise for members (§4.2.8)."""
    p = B.p_works(s.bv)
    pb = B.p_works(s.bb)
    return np.where(c.tech_basis >= 0, p * pb[..., np.maximum(c.tech_basis, 0)], p)


class Draws:
    """Keyed uniforms for the time loop: a pure function of (seed, world, polity, tech or basis, purpose, tick)."""
    def __init__(self, seed, worlds, n_pol, c):
        self.seed = seed + 7919                                              # separate from worldgen draws
        self.w = np.asarray(worlds, np.uint64)[:, None, None]
        pk = T.splitmix(np.arange(1, n_pol + 1, dtype=np.uint64))[:, None]
        self.kt = T.splitmix(T.key_hashes(c.tech_id)[None] ^ pk)[None]
        self.kb = T.splitmix(T.key_hashes([f"basis:{b}" for b in c.basis_id])[None] ^ pk)[None]

    def u(self, purpose, tick, idx=None):
        """Full (W, Pol, T) grid, or only the entries idx = (w, pol, tech) index arrays (same values either way)."""
        if idx is None:
            return T.keyed_u(self.seed, self.w, self.kt, 64 * tick + purpose)
        return T.keyed_u(self.seed, self.w[idx[0], 0, 0], self.kt[0, idx[1], idx[2]], 64 * tick + purpose)

    def ub(self, purpose, tick):
        return T.keyed_u(self.seed, self.w, self.kb, 64 * tick + purpose)


def new_state(c, tr, n_worlds, n_pol):
    """Scenario start (§3.9 stub): historical techs Proven; the generation after the last historical one Known."""
    W, Tn, nB = n_worlds, c.n_techs, len(c.basis_id)
    sh = (W, n_pol, Tn)
    z = lambda dt=float: np.zeros(sh, dt)
    s = SimpleNamespace(status=z(np.int8), m=z(), acc=np.zeros(sh + (3,)), acc_b=np.zeros((W, n_pol, nB)),
                        ema=np.zeros((W, n_pol, P["n_fields"])), cum_effort=z(),
                        bv=B.prior_viability(np.full(sh, 0.5)), bp=B.prior_perf(sh), bk=B.prior_cost(sh),
                        bb=B.prior_viability(np.broadcast_to(c.basis_p, (W, n_pol, nB)).copy()),
                        hint=z(bool), factor=z(bool), gate_event=z(bool), dead_counted=z(bool), killed=z(bool))
    s.status[..., c.tech_hist] = PROVEN
    prev = np.where(c.tech_gen > 1, c.line_tech[c.tech_line, np.maximum(c.tech_gen - 2, 0)], -1)
    nxt = ~c.tech_hist & (prev >= 0) & c.tech_hist[np.maximum(prev, 0)]
    make_known(s, c, np.broadcast_to(nxt, sh).copy())
    return s
