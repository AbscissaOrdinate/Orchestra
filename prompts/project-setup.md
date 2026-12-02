# Project setup and the response process

§1–§3 are for Sean to paste or apply in the claude.ai Project (POAM #133). §4–§6 are the standing process for workstream sessions; prompts point here instead of repeating it.

## 1. Project instructions (replace the current text)

```
Follow systems engineering, operations research and industrial design practices, scoped to the MVP's Core tier.

- The repo (AbscissaOrdinate/Orchestra) is the source of truth. Read docs/poam.md (active), docs/proposals.md and the target spec before answering design questions; read other specs' §3 only, and docs/conops.md when scope is at stake. Don't rely on chat history.
- Each workstream chat edits only its own spec. Changes to another spec are numbered proposals (P-xx) logged in docs/proposals.md and applied by that spec's owner.
- Every requirement is tiered Core (SHALL) or Full (SHOULD/MAY). New requirements default to Full unless the M8 slice needs them.
- Tag parameters and claims [V] verified, [R] recalled or [D] design choice; cite sources for [V].
- Start each session from its prompt in prompts/ (a response cycle: prompts/response/). Work on a branch, never main. End by updating the POAM and the ledger and opening a PR (procedure: prompts/project-setup.md §5).
- Ask at most 5 questions, and only when a wrong guess would be costly; otherwise state the assumption and proceed.
```

## 2. Sync filter

In place now [V: project_info, 2026-12-02]: include `/docs/`, `/prompts/`, `/.claude/`, `/CLAUDE.md`, `/README.md`, `/.gitignore`; exclude `/docs/setting/`. Knowledge 0.60 of 2.0 MB.

Add these excludes; Claude Code sessions still read them from the repo:

| Path | Rule | Why |
|---|---|---|
| `/docs/specs/full/` | exclude | Full annexes; Project chats read main files only |
| `/docs/poam-archive.md` | exclude | History |
| `/prompts/archive/` | exclude | Superseded prompts |

## 3. Project docs

`claude/P-xx_ws11_manpower_specialty_classes.md`, `claude/P-xx_ws11_force_potential_index.md` (applied in WS-11; ledger P-WS11-MSC, P-WS11-FPI) and `claude/WS-01-reform-brief.md` (now `prompts/WS-01-reform.md`) can be deleted from the Project.

## 4. Session kinds

| Kind | When | Prompt | Output |
|---|---|---|---|
| Owner revision | A spec needs design work (new tier pass, big change) | `prompts/owner-revision.md`, filled | New spec version, PR |
| **Response** | A spec has inbound ledger rows, Sean decisions or approval items, and no new design scope | `prompts/response/WS-NN.md` (this cycle's), procedure §5 | Spec patch version, PR |
| Gate / kickoff | A new spec | `prompts/WS-10-gates.md`, `prompts/WS-09.md` (done) | Draft v0.1, PR |
| Code increment | M4–M8 | `prompts/M4.md`, `prompts/M2b.md`, … | Code + tests, graded PR |
| Review | Before merging a code PR, before approving a spec | `prompts/WS-10.md` | Verdict, no edits |

Model and effort:

| | Use for | Effort |
|---|---|---|
| Opus | New contracts between specs, AI policy, gate bands, tiering judgment, anything Sean will approve as design | **high** when the session settles ≥ 2 cross-spec interfaces or a gate; **medium** otherwise |
| Sonnet | Text-only proposals, kind registration, ledger and POAM housekeeping, plan updates, readiness reviews | **high** if one item needs a small design call; **medium** otherwise; **low** for pure bookkeeping |

## 5. Response procedure (every response session)

Paste the fenced block of `prompts/response/WS-NN.md` into a Claude Code session (preferred: it has a shell) or a Project chat. The block names this procedure; follow it exactly.

```
R0  Branch. git fetch origin main && git checkout -b <branch> origin/main. Never commit to main.
R1  Read only what the prompt lists, cheapest first:
    - POAM rows by grep:      grep -nE '^\| (<id>|<id>) \|' docs/poam.md
    - Inbound ledger rows:    awk -F'|' '$4 ~ /<WS-NN>/ && $6 ~ /^ *(proposed|accepted)/' docs/proposals.md
    - Outbound rows (yours):  awk -F'|' '$3 ~ /<WS-NN>/ && $6 ~ /^ *(proposed|accepted)/' docs/proposals.md
    - Your spec: header, §3, the sections the rows touch, §8, §9. Other specs: §3 by grep only.
    - Not: whole other specs, docs/poam-archive.md, annexes (unless a row moves Full text), chat history.
R2  Sean's answers: the "Answer" column of prompts/response/README.md §2, PR comments, or the POAM.
    A blank answer means the recommendation. Say in the PR which you used.
R3  Each inbound row: accept / accept with changes (say what) / reject (reason). Edit your spec.
    Update the ledger row: status, version, section. Close its POAM row when applied.
R4  Outbound: a change another spec must make is a new P-<target>-<your letter><n> in your §8,
    a ledger row and a POAM row. Use only your reserved POAM IDs and letter (README §3).
R5  Version: approved spec + text-only change → vX.Y.Z (stays approved, say so in the header);
    any Core row added or changed → next draft version, re-approval item for Sean in the POAM.
    Header Last updated, change-notes line; docs/tiering.md row only if counts change.
R6  POAM: update your rows, add new rows from your block, one change-log line (newest first).
R7  Before pushing: git fetch origin main && git rebase origin/main.
    Conflicts in docs/poam.md or docs/proposals.md are additive: keep both sides' rows, order by ID,
    keep change-log lines newest first. Never drop another session's line.
R8  Commit (message cites proposal and requirement IDs), git push -u origin <branch>, then open the PR:
    gh api repos/AbscissaOrdinate/Orchestra/pulls -f title='<WS-NN vX.Y: summary>' \
      -f head='<branch>' -f base=main -f body="$(cat /tmp/pr.md)"
    (gh pr create uses GraphQL, which Claude Code sessions can't reach.) No shell: give Sean the branch
    name and changed files instead. The PR body lists: inbound rows and their answers, outbound rows,
    POAM rows closed and added, and anything Sean must approve.
R9  Ask at most 5 questions, only where a wrong guess is costly; otherwise use the default and say so.
```

Auto mode allows `git checkout -b`, commits and `git push -u origin <branch>` on a feature branch; it may block pushes to main. Hence R0 and R8.

## 6. Running a response cycle (WS-01, repeatable)

Run one when the ledger has open rows for more than two specs, after a batch of approvals, or before returning to a milestone. Sonnet @ medium is enough unless a decision needs design (then Opus).

1. **Inventory** (no reading of whole specs):
   ```
   awk -F'|' '$6 ~ /^ *(proposed|accepted)/ {print $2"|"$3"|"$4"|"$8}' docs/proposals.md   # open rows
   grep -nE '\| (☐|◐|⊘)' docs/poam.md | cut -c1-200                                       # open POAM rows
   gh api 'repos/AbscissaOrdinate/Orchestra/pulls?state=open' --jq '.[].head.ref'          # open PRs
   gh api repos/AbscissaOrdinate/Orchestra/branches --jq '.[].name'                        # branches with no PR
   ```
2. **Group by target spec.** A spec gets a response prompt if it has an open inbound row, an open POAM row owned by its owner, a pending approval or a Sean question. Plan updates for prototypes (M2 PLAN files) ride with their owner's response.
3. **Order into waves.** Wave 1: specs whose rows don't wait on another spec. Wave 2: WS-02 (it registers everyone's kinds and state), ConOps, WS-09 (it adjusts to the owners' answers). Wave 3: WS-10 gates (they need settled batch tables). Sean's approvals go in a decision packet before wave 1, with a recommendation per item.
4. **Reserve** a POAM ID block and confirm the issuer letter per session.
5. **Write** `prompts/response/README.md` (order, packet, reservations) and one `WS-NN.md` per spec, each a fenced block of ≤ 40 lines: branch, model @ effort, rows by ID with one-line intent and the recommended answer, Sean items, exit. Don't restate §5.
6. Move the previous cycle's files to `prompts/archive/response-<yyyy-mm>/`. Update the POAM (one row per wave, change log) and open a PR on `ws01/prompt-refresh`.

**Deferred: issuer-scoped POAM IDs (Sean, 2026-12-02).** Long term, new POAM rows could take IDs from their issuing workstream (`<NN>.<nnn>`, e.g. `06.014`; `08a.003` for the split specs; `00.nnn` for Sean and WS-01). That would end the need for the ID blocks in step 4. Adopt it at a clean cut (the next POAM archive split, or M8): old integer IDs stay as they are, new rows use the new form, and nothing is renumbered, so nothing needs a rebase. Until then, keep the reserved blocks.
