//! Whole-run series, the player's notification log and the player's notes (WS-02 §3.5, ARC-111,
//! P-02-R7). Kept in `History` and written with saves, outside `World` and the state hash.
use crate::explain::{VarKey, value};
use crate::ids::Tick;
use crate::notify::Notification;
use crate::state::World;
use serde::{Deserialize, Serialize};

/// Derived state: replay rebuilds it exactly (`save::rebuild_recorder`).
#[derive(Clone, Debug, Default, PartialEq, Serialize, Deserialize)]
pub struct Recorder {
    keys: Vec<VarKey>,
    /// Tick-major: one row of `keys.len()` values per tick run.
    values: Vec<Option<f64>>,
    log: Vec<Notification>,
}

impl Recorder {
    pub fn keys(&self) -> &[VarKey] {
        &self.keys
    }

    /// Every notification visible to the player so far.
    pub fn log(&self) -> &[Notification] {
        &self.log
    }

    /// Adds the keys not yet recorded; the `rows` ticks already run read `None` for them.
    pub(crate) fn add_keys(&mut self, keys: &[VarKey], rows: usize) {
        let old = self.keys.len();
        for k in keys {
            if !self.keys.contains(k) {
                self.keys.push(k.clone());
            }
        }
        let new = self.keys.len();
        self.values = (0..rows)
            .flat_map(|row| (0..new).map(move |col| (row, col)))
            .map(|(row, col)| (col < old).then(|| self.values[row * old + col]).flatten())
            .collect();
    }

    /// One row after a tick: each key's committed value and the notifications the player may see.
    pub(crate) fn append(&mut self, world: &World) {
        self.values
            .extend(self.keys.iter().map(|k| value(world, k)));
        if let Some(player) = world.header.player {
            let visible = world.notifications.iter().filter(|n| n.visible_to(player));
            self.log.extend(visible.cloned());
        }
    }

    /// The last `months` values of each of `keys`, oldest first; all `None` for a key that isn't
    /// recorded. `rows` is the number of ticks run.
    pub(crate) fn series(
        &self,
        keys: &[VarKey],
        months: u16,
        rows: usize,
    ) -> Vec<Vec<Option<f64>>> {
        let first = rows.saturating_sub(usize::from(months));
        keys.iter()
            .map(|key| {
                let col = self.keys.iter().position(|k| k == key);
                let at = |row| self.values[row * self.keys.len() + col?];
                (first..rows).map(at).collect()
            })
            .collect()
    }

    /// Whether the table has one full row per tick run (checked on load).
    pub(crate) fn has_rows(&self, rows: usize) -> bool {
        self.values.len() == rows * self.keys.len()
    }

    /// Blanks each column up to the first value `saved` holds. A replay records every key from
    /// the start, but the run may have added a key later (`History::record`), and those months
    /// read `None`.
    pub(crate) fn blank_unrecorded(&mut self, saved: &Recorder) {
        let width = self.keys.len();
        for col in 0..width {
            let first = saved.values.iter().skip(col).step_by(width);
            let first = first.take_while(|v| v.is_none()).count();
            for v in self.values.iter_mut().skip(col).step_by(width).take(first) {
                *v = None;
            }
        }
    }
}

/// The player's free text at a tick. Player input, not derived: replay neither rebuilds nor uses it.
#[derive(Clone, Debug, PartialEq, Eq, Serialize, Deserialize)]
pub struct Note {
    pub tick: Tick,
    pub text: String,
}

/// Longest note, in bytes.
pub const MAX_NOTE: usize = 1024;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum NoteError {
    /// Longer than `MAX_NOTE`; holds the length in bytes.
    TooLong(usize),
}
