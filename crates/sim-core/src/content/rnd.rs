//! WS-05 tech-line content types (§6.2). M4d needs only enough to count belief subjects
//! (`rnd.tech`: 3 per tech, `rnd.repeatable`: 1 per repeatable line) and to reject unknown fields
//! (ARC-050). Every field except `id` and `domain` has a default, so a bare `Tech(id, domain)`
//! loads. Types that WS-05's tranche-1 content will pin down further (M5, POAM #35) are kept
//! loose: `Ident` holds a bare RON identifier (`Thrust`, `Default`).
use serde::de::{self, Visitor};
use serde::{Deserialize, Deserializer, Serialize};
use std::fmt;

/// A bare RON identifier such as `Thrust` or `Default` (a unit variant owned by WS-05).
#[derive(Clone, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize)]
pub struct Ident(pub String);

impl<'de> Deserialize<'de> for Ident {
    fn deserialize<D: Deserializer<'de>>(d: D) -> Result<Self, D::Error> {
        struct V;
        impl Visitor<'_> for V {
            type Value = Ident;
            fn expecting(&self, f: &mut fmt::Formatter) -> fmt::Result {
                f.write_str("an identifier")
            }
            fn visit_str<E: de::Error>(self, s: &str) -> Result<Ident, E> {
                Ok(Ident(s.into()))
            }
        }
        d.deserialize_identifier(V)
    }
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Deserialize, Serialize)]
pub enum Viability {
    #[default]
    Established,
    Promising,
    Speculative,
    Fringe,
    Longshot,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
pub enum EconTarget {
    Sector(String),
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
pub enum Grant {
    Cap(String),
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
pub enum Effect {
    Stat(String, String),
    Econ(EconTarget, f64),
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct RepeatableParams {
    pub max_levels: u32,
    pub g0: f64,
    pub decay: f64,
    pub gain_cv: f64,
    pub cadence_years: u32,
}

#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
pub enum LineKind {
    Repeatable(RepeatableParams),
}

/// One entry of `core/rnd/lines/<domain>.ron`. Singleton `Tech`, generation `TechLine`
/// (a `kind: Repeatable(..)` line is one belief subject, not a tech), and `Basis`.
#[derive(Clone, Debug, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub enum LineEntry {
    Tech {
        id: String,
        domain: String,
        #[serde(default)]
        fields: Vec<(String, f64)>,
        #[serde(default)]
        date: Option<i32>,
        #[serde(default)]
        base_dev: Option<f64>,
        #[serde(default)]
        viability: Viability,
        #[serde(default)]
        perf: Option<Ident>,
        #[serde(default)]
        cost_sigma: Option<Ident>,
        #[serde(default)]
        prereq: Vec<String>,
        #[serde(default)]
        gate_candidates: Vec<String>,
        #[serde(default)]
        components: Vec<String>,
        #[serde(default)]
        econ_effects: Vec<(EconTarget, f64)>,
        #[serde(default)]
        grants: Vec<Grant>,
        #[serde(default)]
        tags: Vec<String>,
        #[serde(default)]
        needs: Vec<Ident>,
        #[serde(default)]
        provides: Vec<Ident>,
        #[serde(default)]
        precedent: Option<String>,
    },
    TechLine {
        id: String,
        domain: String,
        #[serde(default)]
        kind: Option<LineKind>,
        #[serde(default)]
        fields: Vec<(String, f64)>,
        #[serde(default)]
        generations: Option<u32>,
        #[serde(default)]
        first: Option<i32>,
        #[serde(default)]
        step_years: Option<u32>,
        #[serde(default)]
        base_dev: Option<f64>,
        #[serde(default)]
        step_dev: Option<f64>,
        #[serde(default)]
        viability: Viability,
        #[serde(default)]
        perf: Option<Ident>,
        #[serde(default)]
        cost_sigma: Option<Ident>,
        #[serde(default)]
        gating: Vec<f64>,
        #[serde(default)]
        prereq: Vec<(String, u32)>,
        #[serde(default)]
        gate_candidates: Vec<String>,
        #[serde(default)]
        basis: Option<String>,
        #[serde(default)]
        sci_boost: Vec<(String, Vec<f64>)>,
        #[serde(default)]
        components: Vec<String>,
        #[serde(default)]
        econ_effects: Vec<(EconTarget, f64)>,
        #[serde(default)]
        effects: Vec<Effect>,
        #[serde(default)]
        grants: Vec<Grant>,
        #[serde(default)]
        tags: Vec<String>,
        #[serde(default)]
        needs: Vec<Ident>,
        #[serde(default)]
        provides: Vec<Ident>,
        #[serde(default)]
        precedent: Option<String>,
    },
    Basis {
        id: String,
        name: String,
        field: String,
        p: f64,
    },
}

impl LineEntry {
    pub fn id(&self) -> &str {
        match self {
            Self::Tech { id, .. } | Self::TechLine { id, .. } | Self::Basis { id, .. } => id,
        }
    }

    /// A repeatable line: one belief subject, level-bound (§3.2, RND-105).
    pub fn is_repeatable(&self) -> bool {
        matches!(self, Self::TechLine { kind: Some(_), .. })
    }
}
