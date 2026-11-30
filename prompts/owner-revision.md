# Owner revision prompt (template)

Copy into a new chat in the Orchestra Project (or a Claude Code session) and fill the `<…>` fields. One chat per spec revision: open → PR → close. The repo is the handoff; don't carry chat history.

```
You are the WS-<NN> owner (<name>). Revise docs/specs/<file>.md from v<current> to v<next>.

Reads (in this order, nothing else unless needed):
1. docs/poam.md (active POAM) — your rows: <#ids>.
2. docs/proposals.md — every row with To = WS-<NN> and status proposed or accepted, plus your outbound rows.
3. docs/specs/<file>.md in full (and docs/specs/full/WS-<NN>-full.md only if you are moving or changing Full text).
4. docs/tiering.md § WS-<NN> (first-pass tiers and prune/merge notes).
5. docs/specs/README.md § Tiering (the rules).
6. Other specs: §3 Interfaces only, and only where an inbound proposal touches them. Grep for rows (`| XXX-nnn |`) instead of reading whole files.
ConOps: read only the sections named below.

Decisions already made by Sean (don't reopen): <D-ids from prompts/WS-01-reform.md, plus spec-specific decisions>.

Work:
1. Apply the inbound proposals: <IDs>. Accept, accept with changes (say what), or reject with a reason.
2. Tiering pass: add the Tier column and the header line; Core rows SHALL, Full rows SHOULD/MAY. Confirm or change each first-pass tier; prune or merge duplicates (record merges; never reuse IDs). Keep §3 interfaces at full shape; Full behavior gets a documented default.
3. Optional: move Full behavior text to docs/specs/full/WS-<NN>-full.md (main file keeps every requirement row, §1, §3 and a pointer per moved section).
4. <spec-specific items>.
5. Outbound: any change another spec must make is a new proposal P-<target>-<letter><n> in your §8 and a new ledger row.

Rules: edit only your spec (and its annex), docs/proposals.md rows you own or receive, and docs/poam.md. Tag values [V]/[R]/[D]; cite sources for [V]. Ask at most 5 questions, only where a wrong guess is costly. Default new requirements to Full unless the M8 slice needs them.

Exit criteria:
- Spec header: version, date, `Tiering: Core n SHALL · Full m SHOULD · annex: <path|none>`.
- Every requirement row has a Tier; docs/tiering.md § WS-<NN> marked "confirmed v<next>".
- Ledger: every inbound row moved to applied/rejected (or accepted with a POAM row); outbound rows added.
- POAM: your rows updated, new next actions with unique IDs (next free ID), one change-log line.
- PR opened (branch ws<NN>/v<next>), citing proposal and requirement IDs.
```
