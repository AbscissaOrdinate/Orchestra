//! M4d: content loading and validation (ARC-050–053) and the WS-08b content checks (WLD-050,
//! 051, 060, 075, 076, 079). The ported WS-08a tests are in `wld_ws08a.rs`. Determinism
//! comparisons are same-platform (WS-02 §7).
use sim_core::content::space::{node_id, regime_name};
use sim_core::*;
use std::collections::BTreeSet;
use std::fs;
use std::path::{Path, PathBuf};

// ── helpers ─────────────────────────────────────────────────────────────────

fn manifest() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR"))
}
fn test_root() -> PathBuf {
    manifest().join("tests/content")
}
fn real_root() -> PathBuf {
    manifest().join("../../content")
}
/// Scenario IDs are read from the content, not written here (ARC-010 grep).
fn scenario_in(root: &Path) -> String {
    let mut files: Vec<_> = fs::read_dir(root.join("scenarios"))
        .unwrap()
        .map(|e| e.unwrap().path())
        .collect();
    files.sort();
    files[0].file_stem().unwrap().to_str().unwrap().to_string()
}
fn load(root: &Path) -> Result<Content, ContentError> {
    Content::load(root, &scenario_in(root))
}
fn real() -> Content {
    load(&real_root()).unwrap_or_else(|e| panic!("default content fails:\n{e}"))
}
fn copy_tree(src: &Path, dst: &Path) {
    fs::create_dir_all(dst).unwrap();
    for e in fs::read_dir(src).unwrap() {
        let p = e.unwrap().path();
        let to = dst.join(p.file_name().unwrap());
        if p.is_dir() {
            copy_tree(&p, &to);
        } else {
            fs::copy(&p, &to).unwrap();
        }
    }
}
/// A private copy of `src` for one test.
fn fixture(src: &Path, name: &str) -> PathBuf {
    let dst = Path::new(env!("CARGO_TARGET_TMPDIR")).join(name);
    let _ = fs::remove_dir_all(&dst);
    copy_tree(src, &dst);
    dst
}
fn edit(dir: &Path, rel: &str, from: &str, to: &str) {
    let path = dir.join(rel);
    let text = fs::read_to_string(&path).unwrap();
    assert!(text.contains(from), "{rel} lacks {from:?}");
    fs::write(&path, text.replacen(from, to, 1)).unwrap();
}
fn errors(dir: &Path) -> Vec<String> {
    load(dir).expect_err("expected errors").errors
}

// ── ARC-050 ─────────────────────────────────────────────────────────────────

/// ARC-050: a misspelled field is rejected, naming the file and the field.
#[test]
fn arc_050_misspelled_field_names_file_and_field() {
    let dir = fixture(&test_root(), "arc_050");
    edit(
        &dir,
        "maps/earth/regions.ron",
        "terrain: Plains",
        "terain: Plains",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 1, "{errs:#?}");
    assert!(
        errs[0].contains("regions.ron") && errs[0].contains("terain"),
        "{errs:?}"
    );
}

/// ARC-050: the WS-08b and WS-05 types reject unknown fields too.
#[test]
fn arc_050_every_content_kind_rejects_unknown_fields() {
    let cases = [
        (
            "maps/sol/bodies.ron",
            "composition: Rocky,",
            "composition: Rocky, bogus: 1,",
        ),
        (
            "core/resources/kinds.ron",
            "on_earth: true,",
            "on_earth: true, bogus: 1,",
        ),
        (
            "core/resources/size_classes.ron",
            "dry_fraction: 0.001,",
            "dry_fraction: 0.001, bogus: 1,",
        ),
        (
            "core/rnd/lines/dom_nuclear.ron",
            "domain: \"dom.nuclear\")",
            "domain: \"dom.nuclear\", bogus: 1)",
        ),
    ];
    for (i, (rel, from, to)) in cases.into_iter().enumerate() {
        let dir = fixture(&test_root(), &format!("arc_050_kinds_{i}"));
        edit(&dir, rel, from, to);
        let errs = errors(&dir);
        assert!(
            errs.iter()
                .any(|e| e.contains(rel.rsplit('/').next().unwrap()) && e.contains("bogus")),
            "{rel}: {errs:#?}"
        );
    }
}

// ── ARC-051 ─────────────────────────────────────────────────────────────────

/// ARC-051: a dangling reference, a duplicate ID and σ ≤ 0 are reported together, exactly.
#[test]
fn arc_051_three_independent_errors_reported_exactly() {
    let dir = fixture(&test_root(), "arc_051");
    // Dangling reference: a claim by an unknown polity.
    fs::write(
        dir.join("settings/test/claims.ron"),
        "// Test content.\n// Provenance tags: Date | DateLegacy | Orchestra\n[(\"region.vale\", \"polity.nobody\", Contested)]\n",
    )
    .unwrap();
    // Duplicate ID.
    edit(
        &dir,
        "maps/earth/regions.ron",
        "    Region(id: \"region.vale\"",
        "    Region(id: \"region.vale\", name: \"Again\", lat: 10.0, lon: 10.0, terrain: Plains, area_km2: 1),\n    Region(id: \"region.vale\"",
    );
    // σ ≤ 0.
    edit(
        &dir,
        "core/resources/size_classes.ron",
        "sigma_ln: 0.7",
        "sigma_ln: 0.0",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 3, "{errs:#?}");
    for needle in ["polity.nobody", "duplicate id region.vale", "sigma_ln"] {
        assert!(
            errs.iter().any(|e| e.contains(needle)),
            "no error for {needle}: {errs:#?}"
        );
    }
}

// ── ARC-052 ─────────────────────────────────────────────────────────────────

/// ARC-052 (SYS-007): one polity file, one ownership change and one start entry give N + 1
/// polities and a world, with no code change.
#[test]
fn arc_052_polity_added_by_data_only() {
    let before = load(&test_root()).unwrap().polities.len();
    let dir = fixture(&test_root(), "arc_052");
    let header = "// Test content.\n// Provenance tags: Date | DateLegacy | Orchestra\n";
    fs::write(
        dir.join("settings/test/polities/dune.ron"),
        format!("{header}Polity(id: \"polity.dune\", name: \"Dune Republic\", short_name: \"Dune\", adjective: \"Dune\", provenance: Orchestra, analog_role: \"test\", kind: NationState, capital: \"region.delta\", hf_candidate: false)\n"),
    )
    .unwrap();
    edit(
        &dir,
        "settings/test/ownership.ron",
        "(\"region.delta\", \"polity.birch\")",
        "(\"region.delta\", \"polity.dune\")",
    );
    edit(
        &dir,
        "settings/test/start.ron",
        "    StartState(polity: \"polity.cedar\"",
        "    StartState(polity: \"polity.dune\", government: PresidentialRepublic, economy: (size: Low, development: Low, system: Mixed), tech: (level: Low, nuclear: NoProgram), forces: (size: Low, navy: VeryLow, air: Low, posture: Minimal), stance: Neutral, stability: Low),\n    StartState(polity: \"polity.cedar\"",
    );
    let content = load(&dir).unwrap_or_else(|e| panic!("{e}"));
    assert_eq!(content.polities.len(), before + 1);
    let world = worldgen(&content, 1).unwrap();
    assert_eq!(world.polities.len(), before + 1);
    assert!(world.polities.iter().any(|p| p.content_id == "polity.dune"));
}

/// ARC-052: a map file that names a polity ID fails validation.
#[test]
fn arc_052_map_file_naming_a_polity_fails() {
    let dir = fixture(&test_root(), "arc_052_map");
    edit(
        &dir,
        "maps/earth/regions.ron",
        "// Test map regions",
        "// polity.alder owns Vale\n// Test map regions",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 1, "{errs:#?}");
    assert!(
        errs[0].contains("map file references a polity ID"),
        "{errs:?}"
    );
}

// ── ARC-053 ─────────────────────────────────────────────────────────────────

/// Copy of `src` with every list's one-line entries reversed and the files of the `lines`
/// directory renamed so that their read order reverses.
fn shuffled_copy(src: &Path, name: &str) -> PathBuf {
    let dst = Path::new(env!("CARGO_TARGET_TMPDIR")).join(name);
    let _ = fs::remove_dir_all(&dst);
    shuffle_dir(src, &dst);
    dst
}
fn shuffle_dir(src: &Path, dst: &Path) {
    fs::create_dir_all(dst).unwrap();
    let mut entries: Vec<_> = fs::read_dir(src)
        .unwrap()
        .map(|e| e.unwrap().path())
        .collect();
    entries.sort();
    let n = entries.len();
    for (i, path) in entries.iter().enumerate() {
        let name = path.file_name().unwrap().to_str().unwrap();
        if path.is_dir() {
            shuffle_dir(path, &dst.join(name));
            continue;
        }
        if name.ends_with(".bin") {
            fs::copy(path, dst.join(name)).unwrap();
            continue;
        }
        let text = fs::read_to_string(path).unwrap();
        let mut lines: Vec<&str> = text.lines().collect();
        let entry = |l: &&str| {
            l.starts_with("    ")
                && l[4..].starts_with(|c: char| c == '(' || c.is_ascii_uppercase())
        };
        let at: Vec<usize> = (0..lines.len()).filter(|&j| entry(&lines[j])).collect();
        let reversed: Vec<&str> = at.iter().rev().map(|&j| lines[j]).collect();
        for (&j, l) in at.iter().zip(reversed) {
            lines[j] = l;
        }
        let out = if src.ends_with("lines") {
            format!("{}_{name}", n - i)
        } else {
            name.to_string()
        };
        fs::write(dst.join(out), lines.join("\n") + "\n").unwrap();
    }
}

/// ARC-053: reordering files and entries changes neither the hash nor any dense index.
#[test]
fn arc_053_shuffle_keeps_hash_and_indices() {
    // The shuffle reverses one-line entries, so it applies to the test content only.
    {
        let (src, name) = (test_root(), "arc_053_test");
        let a = load(&src).unwrap();
        let dir = shuffled_copy(&src, name);
        assert_ne!(
            fs::read_to_string(dir.join("maps/earth/regions.ron")).unwrap(),
            fs::read_to_string(src.join("maps/earth/regions.ron")).unwrap(),
            "the shuffle must change file contents"
        );
        let b = load(&dir).unwrap();
        assert_eq!(a.hash, b.hash);
        assert_eq!(a.tech_ids, b.tech_ids);
        let (wa, wb) = (worldgen(&a, 5).unwrap(), worldgen(&b, 5).unwrap());
        assert_eq!(state_hash(&wa), state_hash(&wb), "dense indices and truth");
    }
}

/// The hash depends on content: changing one value changes it; comments do not.
#[test]
fn arc_053_hash_follows_content_not_comments() {
    let base = load(&test_root()).unwrap().hash;
    let dir = fixture(&test_root(), "arc_053_edit");
    edit(
        &dir,
        "core/resources/kinds.ron",
        "price_ref: 0.95",
        "price_ref: 0.96",
    );
    assert_ne!(load(&dir).unwrap().hash, base);
    let dir = fixture(&test_root(), "arc_053_comment");
    edit(
        &dir,
        "core/resources/kinds.ron",
        "// Test resource kinds",
        "// A new comment.\n// Test resource kinds",
    );
    assert_eq!(load(&dir).unwrap().hash, base);
}

// ── WLD-050 ─────────────────────────────────────────────────────────────────

/// WLD-050: the default Sol content loads; a missing parent, two hubs on Mars, a `Transit` node
/// and an override to `node.mars.medium` are exactly four errors.
#[test]
fn wld_050_sol_content_validates() {
    let c = real();
    assert_eq!(c.bodies.len(), 34);
    let dir = fixture(&real_root(), "wld_050");
    edit(
        &dir,
        "maps/sol/bodies.ron",
        "id: \"body.mercury\", name: \"Mercury\", parent: Some(\"body.sun\")",
        "id: \"body.mercury\", name: \"Mercury\", parent: Some(\"body.nowhere\")",
    );
    edit(
        &dir,
        "maps/sol/bodies.ron",
        "Node(regime: Surface, ascent_dv: Some(4.1)",
        "Node(regime: Surface, hub: true, ascent_dv: Some(4.1)",
    );
    edit(
        &dir,
        "maps/sol/bodies.ron",
        "nodes: [Node(regime: Low, alt_km: 300.0, hub: true)]),   // no surface node",
        "nodes: [Node(regime: Low, alt_km: 300.0, hub: true), Node(regime: Transit)]),   // no surface node",
    );
    edit(
        &dir,
        "maps/sol/transfers.ron",
        "\n[\n",
        "\n[\n    Edge(from: \"node.earth.low\", to: \"node.mars.medium\", dv: 1.0, months: 1, source: \"[D] test\"),\n",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 4, "{errs:#?}");
    for needle in [
        "body.nowhere",
        "body.mars: 2 hubs",
        "Transit",
        "node.mars.medium",
    ] {
        assert!(
            errs.iter().any(|e| e.contains(needle)),
            "no error for {needle}: {errs:#?}"
        );
    }
}

// ── WLD-051 ─────────────────────────────────────────────────────────────────

/// WLD-051: template values equal their cited sources (golden), the canonical minor bodies are
/// present, and every `Body` entry that carries numbers cites a source.
#[test]
fn wld_051_template_values_and_sources() {
    let c = real();
    let body = |id: &str| {
        c.bodies
            .iter()
            .find(|b| b.id == id)
            .unwrap_or_else(|| panic!("{id}"))
    };
    let a = |id: &str| body(id).orbit.as_ref().unwrap();
    assert_eq!(body("body.earth").gm, 398600.436);
    assert_eq!(a("body.mars").a.value(), 1.52371034);
    assert_eq!(a("body.mars").mean_lon.unwrap().0, -4.55343205);
    assert_eq!(body("body.moon").gm, 4902.800);
    assert_eq!(a("body.callisto").a.value(), 1_882_700.0);
    assert_eq!(a("body.ceres").inc_deg, 10.59);
    assert_eq!(body("body.pluto").radius_km, 1188.3);
    // G-1a: the canonical minor bodies.
    for id in [
        "ceres", "pallas", "juno", "vesta", "hygiea", "psyche", "eros", "pluto", "charon",
        "chiron", "chariklo",
    ] {
        body(&format!("body.{id}"));
    }
    assert_eq!(c.bodies.len(), 34);
    assert_eq!(a("body.chiron").a.value(), 13.684);
    assert_eq!(a("body.chariklo").a.value(), 15.734);
    assert_eq!(body("body.chiron").discovered, Some(1977));
    assert_eq!(body("body.chariklo").discovered, Some(1997));
    // Source tags: every Body entry cites `[TAG]` in a trailing comment on its own lines, or the
    // nearest comment-only line above it does (group headers such as "Moons of the giant
    // planets: … [JPL-SP]"), since the file header defines the tags.
    let text = fs::read_to_string(real_root().join("maps/sol/bodies.ron")).unwrap();
    let lines: Vec<&str> = text.lines().collect();
    let tagged = |s: &str| {
        s.split('[').skip(1).any(|t| {
            t.split(']').next().is_some_and(|t| {
                !t.is_empty()
                    && t.chars()
                        .all(|c| c.is_ascii_uppercase() || c.is_ascii_digit() || c == '-')
            })
        })
    };
    let starts: Vec<usize> = (0..lines.len())
        .filter(|&i| lines[i].trim_start().starts_with("Body("))
        .collect();
    assert_eq!(starts.len(), c.bodies.len());
    for (k, &s) in starts.iter().enumerate() {
        let end = starts.get(k + 1).copied().unwrap_or(lines.len());
        let own = lines[s..end]
            .iter()
            .filter_map(|l| l.split_once("//"))
            .any(|(_, c)| tagged(c));
        let above = lines[..s]
            .iter()
            .rev()
            .find(|l| l.trim_start().starts_with("//") && tagged(l));
        assert!(
            own || above.is_some(),
            "no source tag for {}",
            lines[s].trim()
        );
    }
}

// ── WLD-060 ─────────────────────────────────────────────────────────────────

/// WLD-060: one `OrbitRegime` enum; node IDs are `node.<body>.<regime>[_<label>]`; Earth's nodes
/// are exactly the six; no node has `Transit`.
#[test]
fn wld_060_regime_enum_and_node_ids() {
    let c = real();
    let earth = c.bodies.iter().find(|b| b.id == "body.earth").unwrap();
    let ids: BTreeSet<String> = earth.nodes.iter().map(|n| node_id(&earth.id, n)).collect();
    let want: BTreeSet<String> = [
        "surface",
        "low",
        "medium",
        "synchronous",
        "high",
        "lagrange_eml1",
    ]
    .iter()
    .map(|s| format!("node.earth.{s}"))
    .collect();
    assert_eq!(ids, want);
    assert!(
        c.bodies
            .iter()
            .flat_map(|b| &b.nodes)
            .all(|n| n.regime != OrbitRegime::Transit)
    );
    assert_eq!(regime_name(OrbitRegime::Synchronous), "synchronous");
    // Worldgen builds the same IDs.
    let world = worldgen(&c, 1).unwrap();
    assert!(
        world
            .sol
            .graph
            .nodes
            .iter()
            .any(|n| n.content_id == "node.earth.lagrange_eml1")
    );
    assert!(
        world
            .sol
            .graph
            .nodes
            .iter()
            .all(|n| n.regime != OrbitRegime::Transit)
    );
}

// ── WLD-075 ─────────────────────────────────────────────────────────────────

/// WLD-075 (WS-08c v0.5): six kinds, each with at least one mechanic, and three strategic tags each carried
/// by one kind. Each fixture is rejected with exactly one error: no mechanic, an unknown strategic tag, a
/// tag carried by two kinds, and a reserved `industrial` source set. The grep half is
/// `ci/arc_010_no_hardcoded_ids.sh` (kind IDs and strategic tags).
#[test]
fn wld_075_taxonomy_six_kinds_and_strategic_tags() {
    let c = real();
    assert_eq!(c.kinds.len(), 6);
    assert!(c.kinds.iter().all(|k| !k.mechanics.is_empty()));
    assert_eq!(c.strategic.len(), 3);
    let feeds = c
        .kinds
        .iter()
        .flat_map(|k| &k.mechanics)
        .filter(|m| matches!(m, sim_core::content::space::Mechanic::StrategicFeed { .. }))
        .count();
    assert_eq!(feeds, c.strategic.len());
    let tag = c.strategic[0].tag.clone();
    let cases = [
        (
            "wld_075_none",
            "core/resources/kinds.ron",
            "mechanics: [Propellant]".to_string(),
            "mechanics: []".to_string(),
            "mechanic",
        ),
        (
            "wld_075_unknown",
            "core/resources/kinds.ron",
            format!("StrategicFeed(tag: \"{tag}\")"),
            "StrategicFeed(tag: \"unobtainium\")".to_string(),
            "unknown strategic tag unobtainium",
        ),
        (
            "wld_075_twice",
            "core/resources/kinds.ron",
            "mechanics: [Propellant]".to_string(),
            format!("mechanics: [Propellant, StrategicFeed(tag: \"{tag}\")]"),
            "already carried",
        ),
        (
            "wld_075_industrial",
            "core/resources/strategic.ron",
            "industrial: None".to_string(),
            "industrial: Some(IndustrialSource(capability: \"compute\"))".to_string(),
            "reserved",
        ),
    ];
    for (name, file, from, to, needle) in cases {
        let dir = fixture(&real_root(), name);
        edit(&dir, file, &from, &to);
        let errs = errors(&dir);
        assert_eq!(errs.len(), 1, "{name}: {errs:#?}");
        assert!(errs[0].contains(needle), "{name}: {errs:?}");
    }
}

/// WLD-075, WLD-120 (WS-08c v0.5, P-08c-R2): a tag with civilian base demand sits on a kind whose
/// `gdp_demand_share` is below 1, so demand isn't counted twice.
#[test]
fn wld_075_civilian_base_demand_needs_share_below_one() {
    let c = real();
    let based: Vec<_> = c
        .strategic
        .iter()
        .filter(|f| f.units_per_gdp_base > 0.0)
        .collect();
    assert_eq!(based.len(), 1);
    let kind = c
        .kinds
        .iter()
        .find(|k| {
            k.mechanics.iter().any(|m| {
                matches!(m, sim_core::content::space::Mechanic::StrategicFeed { tag } if *tag == based[0].tag)
            })
        })
        .unwrap();
    assert!(kind.gdp_demand_share < 1.0);
    let dir = fixture(&real_root(), "wld_075_base");
    let line = format!("gdp_demand_share: {:?}", kind.gdp_demand_share);
    let path = dir.join("core/resources/kinds.ron");
    let text = fs::read_to_string(&path).unwrap();
    let at = text.find(&format!("\"{}\"", kind.id)).unwrap();
    let tail = text[at..].replacen(&line, "gdp_demand_share: 1.0", 1);
    fs::write(&path, format!("{}{tail}", &text[..at])).unwrap();
    let errs = errors(&dir);
    assert_eq!(errs.len(), 1, "{errs:#?}");
    assert!(errs[0].contains("civilian base demand"), "{errs:?}");
}

// ── WLD-078, WLD-057, WLD-091 (WS-08c v0.5) ──

/// WLD-078 (P-08c-S2): each composition rule at a real body's diameter is within 10× of that body's
/// `by_body` median. Rocky bodies are left out: their `by_body` medians are crustal deposits of a
/// planet-sized body, not a share of its volume.
#[test]
fn wld_078_composition_rules_match_real_bodies() {
    let c = real();
    let deposits = &c.body_deposits;
    let mut checked = 0;
    for (id, kind, real_rule) in &deposits.by_body {
        let body = c.bodies.iter().find(|b| &b.id == id).unwrap();
        if body.composition == sim_core::content::space::Composition::Rocky {
            continue;
        }
        for (_, _, rule) in deposits
            .by_composition
            .iter()
            .filter(|(comp, k, _)| *comp == body.composition && k == kind)
        {
            let ratio =
                rule.median * deposits.reserve_scale(2.0 * body.radius_km) / real_rule.median;
            assert!((0.1..=10.0).contains(&ratio), "{id} {kind}: {ratio}");
            checked += 1;
        }
    }
    assert!(checked >= 20, "only {checked} bodies checked");
    // Volume below the knee, linear above it.
    let knee = deposits.composition_knee_km;
    assert_eq!(deposits.reserve_scale(knee / 2.0), (knee / 2.0).powi(3));
    assert_eq!(deposits.reserve_scale(10.0 * knee), 10.0 * knee.powi(3));
}

/// WLD-078: content whose candidate bound exceeds `max_candidates` fails with one error naming both.
#[test]
fn wld_078_candidate_bound_over_the_maximum_fails_to_load() {
    let dir = fixture(&real_root(), "wld_078_bound");
    edit(
        &dir,
        "core/resources/body_deposits.ron",
        "max_candidates: 100",
        "max_candidates: 99",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 1, "{errs:#?}");
    assert!(
        errs[0].contains("bound 100 exceeds max_candidates 99"),
        "{errs:?}"
    );
}

/// WS-08c v0.5 loader checks: each bad value is its own error.
#[test]
fn wld_057_and_075_bad_detection_knee_and_base_values_fail_to_load() {
    let dir = fixture(&real_root(), "wld_v05_bad_values");
    for (file, from, to) in [
        ("surveys.ron", "gen.vulcanoid", "gen.nothing"),
        (
            "body_deposits.ron",
            "composition_knee_km: 1.5",
            "composition_knee_km: 0.0",
        ),
        (
            "strategic.ron",
            "units_per_gdp_base: 2.0e-4",
            "units_per_gdp_base: -1.0",
        ),
    ] {
        edit(&dir, &format!("core/resources/{file}"), from, to);
    }
    let errs = errors(&dir);
    for want in [
        "unknown generation class",
        "composition_knee_km",
        "gen.nothing",
    ] {
        assert!(errs.iter().any(|e| e.contains(want)), "{want}: {errs:#?}");
    }
    assert_eq!(errs.len(), 3, "{errs:#?}");
}

/// WLD-057 (P-08c-S3): with one tier-1 telescopic survey a year, each template body discovered after
/// the start is found over 10 years early in at most 1 world in 4; detection falls with distance and
/// rises with size and tier.
#[test]
fn wld_057_telescopic_detection_distance() {
    let c = real();
    let d = c.surveys.iter().find_map(|s| s.detection.as_ref()).unwrap();
    let start = 1955;
    let mut late = 0;
    for b in &c.bodies {
        let (Some(found), Some(orbit)) = (b.discovered, &b.orbit) else {
            continue;
        };
        // Charon rides on Pluto's distance; only Sun-orbiters are timed here.
        let sim_core::content::space::SemiMajor::Au(a_au) = orbit.a else {
            continue;
        };
        let surveys = found - 10 - start;
        if surveys <= 0 {
            continue;
        }
        let p = d.p_discover(1, 2.0 * b.radius_km, b.composition, None, a_au);
        let early = 1.0 - (1.0 - p).powi(surveys);
        assert!(early <= 0.25, "{}: {early}", b.id);
        late += 1;
    }
    assert!(late >= 2, "Chiron and Chariklo must be checked");
    // p = 1 − exp(−(D/D50)²), with composition, class and minimum-distance factors.
    let factor = d
        .composition
        .iter()
        .find(|(c, _)| *c == sim_core::content::space::Composition::Stony);
    let class = &d.by_class[0];
    let (r, diameter) = (1.1, 3.0);
    assert!((r - 1.0f64).abs() < d.min_delta_au);
    let d50 = d.d50_km[0] * factor.unwrap().1 * class.1 * r * d.min_delta_au
        / (d.ref_au * (d.ref_au - 1.0));
    let got = d.p_discover(
        1,
        diameter,
        sim_core::content::space::Composition::Stony,
        Some(&class.0),
        r,
    );
    assert!((got - (1.0 - (-(diameter / d50).powi(2)).exp())).abs() < 1e-12);
    let comp = sim_core::content::space::Composition::Icy;
    let p = |tier, d_km, r| d.p_discover(tier, d_km, comp, None, r);
    assert!(p(1, 50.0, 2.7) > p(1, 50.0, 5.2) && p(1, 50.0, 5.2) > p(1, 50.0, 15.0));
    assert!(p(1, 100.0, 5.2) > p(1, 50.0, 5.2) && p(2, 50.0, 5.2) > p(1, 50.0, 5.2));
}

/// WLD-091 (POAM #201): the North Sea tags wait for the later offshore capability, not the 1947 one.
#[test]
fn wld_091_north_sea_needs_the_later_offshore_capability() {
    let c = real();
    let need = |id: &str| {
        c.size_classes
            .qualifiers
            .iter()
            .find(|q| q.id == id)
            .and_then(|q| q.requires.clone())
    };
    assert_ne!(need("harsh"), need("offshore"));
    assert_eq!(need("harsh"), need("arctic"));
    let text = fs::read_to_string(real_root().join("maps/earth/resources.ron")).unwrap();
    for region in ["region.british_isles", "region.scandes"] {
        let line = text.lines().find(|l| l.contains(region)).unwrap();
        assert!(
            line.contains(".harsh.") && !line.contains(".offshore."),
            "{line}"
        );
    }
}

// ── WLD-076 ─────────────────────────────────────────────────────────────────

/// WLD-076: the 82 default tags load (WS-08c v0.3: 66 + 11 critical + 5 pgm); `oil.giant`, `metals.supergiant` and
/// `hydrocarbons.major.underwater` are exactly three errors naming kind, size class and
/// qualifier; a tag on a sea zone is rejected.
#[test]
fn wld_076_resource_tag_grammar() {
    assert_eq!(real().earth_deposits, 82);
    let dir = fixture(&real_root(), "wld_076");
    edit(
        &dir,
        "maps/earth/resources.ron",
        "(\"region.arabia_gulf\",        [\"hydrocarbons.supergiant.easy\", \"hydrocarbons.giant.offshore\"])",
        "(\"region.arabia_gulf\", [\"oil.giant\", \"metals.supergiant\", \"hydrocarbons.major.underwater\"])",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 3, "{errs:#?}");
    for needle in [
        "unknown Earth kind oil",
        "unknown size class supergiant for metals",
        "unknown qualifier underwater",
    ] {
        assert!(
            errs.iter().any(|e| e.contains(needle)),
            "no error for {needle}: {errs:#?}"
        );
    }
    let dir = fixture(&real_root(), "wld_076_sea");
    let sea = real()
        .regions
        .iter()
        .find(|r| r.terrain.is_sea())
        .unwrap()
        .id
        .clone();
    edit(
        &dir,
        "maps/earth/resources.ron",
        "\n[\n",
        &format!("\n[\n    (\"{sea}\", [\"metals.major\"]),\n"),
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 1, "{errs:#?}");
    assert!(
        errs[0].contains(&sea) && errs[0].contains("not a land region"),
        "{errs:?}"
    );
}

// ── WLD-079 ─────────────────────────────────────────────────────────────────

/// WLD-079, the part content fixes (WS-08c v0.3): 82 Earth deposits and one candidate per real-body rule
/// (30) keep the deposit count and the subject range (1 per Earth deposit, 2 per off-Earth candidate)
/// within 152 and 222. The generated-body half ("any seed") is the WS-08b generation increment.
#[test]
fn wld_079_belief_subjects_within_budget() {
    let c = real();
    assert_eq!(c.earth_deposits, 82);
    assert_eq!(c.off_earth_deposits, 32);
    assert!(c.earth_deposits + c.off_earth_deposits <= 182);
    let world = worldgen(&c, 1).unwrap();
    let r = world
        .header
        .subject_ranges
        .iter()
        .find(|r| r.owner == "wld.deposits")
        .unwrap();
    assert_eq!(r.len, 82 + 2 * 32);
    assert!(r.len <= 282);
}

// ── ARC-034 / ARC-035 (WorldgenRng and the tag registry) ────────────────────

use rand::Rng;
use sim_core::subsystems;
use std::panic::{AssertUnwindSafe, catch_unwind};

fn panics(f: impl FnOnce()) -> bool {
    catch_unwind(AssertUnwindSafe(f)).is_err()
}

/// ARC-034: truth for the same polity ID at equal purpose differs between subsystems (tags
/// differ), and depends on nothing else: the same key gives the same draw in any order.
#[test]
fn arc_034_equal_ids_in_different_subsystems_differ() {
    let draw = |tag: &str, id: &str, purpose: u32| {
        WorldgenRng::new(42)
            .stream(WorldgenKey { tag, id, purpose })
            .next_u64()
    };
    assert_ne!(
        draw("eco", "polity.alder", 0),
        draw("gov", "polity.alder", 0)
    );
    assert_ne!(
        draw("eco", "polity.alder", 0),
        draw("eco", "polity.alder", 1)
    );
    assert_ne!(
        draw("eco", "polity.alder", 0),
        draw("eco", "polity.birch", 0)
    );
    assert_ne!(
        draw("eco", "polity.alder", 0),
        WorldgenRng::new(43)
            .stream(WorldgenKey {
                tag: "eco",
                id: "polity.alder",
                purpose: 0
            })
            .next_u64()
    );
    // Draw order never matters: one stream per key, nothing shared.
    let mut w = WorldgenRng::new(42);
    let (a, b) = (
        w.stream(WorldgenKey {
            tag: "eco",
            id: "polity.alder",
            purpose: 0,
        })
        .next_u64(),
        w.stream(WorldgenKey {
            tag: "gov",
            id: "polity.alder",
            purpose: 0,
        })
        .next_u64(),
    );
    assert_eq!(
        (a, b),
        (
            draw("eco", "polity.alder", 0),
            draw("gov", "polity.alder", 0)
        )
    );
}

/// ARC-035(a): `TAGS` has no duplicate tag and names an owner for each.
#[test]
fn arc_035a_tags_unique() {
    let tags: BTreeSet<&str> = TAGS.iter().map(|(t, _)| *t).collect();
    assert_eq!(tags.len(), TAGS.len());
    assert!(TAGS.iter().all(|(_, owner)| owner.starts_with("WS-")));
    assert!(
        ["eco", "gov", "rnd", "dip", "cbt", "wld", "spc", "frc"]
            .iter()
            .all(|t| tags.contains(t))
    );
}

/// ARC-035(b): an unregistered tag panics in a debug build, for both factories.
#[test]
fn arc_035b_unregistered_tag_panics() {
    if !cfg!(debug_assertions) {
        return; // the registry check is a debug/test-build assertion (§3.4)
    }
    assert!(panics(|| {
        RngFactory::new(1, Tick(0)).stream(StreamKey {
            tag: "nope",
            entity: 0,
            purpose: 0,
        });
    }));
    assert!(panics(|| {
        WorldgenRng::new(1).stream(WorldgenKey {
            tag: "nope",
            id: "x",
            purpose: 0,
        });
    }));
    // Registered tags are fine.
    RngFactory::new(1, Tick(0)).stream(StreamKey {
        tag: "cbt",
        entity: 0,
        purpose: 0,
    });
    WorldgenRng::new(1).stream(WorldgenKey {
        tag: "wld",
        id: "x",
        purpose: 0,
    });
}

/// ARC-035(c): the same worldgen key twice from one `WorldgenRng` panics; a fresh one does not.
#[test]
fn arc_035c_duplicate_worldgen_key_panics() {
    let key = WorldgenKey {
        tag: "wld",
        id: "deposit.vale.metals.major",
        purpose: 0,
    };
    let mut w = WorldgenRng::new(9);
    w.stream(key);
    w.stream(WorldgenKey { purpose: 1, ..key });
    w.stream(WorldgenKey { tag: "spc", ..key });
    assert!(panics(|| {
        w.stream(key);
    }));
    WorldgenRng::new(9).stream(key);
}

/// ARC-035(d): a full worldgen of the test setting (and the default one) completes without
/// either panic.
#[test]
fn arc_035d_full_worldgen_has_no_duplicate_or_unregistered_draw() {
    for root in [test_root(), real_root()] {
        let c = load(&root).unwrap();
        // Worldgen draws 3 "rnd" streams per tech; a repeated or unregistered key would panic.
        let world = worldgen(&c, 3).unwrap();
        assert_eq!(world.truth().tech.len(), c.tech_ids.len());
    }
    assert_eq!(
        load(&test_root()).unwrap().tech_ids.len(),
        5,
        "the check must draw something"
    );
}

// ── ARC-025 (I1 post-observation hooks) ─────────────────────────────────────

fn stub_world() -> World {
    worldgen(&load(&test_root()).unwrap(), 42).unwrap()
}
fn range_start(w: &World, name: &str) -> u32 {
    w.header
        .subject_ranges
        .iter()
        .find(|r| r.owner == name)
        .unwrap()
        .start
}
fn polity_id(w: &World, content_id: &str) -> PolityId {
    w.polities
        .iter()
        .find(|p| p.content_id == content_id)
        .unwrap()
        .id
}
fn observation(polity: PolityId, subject: SubjectIdx) -> Observation {
    Observation {
        polity,
        subject,
        value: 5.0,
        noise_sigma: 0.1,
        source: "arc_025".into(),
    }
}

/// ARC-025: a `rnd.repeatable` subject is observed and its line advances a level in the same
/// tick; after I1 it equals the next level's prior, not the observed posterior.
#[test]
fn arc_025_hook_rebinds_to_next_level_prior() {
    let next_prior = Belief::normal(Scale::Linear, 2.0, 3.0);
    let run = |advance: bool| {
        let mut world = stub_world();
        let alder = polity_id(&world, "polity.alder");
        let subject = SubjectIdx(range_start(&world, "rnd.repeatable"));
        world.stub.knobs.observe = Some(observation(alder, subject));
        if advance {
            world.stub.knobs.advance = Some((Tick(0), alder, subject, next_prior));
        }
        step(&mut world, &[]);
        *world.beliefs()[alder.index()]
            .get(subject)
            .expect("held and known")
    };
    // The same observation without an advance moves the belief toward 5.
    let posterior = run(false);
    assert!(posterior.mean() > 4.0, "{}", posterior.mean());
    let rebound = run(true);
    assert!((rebound.mean() - next_prior.mean()).abs() <= 1e-12);
    assert!((rebound.sigma() - next_prior.sigma()).abs() <= 1e-12);
}

/// ARC-025: a hook that writes a subject outside its own range panics in a debug build.
#[test]
fn arc_025_hook_outside_its_range_panics() {
    let mut world = stub_world();
    let alder = polity_id(&world, "polity.alder");
    world.stub.knobs.rogue = Some((alder, SubjectIdx(range_start(&world, "eco.structural"))));
    let err = catch_unwind(AssertUnwindSafe(|| step(&mut world, &[]))).unwrap_err();
    let msg = err.downcast_ref::<String>().unwrap();
    assert!(msg.contains("outside its own ranges"), "{msg}");
}

// ── ARC-026 (control) ───────────────────────────────────────────────────────

fn state_hash_without_events(w: &World) -> Hash {
    let mut w = w.clone();
    w.events.clear();
    state_hash(&w)
}

/// ARC-026: a stub engagement record carrying one `ControlChange` sets `control[r]` after R6b of
/// the same tick and emits exactly one `RegionControlChanged` naming the engagement.
#[test]
fn arc_026_control_change_same_tick() {
    let mut world = stub_world();
    let (alder, birch) = (
        polity_id(&world, "polity.alder"),
        polity_id(&world, "polity.birch"),
    );
    let region = RegionId(3);
    assert_eq!(world.control.controller[3], None);
    world.stub.knobs.control = Some((
        Tick(0),
        ControlChange {
            region,
            from: alder,
            to: birch,
        },
    ));
    step(&mut world, &[]);
    assert_eq!(world.control.controller[3], Some(birch));
    assert_eq!(
        world
            .control
            .controller
            .iter()
            .filter(|c| c.is_some())
            .count(),
        1
    );
    let changed: Vec<_> = world
        .events
        .iter()
        .filter(|e| matches!(e.kind, EventKind::RegionControlChanged { .. }))
        .collect();
    assert_eq!(changed.len(), 1);
    assert_eq!(
        changed[0].kind,
        EventKind::RegionControlChanged {
            region,
            from: alder,
            to: birch,
            engagement: world.engagements[0].id
        }
    );
    // The change persists, and no further event fires on later ticks.
    step(&mut world, &[]);
    assert_eq!(world.control.controller[3], Some(birch));
    assert!(
        world
            .events
            .iter()
            .all(|e| !matches!(e.kind, EventKind::RegionControlChanged { .. }))
    );
}

/// ARC-026: swapping the R6b call order changes event order only, not any state hash. A unit kill
/// in the same tick gives `control` another event to be ordered against.
#[test]
fn arc_026_r6b_call_order_changes_events_only() {
    let build = |swap: bool| {
        let mut world = stub_world();
        let (alder, birch) = (
            polity_id(&world, "polity.alder"),
            polity_id(&world, "polity.birch"),
        );
        world.force[alder.index()].units = vec![subsystems::StubUnit {
            id: UnitId(7),
            strength: Lazy::init(Breakdown::sum(vec![Term {
                label: "start".into(),
                value: 0.5,
                link: None,
            }])),
        }];
        world.stub.knobs.kill = Some((Tick(0), alder, UnitId(7)));
        world.stub.knobs.control = Some((
            Tick(0),
            ControlChange {
                region: RegionId(2),
                from: alder,
                to: birch,
            },
        ));
        world.stub.knobs.swap_r6b = swap;
        step(&mut world, &[]);
        world
    };
    let (plain, swapped) = (build(false), build(true));
    assert_eq!(
        state_hash_without_events(&plain),
        state_hash_without_events(&swapped)
    );
    let kinds = |w: &World| -> Vec<&'static str> {
        w.events
            .iter()
            .filter_map(|e| match e.kind {
                EventKind::UnitRemoved { .. } => Some("removed"),
                EventKind::RegionControlChanged { .. } => Some("control"),
                _ => None,
            })
            .collect()
    };
    assert_eq!(kinds(&plain), ["removed", "control"]);
    assert_eq!(kinds(&swapped), ["control", "removed"]);
}

// ── WLD-005 (player choice and tiers) ───────────────────────────────────────

/// WLD-005: for three player choices (one in `default_high`, two not) the tick-0 tiers follow the
/// rule: the player and every `default_high` polity are High, the rest Macro, at most 6 High.
#[test]
fn wld_005_player_choice_sets_tick0_tiers() {
    let c = real();
    let high: BTreeSet<&str> = c.setting.default_high.iter().map(String::as_str).collect();
    let outside: Vec<&str> = c
        .polities
        .iter()
        .map(|p| p.id.as_str())
        .filter(|id| !high.contains(id))
        .take(2)
        .collect();
    let inside = *high.iter().next().unwrap();
    for choice in [inside, outside[0], outside[1]] {
        let player = c.polity_id(choice).unwrap();
        let world = worldgen_for(&c, 7, Some(player)).unwrap();
        assert_eq!(world.header.player, Some(player));
        let got: BTreeSet<&str> = world
            .polities
            .iter()
            .filter(|p| p.tier == Tier::High)
            .map(|p| p.content_id.as_str())
            .collect();
        let want: BTreeSet<&str> = high.iter().copied().chain([choice]).collect();
        assert_eq!(got, want, "player {choice}");
        assert!(got.len() <= 6);
        // The AI High set is default_high minus the player.
        assert_eq!(
            got.difference(&[choice].into()).count(),
            high.len() - usize::from(high.contains(choice))
        );
    }
    // No player: exactly the default set.
    let world = worldgen(&c, 7).unwrap();
    assert_eq!(world.header.player, None);
    assert_eq!(
        world
            .polities
            .iter()
            .filter(|p| p.tier == Tier::High)
            .count(),
        high.len()
    );
    assert!(worldgen_for(&c, 7, Some(PolityId(9999))).is_err());
}

/// The player choice is in the state hash, and a replay rebuilds the start world from it: with
/// the player, `Save::start_world` replays to a match; the no-player world diverges.
#[test]
fn wld_005_replay_rebuilds_tiers_from_the_saved_player() {
    let c = load(&test_root()).unwrap();
    let player = c.polity_id("polity.cedar").unwrap(); // Macro by default
    let start = worldgen_for(&c, 3, Some(player)).unwrap();
    assert_ne!(state_hash(&start), state_hash(&worldgen(&c, 3).unwrap()));
    let mut hist = History::new(start, HistoryConfig::default())
        .unwrap()
        .with_checkpoints(6);
    for _ in 0..24 {
        hist.step(&[]).unwrap();
    }
    let world = hist.current();
    let save = hist.save();
    assert_eq!(world.polities[player.index()].tier, Tier::High);
    assert_eq!(replay(save.start_world(&c).unwrap(), &save), Replay::Match);
    assert!(matches!(
        replay(worldgen(&c, 3).unwrap(), &save),
        Replay::Diverged { .. }
    ));
}
