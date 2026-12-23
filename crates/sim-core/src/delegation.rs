//! Player delegation types (WS-02 §3.3, SYS-011, P-12, ARC-028).
use serde::{Deserialize, Serialize};

/// Delegable subsystems, in WS-06 `AI_POLICIES` order.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord, Serialize, Deserialize)]
pub enum Subsystem {
    Dip,
    Eco,
    Gov,
    Rnd,
    Frc,
    Spc,
}

pub const SUBSYSTEMS: usize = 6;

impl Subsystem {
    pub const ALL: [Self; SUBSYSTEMS] = [
        Self::Dip,
        Self::Eco,
        Self::Gov,
        Self::Rnd,
        Self::Frc,
        Self::Spc,
    ];
    pub fn index(self) -> usize {
        self as usize
    }
}

#[derive(Clone, Copy, Debug, Default, PartialEq, Eq, Serialize, Deserialize)]
pub enum Delegation {
    #[default]
    Manual,
    /// `Manual` inside the simulation; the client calls `advise`.
    Advisor,
    /// The subsystem's AI policy issues the player's orders in D2.
    Auto,
}

/// Bit set over `Subsystem`.
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct SubsystemSet(u8);

impl SubsystemSet {
    pub const ALL: Self = Self((1 << SUBSYSTEMS) - 1);
    pub const EMPTY: Self = Self(0);
    pub fn one(s: Subsystem) -> Self {
        Self(1 << s.index())
    }
    pub fn contains(&self, s: Subsystem) -> bool {
        self.0 & Self::one(s).0 != 0
    }
    pub fn intersect(self, other: Self) -> Self {
        Self(self.0 & other.0)
    }
}

impl FromIterator<Subsystem> for SubsystemSet {
    fn from_iter<I: IntoIterator<Item = Subsystem>>(iter: I) -> Self {
        iter.into_iter()
            .fold(Self::EMPTY, |set, s| Self(set.0 | Self::one(s).0))
    }
}
