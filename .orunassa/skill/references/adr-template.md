# ADR template — Architecture Decision Records

Any decision that crosses agent boundaries or locks the project into a
technology gets an ADR in `docs/adr/NNNN-<slug>.md` (numbered sequentially).
Per-agent choices stay in that agent's own DECISIONS.md — ADRs are for shared,
hard-to-reverse calls (auth model, money representation, tenancy, deploy
target, state management library).

```markdown
# ADR 0001: <title>
- Date: <YYYY-MM-DD>
- Status: proposed | accepted | superseded by ADR-NNNN
- Deciders: <agent(s)/user>

## Context
<forces at play — why a decision is needed now>

## Decision
<the choice, stated in one or two sentences>

## Consequences
Positive: <what gets easier>
Negative: <what it costs / rules out>
Alternatives rejected: <name + one-line reason each>
```

Rules: immutable once accepted (supersede, never rewrite); referenced from
`docs/INTERFACES.md` when the decision creates a shared name or surface.
