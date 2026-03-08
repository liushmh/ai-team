# Todo List — 2026-03-08

**Sprint**: 1 — Foundation
**Goal**: `ai-team init`, `ai-team load`, `ai-team agent add/list`, `ai-team memory add/list` all work. Full context loads in < 2s.

---

## 🔴 Critical — Sequential Chain

- [x] **pkg-setup** (#1) *(effort: S)* → 🚀 Ops Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #1
  - Depends on: —
  - Conflicts: none
  - Note: Must stub `agent` + `memory` + `load` Click groups in cli.py for parallel safety

- [x] **pydantic-schemas** (#2) *(effort: S)* → ⚙️ Backend Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #2
  - Depends on: #1
  - Conflicts: none
  - Note: Also define SchemaValidationError, ContextLoadError, PermissionDeniedError here

- [x] **ai-team-init** (#3) *(effort: S)* → ⚙️ Backend Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #3
  - Depends on: #2
  - Conflicts: cli.py (mitigated — stub groups only)
  - Note: find_repo_root() must handle .git as file OR directory

---

## 🔴 Critical — Parallel Group A (after #3)

- [x] **agent-registry** (#4) *(effort: M)* → ⚙️ Backend Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #4
  - Depends on: #3
  - Parallel with: #5, #7

- [x] **memory-system** (#5) *(effort: M)* → ⚙️ Backend Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #5
  - Depends on: #3
  - Parallel with: #4, #7

---

## 🟠 High — Parallel Group A (after #3)

- [x] **git-scripts** (#7) *(effort: S)* → 🚀 Ops Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #7
  - Depends on: #3
  - Parallel with: #4, #5

---

## 🔴 Critical — Sequential (after #4 + #5)

- [x] **context-loader** (#6) *(effort: M)* → ⚙️ Backend Dev  ✅ 2026-03-08
  - Source: sprint-1-issues.md #6
  - Depends on: #4, #5
  - Conflicts: loader.py (additive only — safe)

---

## 🟠 High — Sequential (after #6)

- [x] **sprint1-tests** (#8) *(effort: M)* → 🧪 QA Engineer  ✅ 2026-03-08
  - Source: sprint-1-issues.md #8
  - Depends on: #6 (and transitively #4, #5)
  - Note: Coordinate with #2/#3 to avoid test overlap — #8 owns edge cases + benchmarks
