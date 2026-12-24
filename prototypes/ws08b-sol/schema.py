"""WS-08b content schema check: every file under content/ that §6 lists must match its frozen schema
(required and optional fields, no unknown fields) and pass the cross-reference checks M4d will port.

Usage:  python schema.py [content_dir]        (default: ../../content). Exit code 1 on any error.
Pure standard library plus sol.py's RON reader. Helper functions are at the bottom (repo convention).
"""
import sys
from pathlib import Path

from sol import parse_ron

# struct name -> (required fields, optional fields with defaults). Mirrors the WS-08b §6 table; deny_unknown_fields.
SCHEMA = {
    "Body": ("id name parent class gm radius_km orbit composition atmosphere nodes", "aerocapture homeworld discovered"),
    "Orbit": ("a inc_deg", "mean_lon"),
    "Node": ("regime", "alt_km apo_alt_km hub label ascent_dv descent_dv"),
    "Edge": ("from to dv months source", "one_way"),
    "GenRules": ("classes densities_g_cm3", ""),
    "GenClass": ("id max count_mean parent class orbit inc_rayleigh_deg diameter_km size_slope composition", ""),
    "Belt": ("a_au gaps_au ecc_rayleigh", "ecc_max inc_max_deg"),
    "Trojan": ("of l4_share libration_deg", ""),
    "Moon": ("hill_fraction roche_factor min_rel_spacing", ""),
    "Gradient": ("a_au stony metallic", ""),
    "ResourceKind": ("id name unit mechanics on_earth off_earth price_ref cost_ref fg_loading demand_elasticity "
                     "intensity_decline extraction_rate dev_months capex_months t_per_unit gdp_demand_share outage", ""),
    "OutageRule": ("hazard cut_alpha cut_beta len_median len_sigma", ""),
    "StrategicFeed": ("tag name k_cost units_per_rc units_per_gdp units_per_gdp_base stock_max_months industrial", ""),
    "ResourceParams": ("outage_k_unrest outage_k_war outage_len_cap stock_fill_months stock_release_months ai_stock_months "
                       "ai_stock_months_shock ai_shock_window ai_stock_below shortfall_band disruption_public_share", ""),
    "SizeClasses": ("classes dry_fraction qualifiers knowledge", ""),
    "SizeClass": ("kind id median sigma_ln p_dry grade_sigma", ""),
    "Qualifier": ("id difficulty requires", ""),
    "BodyDeposits": ("by_body by_composition composition_knee_km max_candidates", ""),
    "Rule": ("p_exists median sigma_ln cost_ratio", ""),
    "Survey": ("id target requires months cost sigma_size sigma_cost p_discover detection note", ""),
    "Detection": ("d50_km ref_au min_delta_au composition by_class", ""),
    "FacilityTemplate": ("id name regimes mass_t crew upkeep_frac functions", ""),
    "Extract": ("kind rate_t", ""), "Depot": ("capacity_t", ""), "Habitat": ("crew", ""), "Sensor": ("survey_class", ""),
    "ReachRule": ("munition_class rule", ""),
    "SurfaceToOrbit": ("body max_regime", ""), "Adjacent": ("max_dv", ""),
    "SpaceParams": ("graph windows logistics facilities debris lift", ""),
    "GraphParams": ("loss_atm descent_aero_frac aerocapture_trim_dv plane_free_deg max_transfer_months time_weight", ""),
    "WindowParams": ("half_width_months penalty_k", ""),
    "LogisticsParams": ("f_tug propellant_per_water", ""),
    "FacilityParams": ("supply_t_per_crew supply_ema_alpha abandon_below abandon_months repair_per_month "
                       "stay_s0 stay_m0_t stay_exp signature", ""),
    "DebrisParams": ("k_debris by_regime", ""), "DebrisRegime": ("regime tau_months beta", ""),
    "LiftParams": ("capability max_site_lat_deg t_per_pad_month max_order_t cost_vs_vehicle reliability", ""),
}
FILES = {  # file -> root struct check applies to every named struct found inside it
    "maps/sol/bodies.ron": "Body", "maps/sol/transfers.ron": "Edge", "maps/sol/gen_rules.ron": "GenRules",
    "core/resources/kinds.ron": "ResourceKind", "core/resources/size_classes.ron": "SizeClasses",
    "core/resources/body_deposits.ron": "BodyDeposits", "core/resources/surveys.ron": "Survey",
    "core/resources/strategic.ron": "StrategicFeed", "core/resources/params.ron": "ResourceParams",
    "core/space/facilities.ron": "FacilityTemplate", "core/space/reach.ron": "ReachRule", "core/space/params.ron": "SpaceParams",
}
ANON = {("GraphParams", "loss_atm"): {"airless", "thin", "thick"}}   # anonymous struct fields: exact key set
# Enum variants that share a struct's name, checked by file: the kinds.ron mechanic names a strategic.ron entry.
VARIANTS = {("core/resources/kinds.ron", "StrategicFeed"): ("tag", "")}
REGIMES = ["Surface", "Low", "Medium", "Synchronous", "High", "Lagrange"]   # Transit is a position state only (WLD-060)


def main(content):
    errors, data = [], {}
    for rel, root in FILES.items():
        path = content / rel
        if not path.exists():
            errors.append(f"{rel}: missing")
            continue
        data[rel] = parse_ron(path.read_text())
        walk(data[rel], rel, errors)
        print(f"{rel:36s} ok" if not [e for e in errors if e.startswith(rel)] else f"{rel:36s} ERRORS")
    errors += cross_checks(data)
    for e in errors:
        print("ERROR", e)
    print(f"\n{len(errors)} errors")
    return 1 if errors else 0


def cross_checks(d):
    errs = []
    if len(d) < len(FILES):
        return errs
    body_ids = {b["id"] for b in d["maps/sol/bodies.ron"]}
    kinds = {k["id"]: k for k in d["core/resources/kinds.ron"]}
    for r in d["core/space/reach.ron"]:
        rule = r["rule"]
        if isinstance(rule, dict) and rule["_t"] == "SurfaceToOrbit":
            errs += check(rule["body"] in body_ids, f"reach: {r['munition_class']} body {rule['body']} unknown")
            errs += check(rule["max_regime"] in REGIMES[1:], f"reach: {r['munition_class']} max_regime {rule['max_regime']}")
    ids = [f["id"] for f in d["core/space/facilities.ron"]]
    errs += check(len(ids) == len(set(ids)), "facilities: duplicate ids")
    for f in d["core/space/facilities.ron"]:
        errs += check(all(g in REGIMES for g in f["regimes"]), f"facility {f['id']}: unknown regime")
        for fn in f["functions"]:
            if isinstance(fn, dict) and fn["_t"] == "Extract":
                k = kinds.get(fn["kind"])
                errs += check(k is not None and k["off_earth"] and k["t_per_unit"], f"facility {f['id']}: Extract kind {fn['kind']} needs off_earth and t_per_unit")
        crew = sum(fn["crew"] for fn in f["functions"] if isinstance(fn, dict) and fn["_t"] == "Habitat")
        errs += check(crew <= f["crew"], f"facility {f['id']}: Habitat crew {crew} exceeds crew {f['crew']}")
    covered = {r["regime"] for r in d["core/space/params.ron"]["debris"]["by_regime"]}
    errs += check(covered == set(REGIMES), f"params: debris by_regime must cover exactly {REGIMES}, has {sorted(covered)}")
    errs += check(all(k["t_per_unit"] or not k["off_earth"] for k in kinds.values()), "kinds: off_earth kind without t_per_unit")
    # WS-08c v0.3 (WLD-075): every StrategicFeed mechanic names a strategic.ron tag carried by exactly one kind.
    tags = [f["tag"] for f in d["core/resources/strategic.ron"]]
    used = [m["tag"] for k in kinds.values() for m in k["mechanics"] if isinstance(m, dict) and m.get("_t") == "StrategicFeed"]
    errs += check(sorted(used) == sorted(set(used)) and set(used) <= set(tags), f"kinds: strategic tags {used} vs strategic.ron {tags}")
    errs += check(all(f["industrial"] is None for f in d["core/resources/strategic.ron"]), "strategic.ron: industrial is reserved (None in Core)")
    return errs


# ---- helpers ----
def walk(v, where, errors):
    """Check every named struct in the tree against SCHEMA."""
    if isinstance(v, dict):
        name = v.get("_t")
        spec = next((VARIANTS[k] for k in VARIANTS if where.startswith(k[0]) and k[1] == name), SCHEMA.get(name))
        if spec:
            req, opt = (set(s.split()) for s in spec)
            keys = set(v) - {"_t"}
            errors += [f"{where}: {name} missing {sorted(req - keys)}"] * bool(req - keys)
            errors += [f"{where}: {name} unknown field {sorted(keys - req - opt)}"] * bool(keys - req - opt)
        for k, x in v.items():
            if (name, k) in ANON and isinstance(x, dict) and set(x) != ANON[(name, k)]:
                errors.append(f"{where}: {name}.{k} keys {sorted(x)} != {sorted(ANON[(name, k)])}")
            walk(x, f"{where}/{v.get('id', name)}", errors)
    elif isinstance(v, (list, tuple)):
        for x in v:
            walk(x, where, errors)


def check(ok, msg):
    return [] if ok else [msg]


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "content"))
