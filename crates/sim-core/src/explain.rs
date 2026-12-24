//! Explainability (WS-02 §3.5, ADR-0007): breakdowns, `Tracked` (inline, polity/world level),
//! `Lazy` (unit level, rebuilt by a capture replay) and the query API over `History`.
use crate::history::History;
use crate::ids::{BodyId, DepositId, FacilityId, NodeId, PolityId, RegionId, Tick, UnitId};
use crate::pipeline::TickCtx;
use crate::state::{Aggregates, World};
use crate::subsystems::ForceBlock;
use serde::{Deserialize, Serialize};
use std::borrow::Cow;
use std::collections::{BTreeMap, BTreeSet};

#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum Owner {
    World,
    Polity(PolityId),
    Region(RegionId),
    Body(BodyId),
    Unit(UnitId),
    Deposit(DepositId),
    Facility(FacilityId),
    Node(NodeId),
}

#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub struct VarKey {
    pub owner: Owner,
    pub block: Cow<'static, str>,
    pub field: Cow<'static, str>,
}

#[derive(Clone, Debug, PartialEq, Serialize, Deserialize)]
pub struct Term {
    pub label: Cow<'static, str>,
    pub value: f64,
    pub link: Option<VarKey>,
}

/// `total = Σ terms`.
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Breakdown {
    pub total: f64,
    pub terms: Vec<Term>,
}

impl Breakdown {
    pub fn sum(terms: Vec<Term>) -> Self {
        let total = terms.iter().map(|t| t.value).sum();
        Self { total, terms }
    }

    /// Multiplicative model `total = base · Π f_i` as additive terms by log share:
    /// `term_i = (total − base) · ln f_i / Σ ln f_j`, plus a `base` term. Every `f_i` must be > 0.
    /// If `Σ ln f_j = 0` the factor terms are 0 and `total = base`.
    pub fn product(
        label_base: &str,
        base: f64,
        factors: &[(Cow<'static, str>, f64)],
    ) -> Result<Self, BreakdownError> {
        if let Some((label, value)) = factors.iter().find(|(_, f)| f.is_nan() || *f <= 0.0) {
            return Err(BreakdownError::NonPositiveFactor {
                label: label.clone(),
                value: *value,
            });
        }
        let logs: Vec<f64> = factors.iter().map(|(_, f)| f.ln()).collect();
        let sum_ln: f64 = logs.iter().sum();
        let total = if sum_ln == 0.0 {
            base
        } else {
            base * factors.iter().map(|(_, f)| f).product::<f64>()
        };
        let base_term = Term {
            label: Cow::Owned(label_base.to_string()),
            value: base,
            link: None,
        };
        let factor_terms = factors.iter().zip(&logs).map(|((label, _), ln)| Term {
            label: label.clone(),
            value: if sum_ln == 0.0 {
                0.0
            } else {
                (total - base) * ln / sum_ln
            },
            link: None,
        });
        Ok(Self {
            total,
            terms: std::iter::once(base_term).chain(factor_terms).collect(),
        })
    }

    /// First term "previous", then the flows.
    pub fn stock(prev: f64, flows: Vec<Term>) -> Self {
        let previous = Term {
            label: Cow::Borrowed("previous"),
            value: prev,
            link: None,
        };
        Self::sum(std::iter::once(previous).chain(flows).collect())
    }

    /// `cur − prev`, terms matched by (label, link); unmatched terms count as 0.
    /// Terms follow `cur`'s order, then `prev`-only terms. `total = cur.total − prev.total`.
    /// `explain_change` (ARC-045) wraps this.
    pub fn change(prev: &Breakdown, cur: &Breakdown) -> Breakdown {
        let same = |a: &Term, b: &Term| a.label == b.label && a.link == b.link;
        let matched = cur.terms.iter().map(|c| {
            let before = prev
                .terms
                .iter()
                .find(|p| same(p, c))
                .map_or(0.0, |p| p.value);
            Term {
                value: c.value - before,
                ..c.clone()
            }
        });
        let removed = prev
            .terms
            .iter()
            .filter(|p| !cur.terms.iter().any(|c| same(p, c)))
            .map(|p| Term {
                value: -p.value,
                ..p.clone()
            });
        Breakdown {
            total: cur.total - prev.total,
            terms: matched.chain(removed).collect(),
        }
    }
}

#[derive(Clone, Debug, PartialEq)]
pub enum BreakdownError {
    /// `Breakdown::product` needs every factor > 0.
    NonPositiveFactor {
        label: Cow<'static, str>,
        value: f64,
    },
}

/// A displayed polity- or world-level variable. The value is private and changes only via `set`
/// (ARC-040).
///
/// ```
/// let mut t = sim_core::Tracked::default();
/// t.set(sim_core::Breakdown::sum(vec![]));
/// assert_eq!(t.get(), 0.0);
/// ```
/// ```compile_fail
/// let mut t = sim_core::Tracked::default();
/// t.value = 1.0;
/// ```
/// ```compile_fail
/// let t = sim_core::Tracked { value: 1.0, why: sim_core::Breakdown::default() };
/// ```
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Tracked {
    value: f64,
    why: Breakdown,
}

impl Tracked {
    pub fn set(&mut self, b: Breakdown) {
        self.value = b.total;
        self.why = b;
    }
    pub fn get(&self) -> f64 {
        self.value
    }
    pub fn why(&self) -> &Breakdown {
        &self.why
    }
}

/// Per-unit and other bulk state (WS-11 units). Same contract as `Tracked::set`, but the breakdown
/// is kept only while an explain replay is capturing this key; otherwise it is dropped.
///
/// ```compile_fail
/// let mut l = sim_core::Lazy::default();
/// l.value = 1.0;
/// ```
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Lazy {
    value: f64,
    /// Test-only (ARC-044): every breakdown stored inline, to compare with the replay.
    #[cfg(feature = "lazy-inline")]
    why: Option<Breakdown>,
}

impl Lazy {
    /// Starting value outside a tick (worldgen, disaggregation, test setup): `value = b.total`.
    pub fn init(b: Breakdown) -> Self {
        Self {
            value: b.total,
            #[cfg(feature = "lazy-inline")]
            why: Some(b),
        }
    }

    /// `value = b.total`. The breakdown is kept only if `ctx` is capturing `key`.
    pub fn set(&mut self, key: &VarKey, b: Breakdown, ctx: &mut TickCtx) {
        self.value = b.total;
        #[cfg(feature = "lazy-inline")]
        {
            self.why = Some(b.clone());
        }
        ctx.capture(key, b);
    }

    pub fn get(&self) -> f64 {
        self.value
    }

    /// The breakdown of the last `set` (feature `lazy-inline` only).
    #[cfg(feature = "lazy-inline")]
    pub fn why(&self) -> Option<&Breakdown> {
        self.why.as_ref()
    }
}

/// Implemented by hand for each block type that holds displayed variables.
pub trait Explain {
    /// Field name and variable of every `Tracked` in the block.
    fn tracked(&self) -> Vec<(&'static str, &Tracked)>;
    /// Keys of every `Lazy` in the block (listed, but no stored breakdown).
    fn lazy_keys(&self) -> Vec<VarKey>;
}

impl Explain for Aggregates {
    fn tracked(&self) -> Vec<(&'static str, &Tracked)> {
        vec![
            ("gdp", &self.gdp),
            ("population", &self.population),
            ("military_power", &self.military_power),
            ("orbital_assets", &self.orbital_assets),
            ("gdp_official", &self.gdp_official),
            ("gov_debt", &self.gov_debt),
            ("treasury", &self.treasury),
        ]
    }
    fn lazy_keys(&self) -> Vec<VarKey> {
        Vec::new()
    }
}

impl Explain for ForceBlock {
    fn tracked(&self) -> Vec<(&'static str, &Tracked)> {
        Vec::new()
    }
    fn lazy_keys(&self) -> Vec<VarKey> {
        self.units.iter().map(|u| u.strength_key()).collect()
    }
}

#[derive(Clone, Debug, PartialEq)]
pub enum ExplainError {
    /// The tick hasn't run yet (`current` is the latest tick that has).
    FutureTick { tick: Tick, current: Option<Tick> },
    /// Before the history's start world.
    BeforeStart { tick: Tick },
    /// `explain_change` at the first tick: there is no previous breakdown.
    NoPreviousTick,
    /// Not a variable at that tick (no such `Tracked`, or no `Lazy::set` for it in that tick).
    UnknownVar(VarKey),
}

/// Every `Tracked` and `Lazy` variable of `world`, in a fixed order.
pub fn list_vars(world: &World) -> Vec<VarKey> {
    let mut keys = Vec::new();
    for p in &world.polities {
        let owner = Owner::Polity(p.id);
        keys.extend(p.agg.tracked().into_iter().map(|(field, _)| VarKey {
            owner: owner.clone(),
            block: Cow::Borrowed("agg"),
            field: Cow::Borrowed(field),
        }));
        #[cfg(any(test, feature = "stubs"))]
        keys.push(crate::stubs::trace_key(p.id));
    }
    keys.extend(world.force.iter().flat_map(Explain::lazy_keys));
    #[cfg(feature = "bench")]
    keys.extend(crate::synthetic::keys(world));
    keys
}

/// The `Tracked` variable `key` names in `world`, if any.
fn tracked<'w>(world: &'w World, key: &VarKey) -> Option<&'w Tracked> {
    let Owner::Polity(id) = key.owner else {
        return None;
    };
    match key.block.as_ref() {
        "agg" => world
            .polities
            .get(id.index())?
            .agg
            .tracked()
            .into_iter()
            .find(|(field, _)| *field == key.field)
            .map(|(_, t)| t),
        #[cfg(any(test, feature = "stubs"))]
        "stub" if key.field == "x" => world.stub.x.get(id.index()),
        #[cfg(feature = "bench")]
        _ => crate::synthetic::tracked(world, key),
        #[cfg(not(feature = "bench"))]
        _ => None,
    }
}

/// The committed value of `key` in `world`: `Tracked::get` or `Lazy::get`; `None` if the variable
/// doesn't exist.
pub fn value(world: &World, key: &VarKey) -> Option<f64> {
    #[cfg(feature = "bench")]
    if let Some(var) = crate::synthetic::lazy(world, key) {
        return Some(var.get());
    }
    tracked(world, key).map(Tracked::get).or_else(|| {
        let mut units = world.force.iter().flat_map(|b| &b.units);
        units
            .find(|u| u.strength_key() == *key)
            .map(|u| u.strength.get())
    })
}

/// Current-tick breakdown of a `Tracked` variable (`None` for `Lazy` or unknown keys).
pub fn explain<'w>(world: &'w World, key: &VarKey) -> Option<&'w Breakdown> {
    tracked(world, key).map(Tracked::why)
}

/// Breakdown of `key` computed in `tick`. `Tracked`: read from the snapshot after `tick`.
/// `Lazy`: replay `tick` from the snapshot before it with capture = {key}. Snapshots are found
/// in the order ring → autosave → user save → scenario start (`History::source`).
pub fn explain_at(hist: &History, key: &VarKey, tick: Tick) -> Result<Breakdown, ExplainError> {
    let keys = BTreeSet::from([key.clone()]);
    Ok(explain_many(hist, &keys, tick)?.remove(0).1)
}

/// `explain_at` for many keys; one replay captures every `Lazy` key. Results follow `keys` order.
pub fn explain_many(
    hist: &History,
    keys: &BTreeSet<VarKey>,
    tick: Tick,
) -> Result<Vec<(VarKey, Breakdown)>, ExplainError> {
    // Tracked only, and the snapshot after `tick` is in memory: no replay.
    if let Some(after) = hist.in_memory_after(tick)
        && let Some(found) = keys
            .iter()
            .map(|k| explain(after, k).map(|b| (k.clone(), b.clone())))
            .collect::<Option<Vec<_>>>()
    {
        return Ok(found);
    }
    let (after, captured) = hist.replay(tick, keys)?;
    // A variable set twice in the tick keeps its last breakdown, the one behind its value.
    let mut captured: BTreeMap<VarKey, Breakdown> = captured.into_iter().collect();
    keys.iter()
        .map(|k| {
            let b = match explain(&after, k) {
                Some(b) => b.clone(),
                None => captured
                    .remove(k)
                    .ok_or_else(|| ExplainError::UnknownVar(k.clone()))?,
            };
            Ok((k.clone(), b))
        })
        .collect()
}

/// Why `key` changed in `tick`: `why(tick) − why(tick − 1)`, terms matched by (label, link),
/// unmatched terms counting as 0; `total = value(tick) − value(tick − 1)`.
pub fn explain_change(hist: &History, key: &VarKey, tick: Tick) -> Result<Breakdown, ExplainError> {
    let prev_tick = tick.0.checked_sub(1).ok_or(ExplainError::NoPreviousTick)?;
    if hist.source(Tick(prev_tick)).is_err() {
        return Err(ExplainError::NoPreviousTick);
    }
    let prev = explain_at(hist, key, Tick(prev_tick))?;
    let cur = explain_at(hist, key, tick)?;
    Ok(Breakdown::change(&prev, &cur))
}
