//! WS-08a structural and referential validation (ported from the content-check prototype).
//! Collects every error in one pass (ARC-051); each names its file and ID.
use super::setting::*;
use super::{Content, files_recursive};
use crate::state::EdgeKind;
use std::collections::{BTreeMap, BTreeSet, VecDeque};
use std::fs;
use std::path::Path;

/// Raw-text checks: map files never mention polities (WLD-046). Setting files carry the setting's own
/// disclaimer and the provenance legend in their header; the scenario file carries the disclaimer (WLD-035).
pub(super) fn check_text(
    map_dir: &Path,
    set_dir: &Path,
    scenario: &Path,
    disclaimer: Option<&str>,
    errs: &mut Vec<String>,
) {
    // Only `.ron` files are simulation content; flags and `display.geojson` are read by the front
    // end alone (§3.6, WLD-035).
    let ron_in = |dir| {
        let files = files_recursive(dir).into_iter();
        files.filter(|p| p.extension().is_some_and(|x| x == "ron"))
    };
    for path in ron_in(map_dir) {
        let text = fs::read_to_string(&path).unwrap_or_default();
        if text.contains("polity.") {
            errs.push(format!(
                "{}: map file references a polity ID (ARC-052)",
                path.display()
            ));
        }
    }
    // Without a parsed setting there is no disclaimer to check against; the parse error stands alone.
    let Some(disclaimer) = disclaimer else { return };
    for path in ron_in(set_dir) {
        let text = fs::read_to_string(&path).unwrap_or_default();
        let head: String = text.lines().take(6).collect::<Vec<_>>().join("\n");
        if disclaimer.is_empty() || !head.contains(disclaimer) || !head.contains(PROVENANCE_LEGEND)
        {
            errs.push(format!(
                "{}: missing disclaimer/provenance header",
                path.display()
            ));
        }
    }
    let text = fs::read_to_string(scenario).unwrap_or_default();
    if disclaimer.is_empty() || !text.contains(disclaimer) {
        errs.push(format!("{}: missing disclaimer header", scenario.display()));
    }
}

/// Earth's surface for R = 6371 km (the radius behind edge costs).
const EARTH_SURFACE_KM2: f64 = 4.0 * std::f64::consts::PI * 6371.0 * 6371.0;
/// The regions tile the sphere; 1% catches a dropped zero, a doubled region or a unit slip.
const AREA_TOLERANCE: f64 = 0.01;

/// WLD-039: every area is positive and below Earth's surface; together they tile it. The sum is only
/// checked when every region passes, so one bad value reports one error.
fn check_areas(regions: &[Region], errs: &mut Vec<String>) {
    let before = errs.len();
    for r in regions {
        if r.area_km2 == 0 || f64::from(r.area_km2) > EARTH_SURFACE_KM2 {
            errs.push(format!(
                "regions.ron: {}: area_km2 {} outside (0, Earth surface]",
                r.id, r.area_km2
            ));
        }
    }
    let total: f64 = regions.iter().map(|r| f64::from(r.area_km2)).sum();
    if !regions.is_empty()
        && errs.len() == before
        && (total / EARTH_SURFACE_KM2 - 1.0).abs() > AREA_TOLERANCE
    {
        errs.push(format!(
            "regions.ron: area_km2 sums to {total:.0} km², Earth is {EARTH_SURFACE_KM2:.0} km² ±{:.0}%",
            AREA_TOLERANCE * 100.0
        ));
    }
}

/// Structural and referential rules across map and setting.
pub fn validate(c: &Content, errs: &mut Vec<String>) {
    let s = &c.setting;
    let (start, end) = (c.scenario.start, c.scenario.end);
    for (name, (year, month)) in [("start", start), ("end", end)] {
        if !(1..=12).contains(&month) {
            errs.push(format!(
                "scenario {}: {name} ({year}, {month}) has no such month",
                c.scenario.id
            ));
        }
    }
    if end < start {
        errs.push(format!(
            "scenario {}: end {end:?} is before start {start:?}",
            c.scenario.id
        ));
    }
    if c.setting_parsed && s.map != c.scenario.map {
        errs.push(format!(
            "setting.ron: map {} != scenario map {}",
            s.map, c.scenario.map
        ));
    }
    if c.setting_parsed && s.id != c.scenario.setting {
        errs.push(format!(
            "setting.ron: id {} != scenario setting {}",
            s.id, c.scenario.setting
        ));
    }
    if c.setting_parsed && s.disclaimer.trim().is_empty() {
        errs.push("setting.ron: disclaimer text missing".into());
    }

    // regions
    let mut region: BTreeMap<&str, &Region> = BTreeMap::new();
    for r in &c.regions {
        check_id(&r.id, "region.", "regions.ron", errs);
        if region.insert(&r.id, r).is_some() {
            errs.push(format!("regions.ron: duplicate id {}", r.id));
        }
        if r.terrain.is_sea() && r.island {
            errs.push(format!("regions.ron: {}: sea zone flagged as island", r.id));
        }
        if r.frontage
            .is_some_and(|f| !(f.is_finite() && f > 0.0) || r.terrain.is_sea())
        {
            errs.push(format!(
                "regions.ron: {}: frontage must be finite, > 0 km and on a land region",
                r.id
            ));
        }
    }
    check_areas(&c.regions, errs);
    let is_land = |id: &str| region.get(id).is_some_and(|r| !r.terrain.is_sea());

    // edges
    let mut seen = BTreeSet::new();
    let mut adj: BTreeMap<&str, Vec<&str>> = BTreeMap::new();
    let mut coast: BTreeSet<&str> = BTreeSet::new();
    for (a, b, e) in &c.edges {
        let tag = format!("edges.ron: {a}–{b}");
        let (Some(ra), Some(rb)) = (region.get(a.as_str()), region.get(b.as_str())) else {
            errs.push(format!("{tag}: endpoint not a region"));
            continue;
        };
        if a == b || !seen.insert((a.min(b), a.max(b))) {
            errs.push(format!("{tag}: self-loop or duplicate edge"));
        }
        let domain_ok = match e.kind {
            EdgeKind::Land | EdgeKind::Strait => !ra.terrain.is_sea() && !rb.terrain.is_sea(),
            EdgeKind::Coast => ra.terrain.is_sea() != rb.terrain.is_sea(),
            EdgeKind::SeaLane => ra.terrain.is_sea() && rb.terrain.is_sea(),
        };
        if !domain_ok {
            errs.push(format!(
                "{tag}: {:?} edge joins the wrong region domains",
                e.kind
            ));
        }
        let km = haversine_km((ra.lat, ra.lon), (rb.lat, rb.lon));
        if (e.cost as f64 - km).abs() > 1.0 {
            errs.push(format!(
                "{tag}: cost {} != great-circle {:.0} km",
                e.cost, km
            ));
        }
        for cp in &e.chokepoint {
            if !is_land(cp) {
                errs.push(format!("{tag}: chokepoint {cp} is not a land region"));
            }
        }
        if e.kind == EdgeKind::Coast {
            coast.insert(a);
            coast.insert(b);
        }
        adj.entry(a).or_default().push(b);
        adj.entry(b).or_default().push(a);
    }
    for r in &c.regions {
        if (r.terrain.is_sea() || r.island) && !coast.contains(r.id.as_str()) {
            errs.push(format!("edges.ron: {} has no Coast edge", r.id));
        }
    }
    if let Some(first) = c.regions.first() {
        let reached = bfs(first.id.as_str(), &adj);
        for r in &c.regions {
            if !reached.contains(r.id.as_str()) {
                errs.push(format!("edges.ron: {} unreachable from {}", r.id, first.id));
            }
        }
    }

    // polities
    let mut polity: BTreeMap<&str, &Polity> = BTreeMap::new();
    for p in &c.polities {
        check_id(&p.id, "polity.", &polity_file(&p.id), errs);
        if polity.insert(&p.id, p).is_some() {
            errs.push(format!("{}: duplicate id {}", polity_file(&p.id), p.id));
        }
    }
    let unparsed: BTreeSet<&str> = c.unparsed_polities.iter().map(String::as_str).collect();
    let known_polity = |id: &str| polity.contains_key(id) || unparsed.contains(id);
    for id in &s.default_high {
        if !polity.get(id.as_str()).is_some_and(|p| p.hf_candidate) {
            errs.push(format!(
                "setting.ron: default_high {id} is not an hf_candidate polity"
            ));
        }
    }
    if c.setting_parsed && s.ai_high.is_some_and(|n| n > MAX_AI_HIGH) {
        errs.push(format!(
            "setting.ron: ai_high {} exceeds {MAX_AI_HIGH}",
            s.ai_high.unwrap_or_default()
        ));
    }
    for Override::AiHigh(n) in &c.scenario.overrides {
        if *n > MAX_AI_HIGH {
            errs.push(format!(
                "scenario {}: AiHigh({n}) exceeds {MAX_AI_HIGH}",
                c.scenario.id
            ));
        }
    }
    if s.default_high.len() > 5 {
        errs.push("setting.ron: default_high exceeds 5 AI high-fidelity polities".into());
    }

    // ownership
    let mut owner: BTreeMap<&str, &str> = BTreeMap::new();
    for (r, p) in &c.ownership {
        if !is_land(r) {
            errs.push(format!("ownership.ron: {r} is not a land region"));
        }
        if !known_polity(p) {
            errs.push(format!("ownership.ron: {r}: unknown polity {p}"));
        }
        if owner.insert(r, p).is_some() {
            errs.push(format!("ownership.ron: {r} owned more than once"));
        }
    }
    let status: BTreeMap<&str, RegionStatus> =
        c.status.iter().map(|(r, k)| (r.as_str(), *k)).collect();
    for r in c.regions.iter().filter(|r| !r.terrain.is_sea()) {
        let unowned = status.get(r.id.as_str()) == Some(&RegionStatus::Unowned);
        match (owner.contains_key(r.id.as_str()), unowned) {
            (false, false) => {
                errs.push(format!("ownership.ron: land region {} has no owner", r.id))
            }
            (true, true) => errs.push(format!("status.ron: {} is Unowned but has an owner", r.id)),
            _ => {}
        }
    }
    for p in &c.polities {
        if owner.get(p.capital.as_str()) != Some(&p.id.as_str()) {
            errs.push(format!(
                "{}: {} capital {} is not owned by it",
                polity_file(&p.id),
                p.id,
                p.capital
            ));
        }
        if !owner.values().any(|o| *o == p.id) {
            errs.push(format!("ownership.ron: {} owns no region", p.id));
        }
    }

    // subjects (WLD-013)
    let subject_ids: BTreeSet<&str> = c.subjects.iter().map(|(s, _, _)| s.as_str()).collect();
    let mut overlords: BTreeMap<&str, Vec<SubjectKind>> = BTreeMap::new();
    for (sub, over, kind) in &c.subjects {
        for id in [sub, over] {
            if !known_polity(id) {
                errs.push(format!("subjects.ron: unknown polity {id}"));
            }
        }
        if sub == over || subject_ids.contains(over.as_str()) {
            errs.push(format!(
                "subjects.ron: {sub}: overlord {over} is itself a subject or the same polity"
            ));
        }
        overlords.entry(sub).or_default().push(*kind);
    }
    for (sub, kinds) in &overlords {
        let condo = kinds.iter().all(|k| *k == SubjectKind::Condominium);
        if (kinds.len() > 1 && !condo) || (condo && kinds.len() < 2) {
            errs.push(format!(
                "subjects.ron: {sub}: only a Condominium has (and needs) several overlords"
            ));
        }
    }

    // status (WLD-011)
    for (r, k) in &c.status {
        if !is_land(r) {
            errs.push(format!("status.ron: {r} is not a land region"));
        }
        if *k != RegionStatus::Unowned {
            match owner.get(r.as_str()) {
                None => errs.push(format!("status.ron: {r} is {k:?} but has no owner")),
                Some(o) if subject_ids.contains(o) => errs.push(format!(
                    "status.ron: {r} is held by subject {o}; status applies to direct holdings only"
                )),
                _ => {}
            }
        }
    }

    // claims (WLD-012)
    let mut claim_seen = BTreeSet::new();
    for (r, p, _) in &c.claims {
        if !is_land(r) || !known_polity(p) {
            errs.push(format!("claims.ron: {r}/{p}: unknown region or polity"));
        }
        if owner.get(r.as_str()) == Some(&p.as_str()) {
            errs.push(format!("claims.ron: {p} claims its own region {r}"));
        }
        if !claim_seen.insert((r, p)) {
            errs.push(format!("claims.ron: duplicate claim {r}/{p}"));
        }
    }

    // alliances (WLD-015)
    let mut alliance_ids = BTreeSet::new();
    for a in &c.alliances {
        check_id(&a.id, "alliance.", "alliances.ron", errs);
        if !alliance_ids.insert(&a.id) {
            errs.push(format!("alliances.ron: duplicate id {}", a.id));
        }
        let members: BTreeSet<&String> = a.members.iter().collect();
        if members.len() < 2 || members.len() != a.members.len() {
            errs.push(format!("alliances.ron: {} needs ≥2 distinct members", a.id));
        }
        for m in &a.members {
            if !known_polity(m) {
                errs.push(format!("alliances.ron: {}: unknown member {m}", a.id));
            }
        }
    }

    // start state (WLD-020, WLD-023)
    let mut start: BTreeMap<&str, &StartState> = BTreeMap::new();
    for st in &c.start {
        if !known_polity(&st.polity) {
            errs.push(format!("start.ron: unknown polity {}", st.polity));
        }
        if start.insert(&st.polity, st).is_some() {
            errs.push(format!("start.ron: duplicate entry for {}", st.polity));
        }
    }
    for p in &c.polities {
        if !start.contains_key(p.id.as_str()) {
            errs.push(format!("start.ron: no entry for {}", p.id));
        }
    }
    for (sub, _, kind) in &c.subjects {
        let Some(st) = start.get(sub.as_str()) else {
            continue;
        };
        let ok = match kind {
            SubjectKind::ConstituentRepublic => {
                st.government == Government::SingleParty && st.forces.posture == Posture::Minimal
            }
            SubjectKind::Commonwealth => true,
            _ => st.government == Government::ColonialAdministration,
        };
        if !ok {
            errs.push(format!(
                "start.ron: {sub}: start state inconsistent with {kind:?} status"
            ));
        }
    }

    // display aliases (WLD-048)
    for (r, name, _) in &c.region_names {
        if !region.contains_key(r.as_str()) || name.trim().is_empty() {
            errs.push(format!("region_names.ron: bad entry {r}"));
        }
    }

    // deposit start levels (WLD-017)
    let deposits = earth_deposits(&c.resources);
    let mut seen_dep = BTreeSet::new();
    for (id, dev) in &c.deposit_start {
        match deposits.get(id.as_str()) {
            None => errs.push(format!("deposit_start.ron: unknown deposit {id}")),
            Some(tag) if tag.split('.').any(|q| q == "unknown") => errs.push(format!(
                "deposit_start.ron: {id} is tagged unknown (found after the start) and cannot be developed"
            )),
            _ => {}
        }
        if !(0.0..=1.0).contains(dev) {
            errs.push(format!("deposit_start.ron: {id}: dev {dev} outside [0, 1]"));
        }
        if !seen_dep.insert(id) {
            errs.push(format!("deposit_start.ron: duplicate entry for {id}"));
        }
    }
}

/// Earth deposit IDs per WS-08b §4.1 G-8: `deposit.<region stem>.<tag>`, with `#2`, `#3`, … on a
/// tag repeated within a region (file order). Maps ID → tag.
pub fn earth_deposits(resources: &[(String, Vec<String>)]) -> BTreeMap<String, String> {
    let mut out = BTreeMap::new();
    for (region, tags) in resources {
        let stem = region.strip_prefix("region.").unwrap_or(region);
        let mut count: BTreeMap<&str, usize> = BTreeMap::new();
        for tag in tags {
            let n = count.entry(tag.as_str()).or_insert(0);
            *n += 1;
            let suffix = if *n > 1 {
                format!("#{n}")
            } else {
                String::new()
            };
            out.insert(format!("deposit.{stem}.{tag}{suffix}"), tag.clone());
        }
    }
    out
}

// ───────────────────────────── helpers ─────────────────────────────

/// Great-circle distance between centroids, km (WLD-043). Also the basis for derived air reach (WLD-042).
pub fn haversine_km(p: (f64, f64), q: (f64, f64)) -> f64 {
    let (la1, lo1, la2, lo2) = (
        p.0.to_radians(),
        p.1.to_radians(),
        q.0.to_radians(),
        q.1.to_radians(),
    );
    let h = ((la2 - la1) / 2.0).sin().powi(2)
        + la1.cos() * la2.cos() * ((lo2 - lo1) / 2.0).sin().powi(2);
    2.0 * 6371.0 * h.sqrt().asin()
}

/// Case-insensitive whole-word (or whole-phrase) containment.
pub fn contains_word(haystack: &str, needle: &str) -> bool {
    let words = |s: &str| -> Vec<String> {
        s.split(|ch: char| !ch.is_alphanumeric())
            .filter(|w| !w.is_empty())
            .map(str::to_lowercase)
            .collect()
    };
    let (h, n) = (words(haystack), words(needle));
    !n.is_empty() && h.windows(n.len()).any(|w| w == n.as_slice())
}

fn polity_file(id: &str) -> String {
    format!("polities/{}.ron", id.strip_prefix("polity.").unwrap_or(id))
}

fn check_id(id: &str, prefix: &str, file: &str, errs: &mut Vec<String>) {
    let rest = id.strip_prefix(prefix).unwrap_or("");
    let snake = !rest.is_empty()
        && rest
            .chars()
            .all(|ch| ch.is_ascii_lowercase() || ch.is_ascii_digit() || ch == '_');
    if !snake {
        errs.push(format!("{file}: id {id} must be {prefix}<snake_case>"));
    }
}

fn bfs<'a>(start: &'a str, adj: &BTreeMap<&'a str, Vec<&'a str>>) -> BTreeSet<&'a str> {
    let mut seen = BTreeSet::from([start]);
    let mut queue = VecDeque::from([start]);
    while let Some(n) = queue.pop_front() {
        for &m in adj.get(n).map(Vec::as_slice).unwrap_or(&[]) {
            if seen.insert(m) {
                queue.push_back(m);
            }
        }
    }
    seen
}
