# AI Team Shared Context System — GitHub Issue Template

**Format version**: 1.0 | **Defined**: 2026-03-08

---

## Issue Title Format

`[<ROLE>] <verb> <noun> — <brief context>`

Examples:
- `[BE] Implement agent registry CRUD`
- `[BE] Build context auto-loader (< 2s)`
- `[AI] Integrate ChromaDB vector storage`
- `[QA] Write tests for append-only memory rule`
- `[OPS] Configure GitHub Actions CI pipeline`

## Required Fields

**Assigned agent**: `backend-dev` / `ai-dev` / `qa-engineer` / `ops-dev`
**Sprint**: Sprint 1 / Sprint 2 / Sprint 3
**Priority**: 🔴 Critical / 🟠 High / 🟡 Medium / 🟢 Low
**Effort**: XS (< 2h) / S (half day) / M (1 day) / L (2-3 days) / XL (> 3 days)
**Depends on**: `#<issue>` or `none`
**Labels**: `<role-label>`, `<priority-label>`, `sprint-<N>`

## Issue Body Template

```
## What
<One sentence: what needs to be built>

## Why
<One sentence: why this matters — user value or technical necessity>

## Acceptance Criteria
- [ ] <specific, testable criterion>
- [ ] <specific, testable criterion>
- [ ] Tests written and passing

## Technical Notes
<Optional: files to touch, Pydantic models involved, CLI command signature>
<Reference architecture.md conventions if relevant>

## Business Rules to Preserve
<List business rules from requirements.md this issue must not violate>
```

## Label Taxonomy

- **Role**: `backend`, `ai`, `qa`, `ops`
- **Priority**: `p0-critical`, `p1-high`, `p2-medium`, `p3-low`
- **Sprint**: `sprint-1`, `sprint-2`, `sprint-3`
- **Status**: `待验收`, `in-review`, `blocked`
- **Type**: `feature`, `bug`, `chore`, `infra`
