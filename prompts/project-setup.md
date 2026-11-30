# Project setup (for Sean to paste into the claude.ai Project)

## 1. Project instructions (replace the current text)

```
Follow systems engineering, operations research and industrial design practices, scoped to the MVP's Core tier.

- The repo (AbscissaOrdinate/Orchestra) is the source of truth. Read docs/poam.md (active), docs/proposals.md and the target spec before answering design questions; read other specs' §3 only, and docs/conops.md when scope is at stake. Don't rely on chat history.
- Each workstream chat edits only its own spec. Changes to another spec are numbered proposals (P-xx) logged in docs/proposals.md and applied by that spec's owner.
- Every requirement is tiered Core (SHALL) or Full (SHOULD/MAY). New requirements default to Full unless the M8 slice needs them.
- Tag parameters and claims [V] verified, [R] recalled or [D] design choice; cite sources for [V].
- End every session by updating the active POAM and the ledger, and opening a PR. One chat per spec revision; start each from its prompt in prompts/.
- Ask at most 5 questions, and only when a wrong guess would be costly; otherwise state the assumption and proceed.
```

## 2. Sync filter

Already in place (2026-11-30): include `/docs/`, `/prompts/`, `/.claude/`, `/CLAUDE.md`, `/README.md`, `/.gitignore`. Knowledge was 1.23 of 2.0 MB [V: project_info].

Add one exclude so Full annexes stay out of Project chats (Claude Code sessions read them from the repo):

| Path | Rule |
|---|---|
| `/docs/specs/full/` | exclude |
| `/docs/poam-archive.md` | exclude (history; read from the repo when needed) |

If the sync UI can't exclude a subfolder of an included folder, leave it; annexes are small until owners create them.

## 3. Project docs

`claude/P-xx_ws11_manpower_specialty_classes.md` and `claude/P-xx_ws11_force_potential_index.md` are applied in WS-11 (ledger rows P-WS11-MSC, P-WS11-FPI) and can be deleted from the Project. `claude/WS-01-reform-brief.md` is now `prompts/WS-01-reform.md` in the repo and can be deleted too.

## 4. Starting a workstream chat

Open `prompts/WS-NN.md`, paste its fenced block into a new chat, and run. Each prompt names its reads, inbound proposals, decisions and exit criteria. Use Sonnet for prompts marked "housekeeping" and Opus for design and tiering judgment.
