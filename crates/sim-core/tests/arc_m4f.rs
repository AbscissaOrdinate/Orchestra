//! M4f: ARC-056 (AiHigh override), ARC-080–083 (tiers, aggregates, conservation, force-only
//! promotion) and POAM #37 (`new_world_hash`), on the stub subsystems (WS-02 §7).
use sim_core::subsystems::ForceBlock;
use sim_core::subsystems::tier::{self, DOMAINS, StubMacro, Tiered};
use sim_core::*;
use std::path::{Path, PathBuf};

fn content_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).join("tests/content")
}

/// The one scenario in the test content, read from disk, not written here (ARC-010 grep).
fn scenario_id() -> String {
    let dir = content_root().join("scenarios");
    let mut ids: Vec<String> = std::fs::read_dir(dir)
        .unwrap()
        .map(|e| {
            e.unwrap()
                .path()
                .file_stem()
                .unwrap()
                .to_str()
                .unwrap()
                .to_owned()
        })
        .collect();
    ids.sort();
    ids.remove(0)
}

fn start(seed: u64) -> World {
    let content = Content::load(&content_root(), &scenario_id()).unwrap();
    worldgen(&content, seed).unwrap()
}

fn macro_polity(world: &World) -> PolityId {
    world
        .polities
        .iter()
        .find(|p| p.tier == Tier::Macro)
        .expect("a macro polity")
        .id
}

fn within(a: f64, b: f64) -> bool {
    (a - b).abs() <= tier::TOLERANCE * a.abs().max(b.abs())
}

const POTENTIAL: [f64; 5] = [100.0, 50.0, 30.0, 0.0, 10.0];

fn set_macro(world: &mut World, p: PolityId, orbital: f64) {
    let m = StubMacro {
        power: POTENTIAL,
        orbital,
    };
    tier::store_macro(&mut world.polities[p.index()].agg, &m);
}

fn bytes<T: serde::Serialize>(x: &T) -> Vec<u8> {
    postcard::to_stdvec(x).unwrap()
}

// ── ARC-080 ─────────────────────────────────────────────────────────────────

/// ARC-080: after every tick every alive polity, High or Macro, has finite `Tracked` aggregates,
/// and the stub's growth carries a breakdown.
#[test]
fn arc_080_every_alive_polity_has_finite_tracked_aggregates() {
    let mut world = start(3);
    assert!(world.polities.iter().any(|p| p.tier == Tier::High));
    assert!(world.polities.iter().any(|p| p.tier == Tier::Macro));
    for _ in 0..6 {
        step(&mut world, &[]);
        for p in world.polities.iter().filter(|p| p.alive) {
            let a = &p.agg;
            for var in [&a.gdp, &a.population, &a.military_power, &a.orbital_assets] {
                assert!(
                    var.get().is_finite(),
                    "polity {} tick {}",
                    p.id.0,
                    world.header.tick.0
                );
            }
            assert!(
                !a.gdp.why().terms.is_empty(),
                "gdp of polity {} has no breakdown",
                p.id.0
            );
            assert!(!a.population.why().terms.is_empty());
            let has_detail = !world.force[p.id.index()].units.is_empty();
            if p.tier == Tier::Macro || has_detail {
                assert!(
                    !a.military_power.why().terms.is_empty(),
                    "military_power of {}",
                    p.id.0
                );
            }
            for var in [&a.military_power, &a.orbital_assets] {
                assert!(
                    within(var.get(), var.why().total),
                    "breakdown sums to the value"
                );
            }
        }
    }
}

// ── ARC-081 ─────────────────────────────────────────────────────────────────

/// ARC-081: promoting and then demoting a polity returns every conserved quantity (`I_d` per
/// domain, total military power, `orbital_assets`) within 1e-6, with units in two orbit regimes.
#[test]
fn arc_081_promote_demote_conserves_incl_orbital_assets() {
    let mut world = start(1);
    let p = macro_polity(&world);
    let orbital = 7.3;
    set_macro(&mut world, p, orbital);

    let (high, block) = tier::switch(&world, p, Tier::High, 1000);
    assert_eq!(high.tier, Tier::High);
    let regimes: std::collections::BTreeSet<u8> = block
        .units
        .iter()
        .filter_map(|u| tier::regime_of(u.id))
        .collect();
    assert!(regimes.len() >= 2, "orbital units in {regimes:?}");
    assert!(
        block
            .units
            .iter()
            .all(|u| u.strength.get() > 0.0 && u.strength.get() <= 1.0)
    );
    let detail = ForceBlock::aggregate(&block.units);
    for ((name, a), (_, b)) in ForceBlock::conserved(&StubMacro {
        power: POTENTIAL,
        orbital,
    })
    .into_iter()
    .zip(ForceBlock::conserved(&detail))
    {
        assert!(within(a, b), "promotion: {name} {a} -> {b}");
    }

    // Demote from the promoted state.
    world.polities[p.index()] = high;
    world.force[p.index()] = block;
    let (low, empty) = tier::switch(&world, p, Tier::Macro, 2000);
    assert_eq!(low.tier, Tier::Macro);
    assert!(empty.units.is_empty());
    let back = tier::macro_of(&low.agg);
    assert!(within(low.agg.orbital_assets.get(), orbital));
    for (d, name) in DOMAINS.iter().enumerate() {
        assert!(
            within(back.power[d], POTENTIAL[d]),
            "{name}: {} vs {}",
            back.power[d],
            POTENTIAL[d]
        );
    }
    assert!(within(low.agg.military_power.get(), POTENTIAL.iter().sum()));
}

// ── ARC-082 ─────────────────────────────────────────────────────────────────

/// ARC-082: a `SetTier` order changes the tier in R7 and in no earlier stage; without the order
/// nothing changes; the polity's own order demotes a High polity the same way.
#[test]
fn arc_082_set_tier_changes_only_after_r7() {
    let mut world = start(1);
    let low = macro_polity(&world);
    set_macro(&mut world, low, 0.0); // something to build units from
    let high = world
        .polities
        .iter()
        .find(|p| p.tier == Tier::High)
        .unwrap()
        .id;
    let order = |polity: PolityId, tier| Order {
        polity,
        tick: world.header.tick,
        kind: OrderKind::SetTier { tier },
    };
    let r7 = STAGES.iter().position(|s| *s == Stage::R7Tier).unwrap();
    for (p, from, to) in [
        (low, Tier::Macro, Tier::High),
        (high, Tier::High, Tier::Macro),
    ] {
        for (index, stage) in STAGES.into_iter().enumerate() {
            let mut w = world.clone();
            step_through(&mut w, &[order(p, to)], stage);
            let expected = if index >= r7 { to } else { from };
            assert_eq!(
                w.polities[p.index()].tier,
                expected,
                "polity {} after {stage:?}",
                p.0
            );
            assert_eq!(
                w.header.tick, world.header.tick,
                "step_through does not advance the tick"
            );
            let mut idle = world.clone();
            step_through(&mut idle, &[], stage);
            assert_eq!(
                idle.polities[p.index()].tier,
                from,
                "no order, no change ({stage:?})"
            );
        }
    }
    // A whole tick: the new tier holds afterwards, and the other polities are untouched.
    let mut w = world.clone();
    step(&mut w, &[order(low, Tier::High)]);
    assert_eq!(w.polities[low.index()].tier, Tier::High);
    assert!(!w.force[low.index()].units.is_empty());
    for p in w.polities.iter().filter(|p| p.id != low) {
        assert_eq!(p.tier, world.polities[p.id.index()].tier);
    }
}

// ── ARC-083 ─────────────────────────────────────────────────────────────────

/// ARC-083: WS-07's contact list promotes a macro polity's force only: units appear, the tier
/// stays Macro, each `I_d` is conserved, and nothing else differs from a run without contact;
/// when the contact ends the units fold back.
#[test]
fn arc_083_force_only_promotion_conserves_domain_potentials() {
    let mut world = start(1);
    let p = macro_polity(&world);
    set_macro(&mut world, p, 0.0);
    assert!(world.force[p.index()].units.is_empty());

    let mut quiet = world.clone();
    let mut contact = world.clone();
    contact.stub.knobs.contacts = vec![p];
    step(&mut quiet, &[]);
    step(&mut contact, &[]);

    let units = &contact.force[p.index()].units;
    assert!(!units.is_empty(), "contact promotes the force block");
    assert_eq!(
        contact.polities[p.index()].tier,
        Tier::Macro,
        "force-only: the tier is unchanged"
    );
    let detail = ForceBlock::aggregate(units);
    for (d, name) in DOMAINS.iter().enumerate() {
        assert!(
            within(detail.power[d], POTENTIAL[d]),
            "{name}: {} vs {}",
            detail.power[d],
            POTENTIAL[d]
        );
    }
    assert!(within(
        contact.polities[p.index()].agg.military_power.get(),
        POTENTIAL.iter().sum()
    ));

    // Nothing but this polity's force block and aggregates differs from the run with no
    // contact: put those two back and the whole world hashes the same.
    assert!(quiet.force[p.index()].units.is_empty());
    let mut restored = contact.clone();
    restored.force[p.index()] = quiet.force[p.index()].clone();
    restored.polities[p.index()].agg = quiet.polities[p.index()].agg.clone();
    assert_eq!(state_hash(&restored), state_hash(&quiet));

    // Force detail appears in R7 and in no earlier stage.
    let r7 = STAGES.iter().position(|s| *s == Stage::R7Tier).unwrap();
    for (index, stage) in STAGES.into_iter().enumerate() {
        let mut w = world.clone();
        w.stub.knobs.contacts = vec![p];
        step_through(&mut w, &[], stage);
        assert_eq!(
            !w.force[p.index()].units.is_empty(),
            index >= r7,
            "{stage:?}"
        );
    }

    // Demotion returns each I_d within tolerance (before R5b drifts the unit strengths).
    let (low, none) = tier::switch(&contact, p, Tier::Macro, 5000);
    assert!(none.units.is_empty());
    let back = tier::macro_of(&low.agg);
    for (d, name) in DOMAINS.iter().enumerate() {
        assert!(
            within(back.power[d], POTENTIAL[d]),
            "demote {name}: {} vs {}",
            back.power[d],
            POTENTIAL[d]
        );
    }

    // Contact ends: the detail folds back into the macro form. Unit strengths drift in R5b
    // between ticks, so only the structure is checked here; ARC-081 checks the values.
    contact.stub.knobs.contacts.clear();
    step(&mut contact, &[]);
    assert!(contact.force[p.index()].units.is_empty());
    assert_eq!(contact.polities[p.index()].tier, Tier::Macro);
    assert!(contact.polities[p.index()].agg.military_power.get() > 0.0);
}

// ── ARC-056 ─────────────────────────────────────────────────────────────────

/// A copy of the test content whose setting lists all three polities as default High and has
/// `ai_high` 3, with a second scenario that overrides it to 1.
fn ai_high_content() -> (PathBuf, String, String) {
    let dir = std::env::temp_dir().join(format!("arc056-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    copy_dir(&content_root(), &dir);
    let setting = dir.join("settings/test/setting.ron");
    let text = std::fs::read_to_string(&setting).unwrap();
    let text = text.replace(
        "default_high: [\"polity.alder\", \"polity.birch\"]",
        "ai_high: Some(3), default_high: [\"polity.alder\", \"polity.birch\", \"polity.cedar\"]",
    );
    assert!(text.contains("ai_high"), "setting edit applied");
    std::fs::write(&setting, text).unwrap();
    let base = scenario_id();
    let scenarios = dir.join("scenarios");
    let source = std::fs::read_to_string(scenarios.join(format!("{base}.ron"))).unwrap();
    let over = format!("{base}_ai1");
    let edited = source.replace(&format!("id: \"{base}\""), &format!("id: \"{over}\""));
    let edited = edited.replace("overrides: []", "overrides: [AiHigh(1)]");
    assert!(edited.contains("AiHigh(1)"), "scenario edit applied");
    std::fs::write(scenarios.join(format!("{over}.ron")), edited).unwrap();
    (dir, base, over)
}

fn copy_dir(from: &Path, to: &Path) {
    std::fs::create_dir_all(to).unwrap();
    for entry in std::fs::read_dir(from).unwrap() {
        let entry = entry.unwrap();
        let target = to.join(entry.file_name());
        if entry.file_type().unwrap().is_dir() {
            copy_dir(&entry.path(), &target);
        } else {
            std::fs::copy(entry.path(), target).unwrap();
        }
    }
}

fn high_count(world: &World) -> usize {
    world
        .polities
        .iter()
        .filter(|p| p.tier == Tier::High)
        .count()
}

/// ARC-056: the scenario's `AiHigh(n)` replaces `Setting.ai_high` at worldgen (D13: the first
/// `n` of `default_high`, other than the player, plus the player), and a save of the run replays.
#[test]
fn arc_056_ai_high_override() {
    let (dir, base, over) = ai_high_content();
    let load = |id: &str| Content::load(&dir, id).unwrap();
    let (setting_only, overridden) = (load(&base), load(&over));
    assert_eq!(setting_only.ai_high(), 3);
    assert_eq!(overridden.ai_high(), 1);

    assert_eq!(high_count(&worldgen(&setting_only, 5).unwrap()), 3);
    let one = worldgen(&overridden, 5).unwrap();
    assert_eq!(high_count(&one), 1);
    assert_eq!(
        one.polities[0].tier,
        Tier::High,
        "the first default_high entry"
    );

    // With a player, it is added to the AI polities, not counted among them.
    let alder = overridden.polity_id("polity.alder").unwrap();
    let cedar = overridden.polity_id("polity.cedar").unwrap();
    let with_player = worldgen_for(&overridden, 5, Some(cedar)).unwrap();
    assert_eq!(high_count(&with_player), 2);
    assert_eq!(with_player.polities[cedar.index()].tier, Tier::High);
    assert_eq!(with_player.polities[alder.index()].tier, Tier::High);
    assert_eq!(
        high_count(&worldgen_for(&setting_only, 5, Some(alder)).unwrap()),
        3
    );

    // Save, then replay from the same content and seed: every checkpoint matches.
    let mut history = History::new(one.clone(), HistoryConfig::default())
        .unwrap()
        .with_checkpoints(4);
    for _ in 0..12 {
        history.step(&[]);
    }
    let save = Save {
        header: SaveHeader::new(history.current()),
        world: history.current().clone(),
        log: history.input_log(),
    };
    assert!(!save.log.checkpoints.is_empty());
    assert_eq!(
        replay(worldgen(&overridden, 5).unwrap(), &save),
        Replay::Match
    );
    let _ = std::fs::remove_dir_all(&dir);
}

/// ARC-056: `AiHigh` above the cap of 5 fails validation, in the scenario and in the setting.
#[test]
fn arc_056_ai_high_6_fails_validation() {
    let dir = std::env::temp_dir().join(format!("arc056b-{}", std::process::id()));
    let _ = std::fs::remove_dir_all(&dir);
    copy_dir(&content_root(), &dir);
    let id = scenario_id();
    let path = dir.join("scenarios").join(format!("{id}.ron"));
    let text = std::fs::read_to_string(&path).unwrap();
    std::fs::write(
        &path,
        text.replace("overrides: []", "overrides: [AiHigh(6)]"),
    )
    .unwrap();
    let err = Content::load(&dir, &id).unwrap_err().to_string();
    assert!(err.contains("AiHigh(6) exceeds 5"), "{err}");
    std::fs::write(&path, text).unwrap();
    let path = dir.join("settings/test/setting.ron");
    let text = std::fs::read_to_string(&path).unwrap();
    std::fs::write(
        &path,
        text.replace("default_high:", "ai_high: Some(6), default_high:"),
    )
    .unwrap();
    let err = Content::load(&dir, &id).unwrap_err().to_string();
    assert!(err.contains("ai_high 6 exceeds 5"), "{err}");
    let _ = std::fs::remove_dir_all(&dir);
}

// ── POAM #37 ────────────────────────────────────────────────────────────────

/// #37: `new_world_hash` is the tick-0 state hash, the one `orchestra run --ticks 0` prints.
#[test]
fn arc_100_new_world_hash_equals_run_ticks_0() {
    let id = scenario_id();
    let hash = new_world_hash(&content_root(), &id, 9).unwrap();
    assert_eq!(hash, hash_hex(&state_hash(&start(9))));
    assert_ne!(hash, new_world_hash(&content_root(), &id, 10).unwrap());
    assert!(new_world_hash(&content_root(), "no_such_scenario", 9).is_err());
}
