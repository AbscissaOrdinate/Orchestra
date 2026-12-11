"""Content as Python data: keys, axes, instruments and the policy map (§6.4), institutions (§4.2),
factions (§6.2) and the 11 presets (§6.1). Everything WS-04 would read from content/core/gov/."""
import numpy as np

# ---- EconKeys (§4.2): 20 bins × 5 sectors × {Wage, Capital} + 20 Transfer + 20 Public = 240
NB, NS = 20, 5
SECTORS = ["agri_extr", "industry", "services", "defense", "space"]
WAGE, CAPITAL, TRANSFER, PUBLIC = 0, 1, 2, 3
key_bin, key_sec, key_role = [], [], []
for role in (WAGE, CAPITAL):
    for s in range(NS):
        for b in range(NB):
            key_bin.append(b); key_sec.append(s); key_role.append(role)
for role in (TRANSFER, PUBLIC):
    for b in range(NB):
        key_bin.append(b); key_sec.append(-1); key_role.append(role)
KB, KS, KR = (np.array(v) for v in (key_bin, key_sec, key_role))
NK = len(KB)

# ---- Axes (§2.1)
AXES = ["Economy", "Welfare", "Knowledge", "Government", "Oppression", "Military", "Nuclear", "Space"]
NA = len(AXES)
ECO, WEL, KNO, GOV, OPP, MIL, NUC, SPA = range(NA)

# ---- Instruments: name -> (x0, scale, channel, value_weight, {axis: weight})  (§6.4; ●●● 1.0, ●● 0.5, ● 0.2)
INSTR = {
    "defense":        (0.040, 0.03, "incidence", 0.0, {MIL: 1.0}),
    "strategic":      (0.15, 0.15, "incidence", 0.0, {NUC: 1.0, MIL: -0.2}),   # strategic share of defense
    "space":          (0.003, 0.004, "incidence", 0.0, {SPA: 1.0}),
    "civil_rnd":      (0.005, 0.005, "public", 0.5, {KNO: 1.0}),
    "education":      (0.035, 0.02, "public", 1.0, {KNO: 0.5, WEL: 0.2}),
    "health":         (0.030, 0.02, "public", 1.0, {WEL: 0.5}),
    "transfers":      (0.060, 0.04, "incidence", 0.0, {WEL: 1.0}),
    "infrastructure": (0.020, 0.02, "public", 0.8, {ECO: 0.2}),
    "admin":          (0.010, 0.01, "none", 0.0, {GOV: 0.5}),
    "int_security":   (0.010, 0.01, "public", 0.2, {OPP: 0.5}),
    "subsidies":      (0.010, 0.01, "incidence", 0.0, {ECO: 0.5}),
    "top_rate":       (0.10, 0.10, "incidence", 0.0, {WEL: 1.0}),    # progressivity: surcharge on bins >= 15
    "vat":            (0.10, 0.10, "incidence", 0.0, {WEL: -0.2}),
    "regulation":     (0.40, 0.30, "incidence", 0.0, {ECO: 0.5}),
    "spoils":         (0.20, 0.20, "rents", 0.0, {GOV: -1.0}),       # corruption stock K
    "franchise":      (0.50, 0.40, "none", 0.0, {GOV: 0.5}),         # S_share
    "fairness":       (0.50, 0.50, "none", 0.0, {GOV: 0.5}),
    "judicial":       (0.50, 0.50, "none", 0.0, {GOV: 0.5}),         # 1 = independent
    "press":          (1.0, 1.0, "none", 0.0, {OPP: 0.5}),           # 0 free, 1 restricted, 2 censored
    "assembly":       (1.0, 1.0, "none", 0.0, {OPP: 0.5}),
    "intsec_law":     (1.0, 1.0, "none", 0.0, {OPP: 0.5}),
    "civmil":         (1.0, 1.0, "none", 0.0, {OPP: 0.5}),           # 0 civilian control, 1 autonomous, 2 praetorian
    "religion":       (1.0, 1.0, "none", 0.0, {KNO: -0.5}),
    "conscription":   (1.0, 1.0, "none", 0.0, {MIL: 0.5}),
    "nuclear_law":    (1.0, 1.0, "none", 0.0, {NUC: 1.0}),
    "women":          (1.0, 1.0, "none", 0.0, {KNO: 0.5}),
}
INAMES = list(INSTR)
NX = len(INAMES)
IX = {n: i for i, n in enumerate(INAMES)}
X0 = np.array([INSTR[n][0] for n in INAMES])
XSCALE = np.array([INSTR[n][1] for n in INAMES])
MAP = np.zeros((NA, NX))
for j, n in enumerate(INAMES):
    for a, w in INSTR[n][4].items():
        MAP[a, j] = w / INSTR[n][1]
PUBLIC_W = np.array([INSTR[n][3] if INSTR[n][2] == "public" else 0.0 for n in INAMES])
BUDGET = ["defense", "space", "civil_rnd", "education", "health", "transfers", "infrastructure",
          "admin", "int_security", "subsidies"]
DISCRETIONARY = np.array([n in BUDGET and n != "transfers" for n in INAMES], float)

# ---- Institutions (§4.2)
INST = ["executive", "legislature", "judiciary", "bureaucracy", "security", "media", "industry", "oligarchs", "clergy",
        "regions"]
NI = len(INST)
EXE, LEG, JUD, BUR, SEC, MED, IND, OLI, CLG, REG = range(NI)
RURAL_OVERWEIGHT = 1.0   # Territorial rule: agriculture-sector keys count (1 + γ) in the regions basis (malapportionment) [D]
VB, VL, VR = 1, 2, 4   # veto scope bits: budget, law, reform

# ---- Factions (§6.2; v0.8: 15 economic interest blocs, P-04-R2). Index = content ID (tie-breaks use it).
FACTIONS = ["Landowners", "Rural Masses", "Industrialists", "Organized Labor", "Professionals", "Technocrats",
            "Traditionalists", "State Apparatus", "Military", "Navy", "Aerospace", "Disarmament",
            "Dependents", "Urban Masses", "Financiers"]
NF = len(FACTIONS)
LAND, RURAL, INDU, LABOR, PROF, TECH, TRAD, STATE, ARMY, NAVY, AERO, DISARM, DEP, URB, FIN = range(NF)
MILITARY = [ARMY, NAVY, AERO]
COERCIVE = [STATE, ARMY, NAVY, AERO]
# salient axes: {axis: (ideal, salience s)}. v0.6 axes keep s = 1; an axis added in v0.8 to an existing faction has
# s = 0.5 (§6.2); the three new blocs carry the proposal's saliences.
SAL_TABLE = {
    LAND: {WEL: (-0.6, 1), KNO: (-0.5, 1), OPP: (0.3, 1), GOV: (-0.3, 0.5)},
    RURAL: {WEL: (0.5, 1), ECO: (0.4, 1), KNO: (-0.3, 1), SPA: (-0.4, 0.5)},
    INDU: {ECO: (-0.6, 1), WEL: (-0.5, 1), GOV: (0.2, 1), MIL: (0.3, 0.5)},
    LABOR: {WEL: (0.7, 1), ECO: (0.5, 1), OPP: (-0.4, 1), MIL: (-0.2, 0.5)},
    PROF: {OPP: (-0.6, 1), GOV: (0.5, 1), ECO: (-0.3, 1), KNO: (0.4, 0.5)},
    TECH: {KNO: (0.7, 1), SPA: (0.6, 1), GOV: (0.3, 1), ECO: (0.2, 0.5)},
    TRAD: {KNO: (-0.7, 1), OPP: (0.3, 1), WEL: (0.2, 1), MIL: (0.2, 0.5)},
    STATE: {OPP: (0.6, 1), GOV: (-0.2, 1), ECO: (0.4, 1), MIL: (0.2, 0.5)},    # Government −0.5 → −0.2 (v0.8, §4.2)
    ARMY: {MIL: (0.7, 1), OPP: (0.3, 1), NUC: (0.2, 1), GOV: (-0.2, 0.5)},
    NAVY: {MIL: (0.6, 1), NUC: (0.3, 1)},
    AERO: {MIL: (0.5, 1), SPA: (0.5, 1), NUC: (0.5, 1)},
    DISARM: {NUC: (-0.8, 1), MIL: (-0.4, 1), WEL: (0.3, 0.5), OPP: (-0.3, 0.5)},
    DEP: {WEL: (0.8, 3), ECO: (0.3, 1), GOV: (0.2, 1)},
    URB: {ECO: (0.5, 3), WEL: (0.6, 2), GOV: (0.3, 1), OPP: (-0.3, 1)},
    FIN: {ECO: (-0.6, 3), WEL: (-0.4, 2), GOV: (0.4, 2)},
}
IDEAL0 = np.zeros((NF, NA)); SAL = np.zeros((NF, NA))
for f, row in SAL_TABLE.items():
    for a, (v, s_) in row.items():
        IDEAL0[f, a] = v; SAL[f, a] = s_
SALIENT = SAL > 0
OMEGA = np.full(NF, 0.09)                # Ω_f (§4.4, v0.8 default for every faction)
MAT_SCALE = np.ones(NF); MAT_SCALE[FIN] = 0.5           # `mat_scale` (§4.4, GOV-019)
SOUND_MONEY = np.zeros(NF, bool); SOUND_MONEY[FIN] = True
MOBIL = np.array([0.6, 1.0, 0.4, 1.2, 0.9, 0.6, 0.8, 0.3, 0.3, 0.3, 0.3, 1.0, 0.4, 1.1, 0.4])   # μ_f
EXT_SHARE = 0.3    # OQ-G11 fallback
# public employment split (WS-11 stub): military share of public payroll and service split
MIL_SHARE, SERVICE = 0.35, {ARMY: 0.6, NAVY: 0.2, AERO: 0.2}
INTSEC_SHARE = 0.10   # internal security share of public payroll (State Apparatus)
COERCION_W = {ARMY: 1.0, NAVY: 0.3, AERO: 0.5, STATE: 1.2}
INTSEC_W = np.array([0.3, 0.8, 1.2])   # internal-security coercion by law: civilian police / gendarmerie / secret police (G-8)
DISARM_START = 36     # first nuclear test in the stub world: 1958

def affinity():
    """a_fk (F, K) from the §6.2 selectors."""
    a = np.zeros((NF, NK))
    w, c, tr, pu = (KR == WAGE), (KR == CAPITAL), (KR == TRANSFER), (KR == PUBLIC)
    s = KS
    a[LAND] = c & (s == 0) & (KB >= 15); a[LAND] *= 1 - EXT_SHARE
    a[RURAL] = w & (s == 0) & (KB <= 10)
    a[INDU] = c & np.isin(s, [1, 3, 4])
    a[INDU] += (c & (s == 0) & (KB >= 15)) * EXT_SHARE
    a[LABOR] = w & np.isin(s, [1, 3]) & (KB >= 5) & (KB <= 15)
    a[PROF] = w & (s == 2) & (KB >= 12)
    a[TECH] = 0.6 * (w & np.isin(s, [3, 4]) & (KB >= 8)) + 0.4 * (w & (s == 2) & (KB >= 15))
    a[TRAD] = 0.5 * ((w | c) & (s == 0)) + 0.25 * ((w | c) & (s > 0) & (KB <= 12))   # v0.8: Transfer term → Dependents
    a[STATE] = pu * (1 - MIL_SHARE)
    for f, sh in SERVICE.items():
        a[f] = pu * MIL_SHARE * sh
    a[DISARM] = 0.3 * (w & (s == 2) & (KB >= 8) & (KB <= 18))
    a[DEP] = tr                                                                       # v0.8 (P-04-R2)
    a[URB] = 1.0 * (w & (s == 2) & (KB <= 11)) + 0.5 * (w & np.isin(s, [1, 3]) & (KB <= 4)) + 0.5 * (c & (s == 2) & (KB <= 8))
    a[FIN] = c & (s == 2) & (KB >= 14)
    return a


def validate_factions(sal):
    """GOV-016: every faction has 2–8 salient axes, each with s > 0 (s = 0 means not salient; negative is invalid)."""
    sal = np.asarray(sal, float)
    n = (sal > 0).sum(1)
    if (sal < 0).any() or (n < 2).any() or (n > 8).any():
        raise ValueError("each faction needs 2–8 salient axes with s > 0")


AFF = affinity()

# ---- Presets (§6.1). Weights order: exec, leg, jud, bur, sec, med, ind, oli, clg.
DEFAULT_X = dict(defense=0.04, strategic=0.15, space=0.003, civil_rnd=0.005, education=0.035, health=0.03,
                 transfers=0.06, infrastructure=0.02, admin=0.01, int_security=0.01, subsidies=0.01,
                 top_rate=0.10, vat=0.10, regulation=0.40, spoils=0.20, franchise=0.5, fairness=0.5,
                 judicial=0.5, press=1, assembly=1, intsec_law=1, civmil=1, religion=1, conscription=1,
                 nuclear_law=1, women=1)
DEMO_X = dict(press=0, assembly=0, intsec_law=0, civmil=0, judicial=1, fairness=1, religion=0, transfers=0.08,
              health=0.04, education=0.04, spoils=0.10, top_rate=0.15, women=2)
AUTO_X = dict(press=2, assembly=2, intsec_law=2, civmil=1, judicial=0, fairness=0, int_security=0.02,
              transfers=0.04, spoils=0.35, women=1)


def preset(name, franchise, rho, W, vetoes, succession, legit, cbi, x, coup="military_junta",
           theta=0.5, theta_r=0.6, decree=False, tau_veto=0.005, early=True, fatigue=False, extrication=None, discipline=0.0,
           iota=0.0):
    """vetoes: {inst: (bits, lam)}; succession: ('elected', period, phi) | ('hereditary',) | ('appointed', mu, wm).
    fatigue: officer-corps factionalization term in the coup logit (v0.5 G-13); extrication: negotiated-exit target."""
    W = np.array(list(W) + [0.0] * (NI - len(W)), float)   # regions weight 0 unless a federal overlay adds it
    assert abs(W.sum() - 1) < 1e-9, name
    vb = np.zeros(NI, int); lam = np.zeros(NI)
    for i, (bits, l) in vetoes.items():
        vb[i], lam[i] = bits, l
    xx = DEFAULT_X | x
    return dict(name=name, franchise=franchise, rho=rho, W=W, veto=vb, lam=lam, tau=np.full(NI, tau_veto),
                succ=succession, legit=np.array(legit, float), cbi=cbi, x=np.array([xx[n] for n in INAMES], float),
                coup=coup, theta=theta, theta_r=theta_r, decree=decree, early=early, fatigue=fatigue,
                extrication=extrication, discipline=discipline, iota=iota)


def federal(p, w=0.15, lam=0.5):
    """Federal overlay (v0.5): move weight w into the regions institution (from executive and legislature
    pro rata) and give it a reform veto: amendments need the regions' assent."""
    q = dict(p); W = p["W"].copy(); take = W[[EXE, LEG]] / W[[EXE, LEG]].sum() * w
    W[[EXE, LEG]] -= take; W[REG] = w
    veto = p["veto"].copy(); veto[REG] |= VR; lm = p["lam"].copy(); lm[REG] = lam
    q.update(W=W, veto=veto, lam=lm, name=p["name"] + "_federal")
    return q


PRESETS = [
    preset("parliamentary_republic", ("universal",), 0.5, [.15, .30, .10, .10, .05, .10, .10, .05, .05],
           {LEG: (VB | VL, 1.0), JUD: (VR | VL, 0.0)}, ("elected", 48, 1.0), [.5, .3, .1, .1], 0.7, DEMO_X),
    preset("presidential_republic", ("universal",), 0.5, [.25, .25, .10, .10, .05, .10, .10, .05, 0],
           {LEG: (VB | VL, 0.3), JUD: (VR | VL, 0.0)}, ("elected", 48, 1.0), [.5, .3, .1, .1], 0.7, DEMO_X, early=False),
    preset("constitutional_monarchy", ("universal",), 0.5, [.10, .30, .10, .10, .05, .10, .10, .05, .10],
           {LEG: (VB | VL, 1.0), JUD: (VR, 0.0)}, ("elected", 48, 1.0), [.4, .3, .2, .1], 0.6, DEMO_X | dict(religion=1)),
    preset("absolute_monarchy", ("bins", 19), 0.2, [.35, 0, .05, .10, .20, .05, .05, .10, .10],
           {}, ("hereditary",), [0, .2, .6, .2], 0.0, AUTO_X | dict(press=1, religion=2, civmil=1), decree=True),
    preset("single_party", ("public",), 0.02, [.25, .05, .05, .25, .20, .10, .10, 0, 0],
           {BUR: (VR, 0.8)}, ("appointed", 120, 3.0), [0, .4, .2, .4], 0.0,
           AUTO_X | dict(regulation=0.8, religion=0, women=2, transfers=0.05, civmil=0), discipline=0.8),
    preset("personalist", ("bins", 19), 0.02, [.40, 0, 0, .10, .25, .10, .05, .10, 0],
           {}, ("appointed", 180, 5.0), [0, .5, .1, .4], 0.0, AUTO_X | dict(spoils=0.5), decree=True),
    preset("military_junta", ("officers",), 0.1, [.20, 0, .05, .15, .45, .05, .05, .05, 0],
           {SEC: (VB | VL | VR, 0.0)}, ("appointed", 72, 3.0), [0, .6, .1, .3], 0.2,
           AUTO_X | dict(civmil=2, defense=0.06), fatigue=True, extrication="presidential_republic"),
    preset("colonial_administration", ("none",), 1.0, [.40, 0, .05, .25, .30, 0, 0, 0, 0],
           {}, ("appointed", 60, 3.0), [0, .5, .5, 0], 0.0, AUTO_X),
    preset("hegemonic_party", ("universal",), 0.05, [.25, .15, .05, .20, .15, .10, .10, 0, 0],
           {BUR: (VR, 0.8)}, ("elected", 72, 0.3), [.2, .4, .2, .2], 0.2, AUTO_X | dict(press=1, assembly=1, fairness=0.3), early=False,
           discipline=0.8),
    preset("oligarchic_republic", ("bins", 18), 0.5, [.15, .25, .05, .10, .05, .05, .15, .20, 0],
           {LEG: (VB | VL, 0.5), OLI: (VB, 0.0)}, ("elected", 48, 0.7), [.3, .3, .3, .1], 0.5,
           DEFAULT_X | dict(press=0, assembly=1, transfers=0.04, top_rate=0.05, fairness=0.7, spoils=0.25)),
    preset("theocracy", ("universal",), 0.1, [.20, .10, .10, .10, .15, .05, .05, .05, .20],
           {CLG: (VL | VR, 0.0)}, ("appointed", 120, 3.0), [.1, .2, .3, .4], 0.1, AUTO_X | dict(religion=2, women=0)),
    preset("semi_presidential", ("universal",), 0.5, [.25, .25, .10, .10, .05, .10, .10, .05, 0],
           {LEG: (VB | VL, 0.6), JUD: (VR | VL, 0.0)}, ("elected", 60, 1.0), [.5, .3, .1, .1], 0.7, DEMO_X, early=False),
]
# Career judiciary ι per preset (§6.1, v0.8 P-04-R8) [D, R]
IOTA = dict(presidential_republic=0.2, constitutional_monarchy=0.4, absolute_monarchy=0.5, theocracy=0.5,
            parliamentary_republic=0.7, semi_presidential=0.7, military_junta=0.7, personalist=0.7,
            oligarchic_republic=0.7, hegemonic_party=0.7, single_party=0.9, colonial_administration=0.9)
for p_ in PRESETS:
    p_["iota"] = IOTA[p_["name"]]
PIDX = {p["name"]: i for i, p in enumerate(PRESETS)}
HIGH_FI = [n for n in PIDX if n != "colonial_administration"]   # colonial runs macro only (§4.12)
DEMOCRACIES = ["parliamentary_republic", "presidential_republic", "constitutional_monarchy", "semi_presidential"]
# revolution constitutions by revolutionary faction (content) [D]
REV_CONST = {LAND: "oligarchic_republic", RURAL: "single_party", INDU: "oligarchic_republic",
             LABOR: "single_party", PROF: "parliamentary_republic", TECH: "parliamentary_republic",
             TRAD: "theocracy", STATE: "single_party", ARMY: "military_junta", NAVY: "military_junta",
             AERO: "military_junta", DISARM: "parliamentary_republic",
             DEP: "parliamentary_republic", URB: "single_party", FIN: "oligarchic_republic"}   # v0.8 blocs [D]
# Institution budget lines B_i (§4.15): bureaucracy and judiciary → administration and enforcement; security →
# defense + internal security; no line for the others (κ_B term 0)
INST_LINES = {BUR: ["admin"], JUD: ["admin"], SEC: ["defense", "int_security"]}
# Laws that set base autonomy (§4.15): instrument → institution
ALPHA_LAWS = {"judicial": JUD, "civmil": SEC, "press": MED}
COUP_CONST = {STATE: "single_party"}   # others default to the preset's coup constitution


def franchise_v(fr):
    """v_k ∈ [0, 1] per key for a franchise rule."""
    kind = fr[0]
    if kind == "universal":
        return np.ones(NK)
    if kind == "bins":
        return (KB >= fr[1]).astype(float)
    if kind == "public":
        return (KR == PUBLIC).astype(float)
    if kind == "officers":
        return ((KR == PUBLIC) & (KB >= 15)) * MIL_SHARE
    return np.zeros(NK)
