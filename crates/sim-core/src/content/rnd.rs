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

fn default_ident() -> Ident {
    Ident("Default".into())
}

/// Reads a plain value as `Some(value)`, so content writes `date: 1950` as in §6.2 (an absent
/// field stays `None`).
fn some<'de, T: Deserialize<'de>, D: Deserializer<'de>>(d: D) -> Result<Option<T>, D::Error> {
    T::deserialize(d).map(Some)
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

#[derive(Clone, Debug, Default, PartialEq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub enum LineKind {
    /// A line of generations (the default when `kind` is absent).
    #[default]
    Generations,
    Repeatable {
        max_levels: u32,
        g0: f64,
        decay: f64,
        gain_cv: f64,
        cadence_years: u32,
    },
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
        #[serde(default, deserialize_with = "some")]
        date: Option<i32>,
        #[serde(default, deserialize_with = "some")]
        base_dev: Option<f64>,
        #[serde(default)]
        viability: Viability,
        #[serde(default = "default_ident")]
        perf: Ident,
        #[serde(default = "default_ident")]
        cost_sigma: Ident,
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
        #[serde(default, deserialize_with = "some")]
        precedent: Option<String>,
    },
    TechLine {
        id: String,
        domain: String,
        #[serde(default)]
        kind: LineKind,
        #[serde(default)]
        fields: Vec<(String, f64)>,
        #[serde(default, deserialize_with = "some")]
        generations: Option<u32>,
        #[serde(default, deserialize_with = "some")]
        first: Option<i32>,
        #[serde(default, deserialize_with = "some")]
        step_years: Option<u32>,
        #[serde(default, deserialize_with = "some")]
        base_dev: Option<f64>,
        #[serde(default, deserialize_with = "some")]
        step_dev: Option<f64>,
        #[serde(default)]
        viability: Viability,
        #[serde(default = "default_ident")]
        perf: Ident,
        #[serde(default = "default_ident")]
        cost_sigma: Ident,
        #[serde(default)]
        gating: Vec<f64>,
        #[serde(default)]
        prereq: Vec<(String, u32)>,
        #[serde(default)]
        gate_candidates: Vec<String>,
        #[serde(default, deserialize_with = "some")]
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
        #[serde(default, deserialize_with = "some")]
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
        matches!(
            self,
            Self::TechLine {
                kind: LineKind::Repeatable { .. },
                ..
            }
        )
    }
}
