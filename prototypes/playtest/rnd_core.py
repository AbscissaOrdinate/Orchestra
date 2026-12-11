"""PT-0.1 H-14: the WS-05 §6.3 Core content tranche as a harness data file (47 lines + 6 singletons = 125 nodes).

Copied from the spec table (domain, generations, first date, step in years, class). Labels, the civil/military split
(by domain [D]) and the effect text are harness content. `core_content()` builds the same object as
`prototypes/rnd/content_gen.make_content`, so the rnd prototype's truth, belief and project model run on it unchanged.
Gate candidates and hidden enablers are still the rnd prototype's random draws [D]; the spec's named Boost edges are
shown as text only.
"""
from types import SimpleNamespace

import numpy as np

E, P_, S_, F_, L_ = range(5)                       # class index: Established, Promising, Speculative, Fringe, Longshot
CLASS_NAME = ("E", "P", "S", "F", "L")
DOMAINS = [   # (id, name, civil?) in the §6.3 table order. Civil or military by domain [D]
    ("air_propulsion", "Air-breathing propulsion", False), ("rocketry", "Rocketry and space propulsion", False),
    ("aerostructures", "Aerostructures", False), ("naval", "Naval architecture", False), ("ground", "Ground vehicles", False),
    ("sensors", "Sensors and EW", False), ("computing", "Computing and communications", True), ("weapons", "Weapons and guidance", False),
    ("nuclear", "Nuclear", False), ("space", "Space systems", False), ("materials", "Materials and manufacturing", True),
    ("civil", "Civil and biomedical", True)]
DOM_IX = {d[0]: i for i, d in enumerate(DOMAINS)}
# (id, label, domain, generations, first year, step years, class, basis index or -1). Singletons have one generation.
LINES = [
    ("prop.turbojet", "Turbojet engines", "air_propulsion", 3, 1944, 8, E, -1), ("prop.turbofan", "Turbofan engines", "air_propulsion", 3, 1958, 11, E, -1),
    ("prop.turboshaft", "Turboshaft engines", "air_propulsion", 2, 1956, 12, E, -1), ("prop.scramjet", "Scramjets", "air_propulsion", 2, 1995, 20, F_, -1),
    ("rkt.liquid", "Liquid-fuel rockets", "rocketry", 3, 1944, 10, E, -1), ("rkt.solid", "Solid-fuel rockets", "rocketry", 3, 1958, 12, P_, -1),
    ("rkt.cryogenic", "Cryogenic upper stages", "rocketry", 3, 1963, 12, P_, -1), ("rkt.reusable", "Reusable launch stages", "rocketry", 2, 1981, 25, S_, -1),
    ("aero.airframe", "Airframes", "aerostructures", 4, 1945, 12, E, -1), ("aero.rotorcraft", "Rotorcraft", "aerostructures", 3, 1950, 14, E, -1),
    ("aero.vtol", "Vertical take-off (VTOL)", "aerostructures", 3, 1957, 14, P_, -1), ("aero.low_observable", "Low-observable (stealth) design", "aerostructures", 3, 1975, 15, S_, -1),
    ("nav.hull", "Ship hulls", "naval", 4, 1940, 15, E, -1), ("nav.pressure_hull", "Submarine pressure hulls", "naval", 3, 1950, 15, E, -1),
    ("nav.gas_turbine", "Marine gas turbines", "naval", 2, 1960, 13, E, -1), ("nav.quieting", "Acoustic quieting", "naval", 3, 1960, 15, P_, -1),
    ("gnd.armor", "Tank armor", "ground", 3, 1945, 15, E, -1), ("gnd.composite_armor", "Composite armor", "ground", 2, 1975, 15, P_, -1),
    ("gnd.fire_control", "Tank fire control", "ground", 2, 1960, 15, E, -1), ("gnd.active_protection", "Active protection systems", "ground", 1, 1985, 0, P_, -1),
    ("sen.radar", "Radar", "sensors", 3, 1940, 13, E, -1), ("sen.phased_array", "Phased-array radar", "sensors", 3, 1962, 15, P_, -1),
    ("sen.sonar", "Sonar", "sensors", 3, 1945, 15, E, -1), ("sen.eoir", "Electro-optical and infrared sensors", "sensors", 2, 1958, 14, E, -1),
    ("sen.quantum_sensing", "Quantum sensing", "sensors", 2, 2015, 15, S_, 0),
    ("comp.ic", "Integrated circuits", "computing", 3, 1960, 10, E, -1), ("comp.networks", "Computer networks", "computing", 3, 1969, 15, P_, -1),
    ("comp.quantum", "Quantum computing", "computing", 3, 2010, 15, S_, 0), ("comp.transistor", "The transistor", "computing", 1, 1950, 0, E, -1),
    ("wpn.radar_seeker", "Radar missile seekers", "weapons", 2, 1956, 13, E, -1), ("wpn.ir_seeker", "Infrared missile seekers", "weapons", 2, 1956, 13, E, -1),
    ("wpn.inertial", "Inertial guidance", "weapons", 2, 1957, 15, E, -1), ("wpn.hypersonic_glide", "Hypersonic glide vehicles", "weapons", 2, 1990, 20, S_, -1),
    ("wpn.dew", "Directed-energy weapons", "weapons", 3, 1985, 15, S_, -1), ("wpn.gps_nav", "Satellite navigation guidance", "weapons", 1, 1985, 0, P_, -1),
    ("nuc.fission_weapon", "Fission weapons", "nuclear", 3, 1945, 10, E, -1), ("nuc.thermonuclear", "Thermonuclear weapons", "nuclear", 2, 1952, 10, E, -1),
    ("nuc.naval_reactor", "Naval reactors", "nuclear", 2, 1954, 14, E, -1), ("nuc.fusion", "Fusion power", "nuclear", 2, 2030, 20, F_, -1),
    ("nuc.cold_fusion", "Cold fusion", "nuclear", 1, 1989, 0, L_, -1), ("nuc.mirv", "Multiple warheads (MIRV)", "nuclear", 1, 1970, 0, P_, -1),
    ("spc.satellite_bus", "Satellite buses", "space", 3, 1958, 12, E, -1), ("spc.reentry", "Re-entry vehicles", "space", 2, 1960, 20, P_, -1),
    ("spc.life_support", "Crewed life support", "space", 2, 1961, 20, P_, -1), ("spc.isru", "In-situ resource use", "space", 1, 2025, 0, F_, -1),
    ("mat.superalloy", "Superalloys", "materials", 3, 1950, 12, E, -1), ("mat.composites", "Composite materials", "materials", 3, 1965, 15, P_, -1),
    ("mat.ceramics", "Advanced ceramics", "materials", 2, 1975, 20, S_, -1), ("mat.metamaterial", "Metamaterials", "materials", 2, 2005, 20, F_, -1),
    ("civ.green_revolution", "Green-revolution crops", "civil", 2, 1962, 20, E, -1), ("civ.medicine", "Medicine", "civil", 2, 1944, 20, E, -1),
    ("civ.offshore", "Offshore oil and gas", "civil", 2, 1947, 25, E, -1), ("civ.contraception", "Contraception", "civil", 1, 1960, 0, E, -1),
]
BASES = (("basis.quantum_coherence", 0.8),)        # spec §6.3: one basis, members sen.quantum_sensing and comp.quantum
BOOST = {   # spec §6.3 Boost edges (source -> boosted lines). Text only here: the prototype draws its own edges [D]
    "mat.superalloy": ["prop.turbofan", "nuc.naval_reactor"], "mat.composites": ["aero.low_observable", "gnd.composite_armor"],
    "mat.ceramics": ["prop.scramjet"], "comp.ic": ["sen.phased_array", "wpn.inertial"], "comp.networks": ["wpn.gps_nav"],
    "rkt.cryogenic": ["rkt.reusable"], "sen.eoir": ["wpn.ir_seeker"], "sen.sonar": ["nav.quieting"], "spc.reentry": ["wpn.hypersonic_glide"],
    "prop.turboshaft": ["aero.rotorcraft"]}
FLAGS = {   # (line, generation) -> capability flag it grants (spec §6.3 flag table). No harness effect: WS-08b and WS-08c read them
    ("civ.offshore", 1): "cap.offshore", ("civ.offshore", 2): "cap.arctic", ("sen.eoir", 1): "cap.observatory.1",
    ("sen.eoir", 2): "cap.orbital_spectrometry", ("spc.reentry", 2): "cap.aerocapture", ("spc.isru", 1): "cap.isru"}
GATING = {"aero.vtol": (0.85, 0.5, 0.15)}          # spec §6.3: the VTOL gating schedule


def is_civil(line_id):
    return DOMAINS[DOM_IX[next(r[2] for r in LINES if r[0] == line_id)]][2]


def effect_text(row, g_civil, q_gain, short=False):
    """One plain line on what proving a generation of this line does in the harness (`short`: just the number it moves)."""
    lid, label, dom, n, first, step, cls, basis = row
    civil = DOMAINS[DOM_IX[dom]][2]
    if short:
        return (f"+{100 * g_civil:.2f} %/yr growth" if civil else f"q x{q_gain}") + (", next gen" if n > 1 else "")
    base = (f"each generation proven adds +{100 * g_civil:.2f} %/yr to trend growth (civil tech)" if civil
            else f"each generation proven multiplies force quality q by {q_gain} (military tech, q <= 1.5; matters only if you field forces)")
    more = []
    if n > 1:
        more.append("proving a generation makes the next one startable")
    if lid in BOOST:
        more.append("spec Boost edge to " + ", ".join(BOOST[lid]) + " (not modelled here)")
    flags = [f for (l, g), f in FLAGS.items() if l == lid]
    if flags:
        more.append("grants " + ", ".join(flags) + " (read by WS-08b/WS-08c; no harness effect)")
    if basis >= 0:
        more.append("shares a physics basis with the other quantum line: if it is wrong both lines fail")
    if lid in GATING:
        more.append("gated: early generations are hard to prove (VTOL schedule)")
    return base + ("; " + "; ".join(more) if more else "")


def core_content(rng_seed, P, pick_candidates):
    """The §6.3 tranche as the rnd prototype's content object. `pick_candidates(rng, rank, min_n)` is content_gen's helper."""
    rng = np.random.default_rng(rng_seed)
    L = len(LINES)
    ids = [r[0] for r in LINES]
    dom = np.array([DOM_IX[r[2]] for r in LINES])
    ngen = np.array([r[3] for r in LINES])
    first = np.array([float(r[4]) for r in LINES])
    step = np.array([float(r[5]) for r in LINES])
    cls = np.array([r[6] for r in LINES])
    basis = np.array([r[7] for r in LINES])
    rank = np.argsort(np.argsort(first + rng.random(L)))
    maxgen = int(ngen.max())
    gating = np.full((L, maxgen), np.nan)
    for lid, sched in GATING.items():
        gating[ids.index(lid), :len(sched)] = sched
    line_tech = -np.ones((L, maxgen), int)
    line_D = np.full((L, maxgen), np.inf)
    tech_line, tech_gen = [], []
    for i in range(L):
        for k in range(ngen[i]):
            line_tech[i, k] = len(tech_line)
            line_D[i, k] = first[i] + k * step[i]
            tech_line.append(i)
            tech_gen.append(k + 1)
    tech_line, tech_gen = np.array(tech_line), np.array(tech_gen)
    base_dev = rng.uniform(80, 400, L)
    step_dev = rng.uniform(1.3, 1.7, L)
    cands = pick_candidates(rng, rank, np.where(cls == L_, 4, 2))
    return SimpleNamespace(
        n_lines=L, n_techs=len(tech_line), domain=dom, ngen=ngen, first=first, step=step, cls=cls, rank=rank,
        line_tech=line_tech, line_D=line_D, tech_line=tech_line, tech_gen=tech_gen,
        tech_D=line_D[tech_line, tech_gen - 1], tech_cls=cls[tech_line], tech_domain=dom[tech_line],
        tech_hist=line_D[tech_line, tech_gen - 1] <= P["start_year"],
        base_dev=base_dev, step_dev=step_dev, cands=cands, basis=basis, gating=gating,
        basis_id=np.array([b[0] for b in BASES]), basis_p=np.array([b[1] for b in BASES]),
        tech_basis=basis[tech_line], tech_gating=gating[tech_line, tech_gen - 1],
        tech_field=(dom % P["n_fields"])[tech_line],
        tech_base_dev=base_dev[tech_line] * step_dev[tech_line] ** (tech_gen - 1),
        line_id=np.array(ids),
        tech_id=np.array([f"tech.{ids[tech_line[t]]}.g{tech_gen[t]}" if ngen[tech_line[t]] > 1 else f"tech.{ids[tech_line[t]]}"
                          for t in range(len(tech_line))]),
        label=np.array([r[1] for r in LINES]), rows=LINES)
