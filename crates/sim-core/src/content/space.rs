//! WS-08b content types (§6, frozen at v0.5 for M4d) and their checks (WLD-050, 051, 060, 075,
//! 076, 079). Types only: the Sol graph model, generation and resource mechanics are M5/M6.
//! `python prototypes/ws08b-sol/schema.py` is the conformance oracle for the field lists.
use crate::state::OrbitRegime;
use serde::{Deserialize, Serialize};
use std::collections::{BTreeMap, BTreeSet};

// ─────────────────────────────── maps/sol ───────────────────────────────

#[derive(Clone, Copy, Debug, PartialEq, Eq, Deserialize, Serialize)]
pub enum BodyClass {
    Star,
    Planet,
    DwarfPlanet,
    Moon,
    Asteroid,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Deserialize, Serialize)]
pub enum Composition {
    Rocky,
    Icy,
    Gas,
    Carbonaceous,
    Stony,
    Metallic,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Deserialize, Serialize)]
pub enum Atmosphere {
    Airless,
    Thin,
    Thick,
}

#[derive(Clone, Copy, Debug, PartialEq, Deserialize, Serialize)]
pub enum SemiMajor {
    Au(f64),
    Km(f64),
}

impl SemiMajor {
    pub fn value(self) -> f64 {
        match self {
            Self::Au(a) | Self::Km(a) => a,
        }
    }
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Orbit {
    pub a: SemiMajor,
    pub inc_deg: f64,
    #[serde(default)]
    pub mean_lon: Option<(f64, f64)>,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Node {
    pub regime: OrbitRegime,
    #[serde(default)]
    pub alt_km: f64,
    #[serde(default)]
    pub apo_alt_km: Option<f64>,
    #[serde(default)]
    pub hub: bool,
    #[serde(default)]
    pub label: Option<String>,
    #[serde(default)]
    pub ascent_dv: Option<f64>,
    #[serde(default)]
    pub descent_dv: Option<f64>,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Body {
    pub id: String,
    pub name: String,
    pub parent: Option<String>,
    pub class: BodyClass,
    pub gm: f64,
    pub radius_km: f64,
    pub orbit: Option<Orbit>,
    pub composition: Composition,
    pub atmosphere: Atmosphere,
    #[serde(default)]
    pub aerocapture: bool,
    #[serde(default)]
    pub homeworld: bool,
    #[serde(default)]
    pub discovered: Option<i32>,
    pub nodes: Vec<Node>,
}

/// Sol-graph node ID: `node.<body stem>.<regime>[_<label>]` (WS-08b §3.2, WLD-060).
pub fn node_id(body_id: &str, n: &Node) -> String {
    let stem = body_id.split_once('.').map_or(body_id, |(_, s)| s);
    let regime = regime_name(n.regime);
    match &n.label {
        Some(l) => format!("node.{stem}.{regime}_{l}"),
        None => format!("node.{stem}.{regime}"),
    }
}

pub fn regime_name(r: OrbitRegime) -> &'static str {
    match r {
        OrbitRegime::Surface => "surface",
        OrbitRegime::Low => "low",
        OrbitRegime::Medium => "medium",
        OrbitRegime::Synchronous => "synchronous",
        OrbitRegime::High => "high",
        OrbitRegime::Lagrange => "lagrange",
        OrbitRegime::Transit => "transit",
    }
}

/// `maps/sol/transfers.ron`: an edge override or extra edge (WS-08b §3.3, WLD-065).
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(rename = "Edge", deny_unknown_fields)]
pub struct TransferDef {
    pub from: String,
    pub to: String,
    pub dv: f64,
    pub months: u16,
    pub source: String,
    #[serde(default)]
    pub one_way: bool,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Deserialize, Serialize)]
pub enum NeoGroup {
    Amor,
    Apollo,
    Aten,
    Atira,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub enum GenOrbit {
    Belt {
        a_au: (f64, f64),
        gaps_au: Vec<(f64, f64)>,
        ecc_rayleigh: f64,
        #[serde(default)]
        ecc_max: Option<f64>,
        #[serde(default)]
        inc_max_deg: Option<f64>,
    },
    NeoGroups(Vec<(NeoGroup, f64)>),
    Trojan {
        of: String,
        l4_share: f64,
        libration_deg: f64,
    },
    Moon {
        hill_fraction: (f64, f64),
        roche_factor: f64,
        min_rel_spacing: f64,
    },
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub enum GenComposition {
    Fixed(Vec<(Composition, f64)>),
    Gradient {
        a_au: (f64, f64),
        stony: (f64, f64),
        metallic: f64,
    },
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct GenClass {
    pub id: String,
    pub max: u32,
    pub count_mean: f64,
    pub parent: String,
    pub class: BodyClass,
    pub orbit: GenOrbit,
    pub inc_rayleigh_deg: f64,
    pub diameter_km: (f64, f64),
    pub size_slope: f64,
    pub composition: GenComposition,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct GenRules {
    pub classes: Vec<GenClass>,
    pub densities_g_cm3: Vec<(Composition, f64)>,
}

// ───────────────────────────── core/resources ─────────────────────────────

#[derive(Clone, Debug, PartialEq, Eq, Deserialize, Serialize)]
pub enum Mechanic {
    Rent,
    CommodityFactor,
    /// Strategic self-sufficiency for a `strategic.ron` tag (WS-08c §4.13; v0.2 `NuclearFeed`).
    StrategicFeed {
        tag: String,
    },
    Propellant,
}

/// Per-deposit supply-outage rule of a kind (WS-08c §4.14).
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct OutageRule {
    /// Base monthly hazard λ0.
    pub hazard: f64,
    pub cut_alpha: f64,
    pub cut_beta: f64,
    /// Median outage length, months.
    pub len_median: f64,
    pub len_sigma: f64,
}

/// Reserved industrial source of a strategic tag (S3, Full; WS-08c §4.15). `None` in Core content.
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct IndustrialSource {
    /// WS-05 capability-line tag.
    pub capability: String,
}

/// `core/resources/strategic.ron`: one strategic tag (WS-08c §4.13, WLD-075).
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct StrategicFeed {
    pub tag: String,
    pub name: String,
    /// WS-05/WS-11 cost multiplier 1 + k_cost (1 − self-sufficiency).
    pub k_cost: f64,
    /// Kind units per real RC bn of tagged program spend.
    pub units_per_rc: f64,
    /// Kind units per RC bn of GDP (annual rate) per fielded tagged tech.
    pub units_per_gdp: f64,
    /// Kind units per month per RC bn of GDP (annual rate): civilian demand that needs no tech (§4.13).
    pub units_per_gdp_base: f64,
    pub stock_max_months: u32,
    pub industrial: Option<IndustrialSource>,
}

/// `core/resources/params.ron`: WS-08c v0.3 constants (§4.8.1, §4.13, §4.14).
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct ResourceParams {
    pub outage_k_unrest: f64,
    pub outage_k_war: f64,
    pub outage_len_cap: u32,
    pub stock_fill_months: u32,
    pub stock_release_months: u32,
    pub ai_stock_months: u32,
    pub ai_stock_months_shock: u32,
    pub ai_shock_window: u32,
    pub ai_stock_below: f64,
    pub shortfall_band: (f64, f64),
    pub disruption_public_share: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct ResourceKind {
    pub id: String,
    pub name: String,
    pub unit: String,
    pub mechanics: Vec<Mechanic>,
    pub on_earth: bool,
    pub off_earth: bool,
    pub price_ref: f64,
    pub cost_ref: f64,
    pub fg_loading: f64,
    pub demand_elasticity: f64,
    pub intensity_decline: f64,
    pub extraction_rate: f64,
    pub dev_months: u32,
    pub capex_months: u32,
    /// Required field; `None` where the kind has no off-Earth use.
    pub t_per_unit: Option<f64>,
    /// Share of 1955 capacity met by GDP-driven demand (WS-08c §4.5).
    pub gdp_demand_share: f64,
    /// Required field; `None` = the kind has no outages.
    pub outage: Option<OutageRule>,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct SizeClass {
    pub kind: String,
    pub id: String,
    pub median: f64,
    pub sigma_ln: f64,
    pub p_dry: f64,
    pub grade_sigma: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Qualifier {
    pub id: String,
    pub difficulty: f64,
    pub requires: Option<String>,
}

#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct SizeClasses {
    pub classes: Vec<SizeClass>,
    pub dry_fraction: f64,
    pub qualifiers: Vec<Qualifier>,
    /// `(knowledge qualifier, observation sigma on ln S)`.
    pub knowledge: Vec<(String, Option<f64>)>,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Rule {
    pub p_exists: f64,
    pub median: f64,
    pub sigma_ln: f64,
    pub cost_ratio: f64,
}

#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct BodyDeposits {
    pub by_body: Vec<(String, String, Rule)>,
    pub by_composition: Vec<(Composition, String, Rule)>,
    /// D_c (§4.4): generated reserves grow with volume up to this diameter, linearly above it.
    pub composition_knee_km: f64,
    pub max_candidates: u32,
}

impl BodyDeposits {
    /// Multiplier on a `by_composition` median for a body of this diameter: D · min(D, D_c)².
    pub fn reserve_scale(&self, diameter_km: f64) -> f64 {
        diameter_km * diameter_km.min(self.composition_knee_km).powi(2)
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Deserialize, Serialize)]
pub enum SurveyTarget {
    Region,
    Deposit,
    Sky,
    Body,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Survey {
    pub id: String,
    pub target: SurveyTarget,
    pub requires: Vec<String>,
    pub months: u32,
    pub cost: f64,
    pub sigma_size: f64,
    pub sigma_cost: Option<f64>,
    pub p_discover: f64,
    /// Telescopic size threshold (§4.8); required for `Sky` surveys, `None` for the rest.
    pub detection: Option<Detection>,
    pub note: String,
}

/// Distance-aware telescopic detection (WS-08c §4.8). Reflected flux ∝ D² / (r² Δ²), so the diameter found
/// half as easily grows with r·Δ.
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Detection {
    /// D50 by observatory tier (first = tier 1), for a body at `ref_au` with every factor 1.
    pub d50_km: Vec<f64>,
    pub ref_au: f64,
    /// Floor on the observer distance Δ = |r − 1|, for bodies near 1 AU.
    pub min_delta_au: f64,
    /// D50 multiplier by composition (albedo); unlisted = 1.
    pub composition: Vec<(Composition, f64)>,
    /// D50 multiplier by generation class (glare, targeted searches); unlisted = 1.
    pub by_class: Vec<(String, f64)>,
}

impl Detection {
    /// Chance that one annual survey at `tier` (from 1) finds the body. `r_au` is its heliocentric
    /// semimajor axis (the parent's for a moon); `class` is its generation class, if generated.
    pub fn p_discover(
        &self,
        tier: usize,
        diameter_km: f64,
        composition: Composition,
        class: Option<&str>,
        r_au: f64,
    ) -> f64 {
        let tier = tier.clamp(1, self.d50_km.len());
        let albedo = self.composition.iter().find(|(c, _)| *c == composition);
        let search = self
            .by_class
            .iter()
            .find(|(c, _)| Some(c.as_str()) == class);
        let range =
            r_au * (r_au - 1.0).abs().max(self.min_delta_au) / (self.ref_au * (self.ref_au - 1.0));
        let d50 = self.d50_km[tier - 1]
            * albedo.map_or(1.0, |a| a.1)
            * search.map_or(1.0, |s| s.1)
            * range;
        1.0 - (-(diameter_km / d50).powi(2)).exp()
    }
}

// ─────────────────────────────── core/space ───────────────────────────────

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub enum FacilityFunction {
    Habitat { crew: u32 },
    Extract { kind: String, rate_t: f64 },
    Depot { capacity_t: f64 },
    Resupply,
    Sensor { survey_class: String },
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct FacilityTemplate {
    pub id: String,
    pub name: String,
    pub regimes: Vec<OrbitRegime>,
    pub mass_t: f64,
    pub crew: u32,
    pub upkeep_frac: f64,
    pub functions: Vec<FacilityFunction>,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub enum ReachKind {
    SameNode,
    SurfaceToOrbit {
        body: String,
        max_regime: OrbitRegime,
    },
    Adjacent {
        max_dv: f64,
    },
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct ReachRule {
    pub munition_class: String,
    pub rule: ReachKind,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct AtmLoss {
    pub airless: f64,
    pub thin: f64,
    pub thick: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct GraphParams {
    pub loss_atm: AtmLoss,
    pub descent_aero_frac: f64,
    pub aerocapture_trim_dv: f64,
    pub plane_free_deg: f64,
    pub max_transfer_months: u32,
    pub time_weight: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct WindowParams {
    pub half_width_months: u32,
    pub penalty_k: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct LogisticsParams {
    pub f_tug: f64,
    pub propellant_per_water: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct FacilityParams {
    pub supply_t_per_crew: f64,
    pub supply_ema_alpha: f64,
    pub abandon_below: f64,
    pub abandon_months: u32,
    pub repair_per_month: f64,
    pub stay_s0: f64,
    pub stay_m0_t: f64,
    pub stay_exp: f64,
    pub signature: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct DebrisRegime {
    pub regime: OrbitRegime,
    pub tau_months: f64,
    pub beta: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct DebrisParams {
    pub k_debris: f64,
    pub by_regime: Vec<DebrisRegime>,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct LiftParams {
    pub capability: String,
    pub max_site_lat_deg: f64,
    pub t_per_pad_month: f64,
    pub max_order_t: f64,
    pub cost_vs_vehicle: f64,
    pub reliability: f64,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct SpaceParams {
    pub graph: GraphParams,
    pub windows: WindowParams,
    pub logistics: LogisticsParams,
    pub facilities: FacilityParams,
    pub debris: DebrisParams,
    pub lift: LiftParams,
}

// ─────────────────────────────── validation ───────────────────────────────

/// `x > 0` that is false for NaN (clippy rejects the negated comparison).
fn pos(x: f64) -> bool {
    x > 0.0
}

/// Sol content as loaded.
pub struct SolFiles<'a> {
    pub bodies: &'a [Body],
    pub transfers: &'a [TransferDef],
    pub gen_rules: Option<&'a GenRules>,
}

/// WLD-050: Sol bodies, nodes and overrides.
pub fn validate_sol(s: &SolFiles, errs: &mut Vec<String>) {
    let file = "maps/sol/bodies.ron";
    let ids: BTreeSet<&str> = s.bodies.iter().map(|b| b.id.as_str()).collect();
    if ids.len() != s.bodies.len() {
        errs.push(format!("{file}: duplicate body id"));
    }
    let mut nodes = BTreeSet::new();
    for b in s.bodies {
        if let Some(p) = &b.parent
            && !ids.contains(p.as_str())
        {
            errs.push(format!("{file}: {}: parent {p} does not exist", b.id));
        }
        if !pos(b.gm) || !pos(b.radius_km) {
            errs.push(format!("{file}: {}: gm and radius_km must be > 0", b.id));
        }
        if b.orbit.as_ref().is_some_and(|o| !pos(o.a.value())) {
            errs.push(format!("{file}: {}: orbit a must be > 0", b.id));
        }
        if !b.nodes.is_empty() {
            let hubs = b.nodes.iter().filter(|n| n.hub).count();
            if hubs != 1 {
                errs.push(format!(
                    "{file}: {}: {hubs} hubs, exactly one required",
                    b.id
                ));
            }
        }
        let landable = b.class != BodyClass::Star && b.composition != Composition::Gas;
        for n in &b.nodes {
            if n.regime == OrbitRegime::Transit {
                errs.push(format!(
                    "{file}: {}: Transit is a position state, not a node",
                    b.id
                ));
            }
            if n.regime == OrbitRegime::Surface && !landable {
                errs.push(format!(
                    "{file}: {}: Surface node on a body that cannot be landed on",
                    b.id
                ));
            }
            if !nodes.insert(node_id(&b.id, n)) {
                errs.push(format!(
                    "{file}: {}: duplicate node {}",
                    b.id,
                    node_id(&b.id, n)
                ));
            }
        }
    }
    for t in s.transfers {
        for end in [&t.from, &t.to] {
            if !nodes.contains(end.as_str()) {
                errs.push(format!(
                    "maps/sol/transfers.ron: {} → {}: unknown node {end}",
                    t.from, t.to
                ));
            }
        }
    }
    if let Some(g) = s.gen_rules {
        for c in &g.classes {
            if !ids.contains(c.parent.as_str()) {
                errs.push(format!(
                    "maps/sol/gen_rules.ron: {}: parent {} does not exist",
                    c.id, c.parent
                ));
            }
        }
    }
}

/// Resource and space files together: ranges (σ > 0, probabilities in [0, 1]), references, and
/// the tag grammar (WLD-075, WLD-076).
pub struct ResourceFiles<'a> {
    pub kinds: &'a [ResourceKind],
    pub sizes: &'a SizeClasses,
    pub body_deposits: &'a BodyDeposits,
    pub surveys: &'a [Survey],
    pub facilities: &'a [FacilityTemplate],
    pub reach: &'a [ReachRule],
    pub params: Option<&'a SpaceParams>,
    pub bodies: &'a [Body],
    /// `(region, land?, tags)` from `maps/<map>/resources.ron`.
    pub earth: &'a [(String, bool, Vec<String>)],
    pub strategic: &'a [StrategicFeed],
    pub gen_rules: Option<&'a GenRules>,
}

pub fn validate_resources(r: &ResourceFiles, errs: &mut Vec<String>) {
    let kinds: BTreeMap<&str, &ResourceKind> = r.kinds.iter().map(|k| (k.id.as_str(), k)).collect();
    if kinds.len() != r.kinds.len() {
        errs.push("core/resources/kinds.ron: duplicate kind id".into());
    }
    for k in r.kinds {
        if k.mechanics.is_empty() {
            errs.push(format!(
                "core/resources/kinds.ron: {}: needs at least one mechanic (WLD-075)",
                k.id
            ));
        }
        if !(0.0..=1.0).contains(&k.gdp_demand_share) {
            errs.push(format!(
                "core/resources/kinds.ron: {}: gdp_demand_share outside [0, 1]",
                k.id
            ));
        }
        if let Some(o) = &k.outage
            && (!(0.0..=1.0).contains(&o.hazard)
                || !pos(o.cut_alpha)
                || !pos(o.cut_beta)
                || !pos(o.len_median)
                || !pos(o.len_sigma))
        {
            errs.push(format!(
                "core/resources/kinds.ron: {}: outage hazard outside [0, 1] or a parameter ≤ 0",
                k.id
            ));
        }
        if k.off_earth && k.t_per_unit.is_none_or(|t| !pos(t)) {
            errs.push(format!(
                "core/resources/kinds.ron: {}: off_earth kind needs t_per_unit > 0",
                k.id
            ));
        }
    }
    validate_strategic(r.kinds, r.strategic, errs);
    let sizes = r.sizes;
    let classes: BTreeSet<(&str, &str)> = sizes
        .classes
        .iter()
        .map(|c| (c.kind.as_str(), c.id.as_str()))
        .collect();
    for c in &sizes.classes {
        let f = format!("core/resources/size_classes.ron: {}.{}", c.kind, c.id);
        if !kinds.contains_key(c.kind.as_str()) {
            errs.push(format!("{f}: unknown kind"));
        }
        if !pos(c.sigma_ln) || !pos(c.grade_sigma) || !pos(c.median) {
            errs.push(format!("{f}: median, sigma_ln and grade_sigma must be > 0"));
        }
        if !(0.0..=1.0).contains(&c.p_dry) {
            errs.push(format!("{f}: p_dry outside [0, 1]"));
        }
    }
    let location: BTreeSet<&str> = sizes.qualifiers.iter().map(|q| q.id.as_str()).collect();
    let knowledge: BTreeSet<&str> = sizes.knowledge.iter().map(|(k, _)| k.as_str()).collect();
    for (i, (_, sigma)) in sizes.knowledge.iter().enumerate() {
        if sigma.is_some_and(|s| !pos(s)) {
            errs.push(format!(
                "core/resources/size_classes.ron: knowledge[{i}] sigma must be > 0"
            ));
        }
    }
    // Earth tags: <kind without "res.">.<size class>[.<qualifier>]* (§4.4).
    for (region, land, tags) in r.earth {
        let f = format!("maps/earth/resources.ron: {region}");
        if !land {
            errs.push(format!("{f}: not a land region (WLD-010)"));
        }
        for tag in tags {
            let mut parts = tag.split('.');
            let (kind, size) = (parts.next().unwrap_or(""), parts.next().unwrap_or(""));
            let kind_id = format!("res.{kind}");
            if !kinds.get(kind_id.as_str()).is_some_and(|k| k.on_earth) {
                errs.push(format!("{f}: tag {tag}: unknown Earth kind {kind}"));
            } else if !classes.contains(&(kind_id.as_str(), size)) {
                errs.push(format!(
                    "{f}: tag {tag}: unknown size class {size} for {kind}"
                ));
            } else if let Some(q) = parts.find(|q| !location.contains(q) && !knowledge.contains(q))
            {
                errs.push(format!("{f}: tag {tag}: unknown qualifier {q}"));
            }
        }
    }
    // Off-Earth rules.
    let body_ids: BTreeSet<&str> = r.bodies.iter().map(|b| b.id.as_str()).collect();
    let check_rule = |f: &str, kind: &str, rule: &Rule, errs: &mut Vec<String>| {
        if !kinds.get(kind).is_some_and(|k| k.off_earth) {
            errs.push(format!("{f}: unknown off-Earth kind {kind}"));
        }
        if !(0.0..=1.0).contains(&rule.p_exists) {
            errs.push(format!("{f}: p_exists outside [0, 1]"));
        }
        if !pos(rule.sigma_ln) || !pos(rule.median) || !pos(rule.cost_ratio) {
            errs.push(format!("{f}: median, sigma_ln and cost_ratio must be > 0"));
        }
    };
    for (body, kind, rule) in &r.body_deposits.by_body {
        let f = format!("core/resources/body_deposits.ron: {body}/{kind}");
        if !body_ids.contains(body.as_str()) {
            errs.push(format!("{f}: unknown body"));
        }
        check_rule(&f, kind, rule, errs);
    }
    if !r.body_deposits.by_composition.is_empty() && !pos(r.body_deposits.composition_knee_km) {
        errs.push("core/resources/body_deposits.ron: composition_knee_km must be > 0".into());
    }
    for (comp, kind, rule) in &r.body_deposits.by_composition {
        check_rule(
            &format!("core/resources/body_deposits.ron: {comp:?}/{kind}"),
            kind,
            rule,
            errs,
        );
    }
    let d = r.body_deposits;
    let per_composition = d
        .by_composition
        .iter()
        .map(|(c, ..)| d.by_composition.iter().filter(|x| x.0 == *c).count())
        .max()
        .unwrap_or(0);
    let generated: usize = r
        .gen_rules
        .map_or(0, |g| g.classes.iter().map(|c| c.max as usize).sum());
    let bound = d.by_body.len() + per_composition * generated;
    if bound > d.max_candidates as usize {
        errs.push(format!(
            "core/resources/body_deposits.ron: candidate bound {bound} exceeds max_candidates {}",
            d.max_candidates
        ));
    }
    for s in r.surveys {
        let f = format!("core/resources/surveys.ron: {}", s.id);
        if !pos(s.sigma_size) || s.sigma_cost.is_some_and(|c| !pos(c)) {
            errs.push(format!("{f}: sigma must be > 0"));
        }
        if !(0.0..=1.0).contains(&s.p_discover) {
            errs.push(format!("{f}: p_discover outside [0, 1]"));
        }
        if s.detection.is_some() != (s.target == SurveyTarget::Sky) {
            errs.push(format!("{f}: detection is required for Sky surveys only"));
        }
        if let Some(d) = &s.detection {
            if d.d50_km.is_empty()
                || !d.d50_km.iter().all(|x| pos(*x))
                || !pos(d.ref_au - 1.0)
                || !pos(d.min_delta_au)
                || !d.composition.iter().all(|(_, x)| pos(*x))
                || !d.by_class.iter().all(|(_, x)| pos(*x))
            {
                errs.push(format!(
                    "{f}: detection needs d50_km, factors and min_delta_au > 0 and ref_au > 1"
                ));
            }
            for (class, _) in &d.by_class {
                if !r
                    .gen_rules
                    .is_some_and(|g| g.classes.iter().any(|c| &c.id == class))
                {
                    errs.push(format!("{f}: unknown generation class {class}"));
                }
            }
        }
    }
    // Space files (§6 cross-checks from schema.py).
    for rr in r.reach {
        if let ReachKind::SurfaceToOrbit { body, max_regime } = &rr.rule {
            if !body_ids.contains(body.as_str()) {
                errs.push(format!(
                    "core/space/reach.ron: {}: unknown body {body}",
                    rr.munition_class
                ));
            }
            if matches!(max_regime, OrbitRegime::Surface | OrbitRegime::Transit) {
                errs.push(format!(
                    "core/space/reach.ron: {}: max_regime must be an orbital regime",
                    rr.munition_class
                ));
            }
        }
    }
    let mut seen = BTreeSet::new();
    for f in r.facilities {
        let w = format!("core/space/facilities.ron: {}", f.id);
        if !seen.insert(f.id.as_str()) {
            errs.push(format!("{w}: duplicate id"));
        }
        if f.regimes.contains(&OrbitRegime::Transit) {
            errs.push(format!("{w}: Transit is not a facility regime"));
        }
        let mut crew = 0;
        for func in &f.functions {
            match func {
                FacilityFunction::Habitat { crew: c } => crew += c,
                FacilityFunction::Extract { kind, .. }
                    if !kinds
                        .get(kind.as_str())
                        .is_some_and(|k| k.off_earth && k.t_per_unit.is_some()) =>
                {
                    errs.push(format!(
                        "{w}: Extract kind {kind} needs off_earth and t_per_unit"
                    ));
                }
                _ => {}
            }
        }
        if crew > f.crew {
            errs.push(format!("{w}: Habitat crew {crew} exceeds crew {}", f.crew));
        }
    }
    if let Some(p) = r.params {
        let covered: BTreeSet<OrbitRegime> = p.debris.by_regime.iter().map(|d| d.regime).collect();
        let want: BTreeSet<OrbitRegime> = [
            OrbitRegime::Surface,
            OrbitRegime::Low,
            OrbitRegime::Medium,
            OrbitRegime::Synchronous,
            OrbitRegime::High,
            OrbitRegime::Lagrange,
        ]
        .into();
        if covered != want || p.debris.by_regime.len() != want.len() {
            errs.push("core/space/params.ron: debris by_regime must cover every regime but Transit exactly once".into());
        }
    }
}

/// WLD-075 (v0.3): every `StrategicFeed` mechanic names a `strategic.ron` tag, no tag is carried by two
/// kinds, and the reserved industrial source stays `None` (WS-08c §4.13, §4.15).
fn validate_strategic(kinds: &[ResourceKind], strategic: &[StrategicFeed], errs: &mut Vec<String>) {
    let file = "core/resources/strategic.ron";
    let tags: BTreeSet<&str> = strategic.iter().map(|f| f.tag.as_str()).collect();
    if tags.len() != strategic.len() {
        errs.push(format!("{file}: duplicate tag"));
    }
    for f in strategic {
        if f.industrial.is_some() {
            errs.push(format!(
                "{file}: {}: industrial is reserved for Full (S3) and must be None",
                f.tag
            ));
        }
        if f.k_cost < 0.0
            || f.units_per_rc < 0.0
            || f.units_per_gdp < 0.0
            || f.units_per_gdp_base < 0.0
        {
            errs.push(format!("{file}: {}: k_cost and units must be ≥ 0", f.tag));
        }
    }
    let mut carried: BTreeMap<&str, &str> = BTreeMap::new();
    for k in kinds {
        for m in &k.mechanics {
            let Mechanic::StrategicFeed { tag } = m else {
                continue;
            };
            if !tags.contains(tag.as_str()) {
                errs.push(format!(
                    "core/resources/kinds.ron: {}: unknown strategic tag {tag} (WLD-075)",
                    k.id
                ));
            } else if k.gdp_demand_share >= 1.0
                && strategic
                    .iter()
                    .any(|f| f.tag == *tag && f.units_per_gdp_base > 0.0)
            {
                errs.push(format!(
                    "core/resources/kinds.ron: {}: tag {tag} has civilian base demand, so gdp_demand_share must be < 1 (WLD-075)",
                    k.id
                ));
            } else if let Some(other) = carried.insert(tag, &k.id) {
                errs.push(format!(
                    "core/resources/kinds.ron: {}: strategic tag {tag} already carried by {other} (WLD-075)",
                    k.id
                ));
            }
        }
    }
}
