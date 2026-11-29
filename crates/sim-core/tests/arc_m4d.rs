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
    assert_eq!(c.bodies.len(), 32);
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
    ] {
        body(&format!("body.{id}"));
    }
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

/// WLD-075: four kinds, each with at least one mechanic; a kind with none is rejected.
#[test]
fn wld_075_taxonomy_has_four_kinds_with_mechanics() {
    let c = real();
    assert_eq!(c.kinds.len(), 4);
    assert!(c.kinds.iter().all(|k| !k.mechanics.is_empty()));
    let dir = fixture(&real_root(), "wld_075");
    edit(
        &dir,
        "core/resources/kinds.ron",
        "mechanics: [Propellant]",
        "mechanics: []",
    );
    let errs = errors(&dir);
    assert_eq!(errs.len(), 1, "{errs:#?}");
    assert!(
        errs[0].contains("res.volatiles") && errs[0].contains("mechanic"),
        "{errs:?}"
    );
}

// ── WLD-076 ─────────────────────────────────────────────────────────────────

/// WLD-076: the 66 default tags load; `oil.giant`, `metals.supergiant` and
/// `hydrocarbons.major.underwater` are exactly three errors naming kind, size class and
/// qualifier; a tag on a sea zone is rejected.
#[test]
fn wld_076_resource_tag_grammar() {
    assert_eq!(real().earth_deposits, 66);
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

/// WLD-079, the part content fixes: 66 Earth deposits and one candidate per real-body rule keep
/// the deposit count and the subject range (1 per Earth deposit, 2 per off-Earth candidate)
/// within 129 and 192. The generated-body half ("any seed") is the WS-08b generation increment.
#[test]
fn wld_079_belief_subjects_within_budget() {
    let c = real();
    assert_eq!(c.earth_deposits, 66);
    assert_eq!(c.off_earth_deposits, 27);
    assert!(c.earth_deposits + c.off_earth_deposits <= 129);
    let world = worldgen(&c, 1).unwrap();
    let r = world
        .header
        .subject_ranges
        .iter()
        .find(|r| r.owner == "resources")
        .unwrap();
    assert_eq!(r.len, 66 + 2 * 27);
    assert!(r.len <= 192);
}
