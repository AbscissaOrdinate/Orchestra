//! Content loading and validation (WS-02 §3.6, ARC-050–053). Load order: scenario → map →
//! setting → core (Sol and resources, space, R&D lines). Each kind is a Rust type that rejects
//! unknown fields; every error is collected before failing; entities get dense indices after
//! sorting by string ID; the content hash is taken over the canonical parsed form.
pub mod rnd;
pub mod setting;
pub mod space;
mod validate;

pub use setting::*;
pub use space::{Body, GenRules, ResourceKind, SizeClasses, Survey, TransferDef};
pub use validate::{contains_word, earth_deposits, haversine_km, validate};

use serde::Serialize;
use serde::de::DeserializeOwned;
use std::fmt;
use std::fs;
use std::path::{Path, PathBuf};

/// Every validation error found in one pass (ARC-051), each naming its file and ID.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ContentError {
    pub errors: Vec<String>,
}

impl ContentError {
    pub(crate) fn one(message: String) -> Self {
        Self {
            errors: vec![message],
        }
    }
}

impl fmt::Display for ContentError {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        f.write_str(&self.errors.join("\n"))
    }
}

/// Loaded and validated content. Every collection is in canonical order (sorted by ID or key
/// tuple; order-significant vectors such as a region's resource tags keep file order), so file
/// and entry order never reach worldgen or the hash (ARC-053).
#[derive(Debug, Clone)]
pub struct Content {
    pub scenario: Scenario,
    // map
    pub regions: Vec<Region>,
    pub edges: Vec<Edge>,
    /// `[(region, [tag])]` from `maps/<map>/resources.ron`; empty if absent.
    pub resources: Vec<(String, Vec<String>)>,
    // setting
    pub setting: Setting,
    pub polities: Vec<Polity>,
    pub ownership: Vec<(String, String)>,
    pub status: Vec<(String, RegionStatus)>,
    pub claims: Vec<(String, String, ClaimKind)>,
    pub subjects: Vec<(String, String, SubjectKind)>,
    pub alliances: Vec<Alliance>,
    pub start: Vec<StartState>,
    pub region_names: Vec<(String, String, Provenance)>,
    /// Start development per deposit (WLD-017); empty if the file is absent.
    pub deposit_start: Vec<(String, f64)>,
    /// IDs of polity files that failed to parse (no cascading errors, ARC-051).
    pub unparsed_polities: Vec<String>,
    /// False if `setting.ron` failed to parse; setting-dependent checks are then skipped.
    pub setting_parsed: bool,
    // Sol and resources (WS-08b)
    pub bodies: Vec<Body>,
    pub transfers: Vec<TransferDef>,
    pub gen_rules: Option<GenRules>,
    pub kinds: Vec<ResourceKind>,
    pub size_classes: SizeClasses,
    pub body_deposits: space::BodyDeposits,
    pub surveys: Vec<Survey>,
    pub facilities: Vec<space::FacilityTemplate>,
    pub reach: Vec<space::ReachRule>,
    pub space_params: Option<space::SpaceParams>,
    /// `core/resources/strategic.ron` (WS-08c v0.3).
    pub strategic: Vec<space::StrategicFeed>,
    /// `core/resources/params.ron` (WS-08c v0.3).
    pub resource_params: Option<space::ResourceParams>,
    // WS-05 lines
    pub lines: Vec<rnd::LineEntry>,
    // derived once at load
    /// Dense tech IDs, sorted: singletons and `<line>.g<k>` generations (3 belief subjects each).
    pub tech_ids: Vec<String>,
    /// Repeatable line IDs, sorted (1 belief subject each).
    pub repeatable_ids: Vec<String>,
    /// One deposit per Earth resource tag (WS-08b G-8).
    pub earth_deposits: usize,
    /// One candidate per `body_deposits.ron` rule whose body is in the map (WS-08b G-8).
    pub off_earth_deposits: usize,
    /// blake3 of the canonical parsed content (§3.6, ARC-053).
    pub hash: [u8; 32],
}

impl Content {
    /// The dense `PolityId` of a polity: its index among the polities sorted by ID.
    pub fn polity_id(&self, content_id: &str) -> Option<crate::ids::PolityId> {
        let i = self.polities.iter().position(|p| p.id == content_id)?;
        Some(crate::ids::PolityId(i as u16))
    }

    /// AI high-fidelity polities at start (WS-08a D13): the scenario's `AiHigh` override if it has
    /// one, else `Setting.ai_high`, else `MAX_AI_HIGH` (ARC-056).
    pub fn ai_high(&self) -> u8 {
        let mut over = self.scenario.overrides.iter().map(|Override::AiHigh(n)| *n);
        over.next().or(self.setting.ai_high).unwrap_or(MAX_AI_HIGH)
    }

    /// Load and validate a scenario. On failure returns every error found (ARC-051).
    pub fn load(root: &Path, scenario_id: &str) -> Result<Self, ContentError> {
        let mut errs = Vec::new();
        let scenario_path = root.join(format!("scenarios/{scenario_id}.ron"));
        let Some(scenario) = parse::<Scenario>(&scenario_path, &mut errs) else {
            return Err(ContentError { errors: errs });
        };
        let map_dir = root.join("maps").join(&scenario.map);
        let set_dir = root.join("settings").join(&scenario.setting);
        let sol_dir = root.join("maps/sol");
        let res_dir = root.join("core/resources");
        let space_dir = root.join("core/space");

        let regions = parse(&map_dir.join("regions.ron"), &mut errs).unwrap_or_default();
        let edges = parse(&map_dir.join("edges.ron"), &mut errs).unwrap_or_default();
        let setting: Option<Setting> = parse(&set_dir.join("setting.ron"), &mut errs);
        let mut polities = Vec::new();
        let mut name_errs = Vec::new();
        let mut unparsed_polities = Vec::new();
        for path in ron_files(&set_dir.join("polities"), &mut errs) {
            let stem = path.file_stem().and_then(|s| s.to_str()).unwrap_or("");
            let Some(p) = parse::<Polity>(&path, &mut errs) else {
                unparsed_polities.push(format!("polity.{stem}"));
                continue;
            };
            if p.id != format!("polity.{stem}") {
                name_errs.push(format!(
                    "{}: id {} does not match file name",
                    path.display(),
                    p.id
                ));
            }
            polities.push(p);
        }
        let setting_parsed = setting.is_some();
        let mut lines = Vec::new();
        for path in ron_files_quiet(&root.join("core/rnd/lines")) {
            lines.extend(parse::<Vec<rnd::LineEntry>>(&path, &mut errs).unwrap_or_default());
        }
        let mut c = Content {
            scenario,
            regions,
            edges,
            resources: parse_optional(&map_dir.join("resources.ron"), &mut errs),
            setting: setting.unwrap_or(Setting {
                id: String::new(),
                name: String::new(),
                version: String::new(),
                map: String::new(),
                disclaimer: String::new(),
                default_high: vec![],
                ai_high: None,
            }),
            polities,
            ownership: parse(&set_dir.join("ownership.ron"), &mut errs).unwrap_or_default(),
            status: parse_optional(&set_dir.join("status.ron"), &mut errs),
            claims: parse_optional(&set_dir.join("claims.ron"), &mut errs),
            subjects: parse_optional(&set_dir.join("subjects.ron"), &mut errs),
            alliances: parse_optional(&set_dir.join("alliances.ron"), &mut errs),
            start: parse(&set_dir.join("start.ron"), &mut errs).unwrap_or_default(),
            region_names: parse_optional(&set_dir.join("region_names.ron"), &mut errs),
            deposit_start: parse_optional(&set_dir.join("deposit_start.ron"), &mut errs),
            unparsed_polities,
            setting_parsed,
            bodies: parse(&sol_dir.join("bodies.ron"), &mut errs).unwrap_or_default(),
            transfers: parse_optional(&sol_dir.join("transfers.ron"), &mut errs),
            gen_rules: parse_some(&sol_dir.join("gen_rules.ron"), &mut errs),
            kinds: parse_optional(&res_dir.join("kinds.ron"), &mut errs),
            size_classes: parse_optional(&res_dir.join("size_classes.ron"), &mut errs),
            body_deposits: parse_optional(&res_dir.join("body_deposits.ron"), &mut errs),
            surveys: parse_optional(&res_dir.join("surveys.ron"), &mut errs),
            facilities: parse_optional(&space_dir.join("facilities.ron"), &mut errs),
            reach: parse_optional(&space_dir.join("reach.ron"), &mut errs),
            space_params: parse_some(&space_dir.join("params.ron"), &mut errs),
            strategic: parse_optional(&res_dir.join("strategic.ron"), &mut errs),
            resource_params: parse_some(&res_dir.join("params.ron"), &mut errs),
            lines,
            tech_ids: Vec::new(),
            repeatable_ids: Vec::new(),
            earth_deposits: 0,
            off_earth_deposits: 0,
            hash: [0; 32],
        };
        // A file that failed to parse leaves its collection empty, so every reference check
        // would cascade. Report the parse errors alone until they are fixed (ARC-051).
        let parsed_ok = errs.is_empty();
        errs.append(&mut name_errs);
        let disclaimer = setting_parsed.then(|| c.setting.disclaimer.clone());
        validate::check_text(
            &map_dir,
            &set_dir,
            &scenario_path,
            disclaimer.as_deref(),
            &mut errs,
        );
        if parsed_ok {
            validate(&c, &mut errs);
            c.validate_space(&mut errs);
        }
        if !errs.is_empty() {
            return Err(ContentError { errors: errs });
        }
        c.canonicalize();
        Ok(c)
    }

    /// WS-08b, WS-05 and cross-file checks (WLD-050, 075, 076; RND IDs unique).
    fn validate_space(&self, errs: &mut Vec<String>) {
        space::validate_sol(
            &space::SolFiles {
                bodies: &self.bodies,
                transfers: &self.transfers,
                gen_rules: self.gen_rules.as_ref(),
            },
            errs,
        );
        let is_land = |r: &str| {
            self.regions
                .iter()
                .any(|x| x.id == r && !x.terrain.is_sea())
        };
        let earth: Vec<(String, bool, Vec<String>)> = self
            .resources
            .iter()
            .map(|(r, tags)| (r.clone(), is_land(r), tags.clone()))
            .collect();
        space::validate_resources(
            &space::ResourceFiles {
                kinds: &self.kinds,
                sizes: &self.size_classes,
                body_deposits: &self.body_deposits,
                surveys: &self.surveys,
                facilities: &self.facilities,
                reach: &self.reach,
                params: self.space_params.as_ref(),
                bodies: &self.bodies,
                earth: &earth,
                strategic: &self.strategic,
                gen_rules: self.gen_rules.as_ref(),
            },
            errs,
        );
        let mut seen = std::collections::BTreeSet::new();
        for l in &self.lines {
            if !seen.insert(l.id()) {
                errs.push(format!("core/rnd/lines: duplicate id {}", l.id()));
            }
        }
    }

    /// Sorts every ID- or key-keyed collection, derives the dense IDs and counts, and takes the
    /// hash. Runs once after validation.
    fn canonicalize(&mut self) {
        self.regions.sort_by(|a, b| a.id.cmp(&b.id));
        self.edges.sort_by(|a, b| (&a.0, &a.1).cmp(&(&b.0, &b.1)));
        self.resources.sort_by(|a, b| a.0.cmp(&b.0));
        self.polities.sort_by(|a, b| a.id.cmp(&b.id));
        self.ownership.sort();
        self.status.sort_by(|a, b| a.0.cmp(&b.0));
        self.claims.sort_by(|a, b| (&a.0, &a.1).cmp(&(&b.0, &b.1)));
        self.subjects
            .sort_by(|a, b| (&a.0, &a.1).cmp(&(&b.0, &b.1)));
        self.alliances.sort_by(|a, b| a.id.cmp(&b.id));
        self.start.sort_by(|a, b| a.polity.cmp(&b.polity));
        self.region_names.sort_by(|a, b| a.0.cmp(&b.0));
        self.deposit_start.sort_by(|a, b| a.0.cmp(&b.0));
        self.bodies.sort_by(|a, b| a.id.cmp(&b.id));
        self.transfers
            .sort_by(|a, b| (&a.from, &a.to).cmp(&(&b.from, &b.to)));
        if let Some(g) = &mut self.gen_rules {
            g.classes.sort_by(|a, b| a.id.cmp(&b.id));
            g.densities_g_cm3.sort_by_key(|d| d.0);
        }
        self.kinds.sort_by(|a, b| a.id.cmp(&b.id));
        let s = &mut self.size_classes;
        s.classes
            .sort_by(|a, b| (&a.kind, &a.id).cmp(&(&b.kind, &b.id)));
        s.qualifiers.sort_by(|a, b| a.id.cmp(&b.id));
        s.knowledge.sort_by(|a, b| a.0.cmp(&b.0));
        let d = &mut self.body_deposits;
        d.by_body.sort_by(|a, b| (&a.0, &a.1).cmp(&(&b.0, &b.1)));
        d.by_composition
            .sort_by(|a, b| (a.0, &a.1).cmp(&(b.0, &b.1)));
        self.surveys.sort_by(|a, b| a.id.cmp(&b.id));
        self.facilities.sort_by(|a, b| a.id.cmp(&b.id));
        self.reach
            .sort_by(|a, b| a.munition_class.cmp(&b.munition_class));
        if let Some(p) = &mut self.space_params {
            p.debris.by_regime.sort_by_key(|r| r.regime);
        }
        self.strategic.sort_by(|a, b| a.tag.cmp(&b.tag));
        self.lines.sort_by(|a, b| a.id().cmp(b.id()));

        self.tech_ids = self.lines.iter().flat_map(tech_ids_of).collect();
        self.tech_ids.sort();
        self.repeatable_ids = self
            .lines
            .iter()
            .filter(|l| l.is_repeatable())
            .map(|l| l.id().to_string())
            .collect();
        self.earth_deposits = self.resources.iter().map(|(_, tags)| tags.len()).sum();
        self.off_earth_deposits = self
            .body_deposits
            .by_body
            .iter()
            .filter(|(body, _, _)| self.bodies.iter().any(|b| &b.id == body))
            .count();
        self.hash = self.canonical_hash();
    }

    /// blake3 over postcard of the canonical parsed content, under a domain-separation context.
    fn canonical_hash(&self) -> [u8; 32] {
        // Exhaustive on purpose: a new `Content` field must be hashed or listed as derived here.
        let Content {
            scenario,
            regions,
            edges,
            resources,
            setting,
            polities,
            ownership,
            status,
            claims,
            subjects,
            alliances,
            start,
            region_names,
            deposit_start,
            unparsed_polities: _,
            setting_parsed: _,
            bodies,
            transfers,
            gen_rules,
            kinds,
            size_classes,
            body_deposits,
            surveys,
            facilities,
            reach,
            space_params,
            strategic,
            resource_params,
            lines,
            tech_ids: _,
            repeatable_ids: _,
            earth_deposits: _,
            off_earth_deposits: _,
            hash: _,
        } = self;
        let mut h = blake3::Hasher::new_derive_key("orchestra content v1");
        fn put(h: &mut blake3::Hasher, v: &impl Serialize) {
            h.update(&postcard::to_stdvec(v).expect("content serializes"));
        }
        put(&mut h, scenario);
        put(&mut h, regions);
        put(&mut h, edges);
        put(&mut h, resources);
        put(&mut h, setting);
        put(&mut h, polities);
        put(&mut h, ownership);
        put(&mut h, status);
        put(&mut h, claims);
        put(&mut h, subjects);
        put(&mut h, alliances);
        put(&mut h, start);
        put(&mut h, region_names);
        put(&mut h, deposit_start);
        put(&mut h, bodies);
        put(&mut h, transfers);
        put(&mut h, gen_rules);
        put(&mut h, kinds);
        put(&mut h, size_classes);
        put(&mut h, body_deposits);
        put(&mut h, surveys);
        put(&mut h, facilities);
        put(&mut h, reach);
        put(&mut h, space_params);
        put(&mut h, strategic);
        put(&mut h, resource_params);
        put(&mut h, lines);
        *h.finalize().as_bytes()
    }
}

/// A `Tech` is one tech; a non-repeatable `TechLine` is one tech per generation (`<id>.g<k>`).
fn tech_ids_of(l: &rnd::LineEntry) -> Vec<String> {
    match l {
        rnd::LineEntry::Tech { id, .. } => vec![id.clone()],
        rnd::LineEntry::TechLine {
            id,
            kind: rnd::LineKind::Generations,
            generations,
            ..
        } => (1..=generations.unwrap_or(1))
            .map(|k| format!("{id}.g{k}"))
            .collect(),
        _ => Vec::new(),
    }
}

// ───────────────────────────── file helpers ─────────────────────────────

fn parse<T: DeserializeOwned>(path: &Path, errs: &mut Vec<String>) -> Option<T> {
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => {
            errs.push(format!("{}: {e}", path.display()));
            return None;
        }
    };
    ron::from_str(&text)
        .map_err(|e| errs.push(format!("{}: {e}", path.display())))
        .ok()
}

/// A file that may be absent; absence is not an error.
fn parse_optional<T: DeserializeOwned + Default>(path: &Path, errs: &mut Vec<String>) -> T {
    parse_some(path, errs).unwrap_or_default()
}

fn parse_some<T: DeserializeOwned>(path: &Path, errs: &mut Vec<String>) -> Option<T> {
    path.exists().then(|| parse(path, errs)).flatten()
}

fn ron_files(dir: &Path, errs: &mut Vec<String>) -> Vec<PathBuf> {
    match fs::read_dir(dir) {
        Ok(rd) => sorted_ron(rd),
        Err(e) => {
            errs.push(format!("{}: {e}", dir.display()));
            vec![]
        }
    }
}

/// Absent directory → empty.
fn ron_files_quiet(dir: &Path) -> Vec<PathBuf> {
    fs::read_dir(dir).map(sorted_ron).unwrap_or_default()
}

fn sorted_ron(rd: fs::ReadDir) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = rd
        .filter_map(|e| e.ok().map(|e| e.path()))
        .filter(|p| p.extension().is_some_and(|x| x == "ron"))
        .collect();
    v.sort();
    v
}

pub fn files_recursive(dir: &Path) -> Vec<PathBuf> {
    let mut out = Vec::new();
    let mut stack = vec![dir.to_path_buf()];
    while let Some(d) = stack.pop() {
        let Ok(rd) = fs::read_dir(&d) else { continue };
        for e in rd.flatten() {
            let p = e.path();
            if p.is_dir() {
                stack.push(p)
            } else {
                out.push(p)
            }
        }
    }
    out.sort();
    out
}
