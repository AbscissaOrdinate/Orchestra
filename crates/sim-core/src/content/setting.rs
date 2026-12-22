//! WS-08a content types (§3.2–3.4, frozen for M4d, §3.7): the Rust types are the schema (ADR-0001).
//! Moved from `prototypes/ws08a-content-check` with their validation (`validate.rs`); every type
//! rejects unknown fields (ARC-050). They derive `Serialize` so the content hash can be taken
//! over the canonical parsed form (ARC-053).
use crate::state::{EdgeKind, PolityKind};
use serde::{Deserialize, Serialize};

/// Marker every setting file header must contain alongside the setting's own disclaimer (WLD-035).
pub const PROVENANCE_LEGEND: &str = "Provenance tags:";

// ───────────────────────────── scenario ─────────────────────────────

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Scenario {
    pub id: String,
    pub map: String,
    pub setting: String,
    pub start: (i32, u32),
    pub end: (i32, u32),
    #[serde(default)]
    pub overrides: Vec<Override>,
}

/// Scenario overrides (WS-02 §6, ARC-056). Further overrides are added by spec revision.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum Override {
    /// Replaces `Setting.ai_high` at worldgen; n ≤ `MAX_AI_HIGH`.
    AiHigh(u8),
}

/// Most AI high-fidelity polities at start: the player + 5 = the benched 6 (WS-08a D13, D-17a).
pub const MAX_AI_HIGH: u8 = 5;

// ───────────────────────────── map ─────────────────────────────

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Deserialize, Serialize)]
pub enum Terrain {
    Plains,
    Forest,
    Jungle,
    Desert,
    Steppe,
    Hills,
    Mountain,
    Tundra,
    Ice,
    Ocean,
    Littoral,
    IceSea,
}

impl Terrain {
    pub fn is_sea(self) -> bool {
        matches!(self, Terrain::Ocean | Terrain::Littoral | Terrain::IceSea)
    }
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Region {
    pub id: String,
    pub name: String,
    pub lat: f64,
    pub lon: f64,
    pub terrain: Terrain,
    #[serde(default)]
    pub island: bool,
    /// Land area for land regions, water area for sea zones; written once by the content tool (WLD-039).
    pub area_km2: u32,
    // Reserved attributes (WLD-047): semantics owned by WS-03 / WS-07 / WS-11, unset in the MVP draft.
    // Resource tags are not here: they live in maps/<map>/resources.ron (WS-08b §4.4).
    #[serde(default)]
    pub frontage: Option<f64>, // km; absent = WS-07 frontage_km[terrain]
    #[serde(default)]
    pub pop_weight: Option<f64>,
    #[serde(default)]
    pub port_class: Option<u8>,
    #[serde(default)]
    pub airfield_class: Option<u8>,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct RegionEdge {
    pub kind: EdgeKind,
    pub cost: u32,
    #[serde(default)]
    pub chokepoint: Vec<String>,
}

pub type Edge = (String, String, RegionEdge);

// ───────────────────────────── setting ─────────────────────────────

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Setting {
    pub id: String,
    pub name: String,
    pub version: String,
    pub map: String,
    pub disclaimer: String,
    pub default_high: Vec<String>,
    /// AI high-fidelity polities at start (D13); absent = `MAX_AI_HIGH`. Left out of the content
    /// hash when absent, so content that doesn't set it keeps its hash (and the ARC-062 fixture).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub ai_high: Option<u8>,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum Provenance {
    Date,
    DateLegacy,
    Orchestra,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Polity {
    pub id: String,
    pub name: String,
    pub short_name: String,
    pub adjective: String,
    pub provenance: Provenance,
    pub analog_role: String,
    pub kind: PolityKind,
    pub capital: String,
    #[serde(default)]
    pub hf_candidate: bool,
    /// Presentation only, like `color`: read by the front end and left out of the content hash
    /// (ARC-055). Asset and color validation is WLD-018 and WLD-019 (POAM #261).
    #[serde(default, skip_serializing)]
    pub flag: Option<Flag>,
    /// `#RRGGBB` identity color.
    #[serde(default, skip_serializing)]
    pub color: Option<String>,
}

/// A flag asset with its credit (WS-08a D15).
#[derive(Debug, Clone, PartialEq, Eq, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Flag {
    /// File name under `settings/<s>/flags/`.
    pub asset: String,
    pub source: String,
    pub distribution: String,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum RegionStatus {
    Colonial,
    Occupied,
    Trust,
    Unowned,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum ClaimKind {
    Contested,
    Irredentist,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum SubjectKind {
    ConstituentRepublic,
    Colony,
    Protectorate,
    TrustTerritory,
    Condominium,
    Commonwealth,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum AllianceKind {
    Defense,
    Bloc,
    Association,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Alliance {
    pub id: String,
    pub name: String,
    pub kind: AllianceKind,
    pub provenance: Provenance,
    pub members: Vec<String>,
}

// ───────────────────────────── start state (WLD-020..025) ─────────────────────────────

/// Qualitative band; consuming workstreams map bands to numbers (WLD-022, WLD-025).
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Deserialize, Serialize)]
pub enum Band {
    VeryLow,
    Low,
    Medium,
    High,
    VeryHigh,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum Government {
    SingleParty,
    Personalist,
    MilitaryJunta,
    AbsoluteMonarchy,
    ConstitutionalMonarchy,
    PresidentialRepublic,
    ParliamentaryRepublic,
    ColonialAdministration,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum EconSystem {
    Market,
    Mixed,
    Planned,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Deserialize, Serialize)]
pub enum Nuclear {
    NoProgram,
    Program,
    Tested,
    Arsenal,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize, Serialize)]
pub enum Posture {
    Defensive,
    Deterrent,
    Expeditionary,
    Internal,
    Minimal,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Deserialize, Serialize)]
pub enum Stance {
    StrongWest,
    West,
    Neutral,
    East,
    StrongEast,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Economy {
    pub size: Band,
    pub development: Band,
    pub system: EconSystem,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Tech {
    pub level: Band,
    pub nuclear: Nuclear,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct Forces {
    pub size: Band,
    pub navy: Band,
    pub air: Band,
    pub posture: Posture,
}

#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct StartState {
    pub polity: String,
    pub government: Government,
    pub economy: Economy,
    pub tech: Tech,
    pub forces: Forces,
    pub stance: Stance,
    pub stability: Band,
}
