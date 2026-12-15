# RUN-REPORT.md template (report.py fills {{slots}})

```
# Run Report — {{APP_NAME}}
Run: {{TIMESTAMP}} | Orchestrator skill: orunassa-agent-swarm

## What was built
{{COMPONENT_SUMMARY}}   # one line per component: path, framework, key files — with "executed by <agent>"

## Task ledger (who did what)
{{TASK_LEDGER}}         # table: Task | Executed by | Description | Duration — one row per
                        # task/milestone from each agent's TASKS block; never invented, only merged

## Idea validation and product decisions
{{IDEA_GATE}}             # GO/BYPASSED + evidence; accepted/deferred/rejected MiroFish decisions
{{MARKET_HYPOTHESES}}     # acquisition/monetization hypotheses + real-world experiments; never simulated facts

## Verification evidence
{{VERIFY_TABLE}}        # command → PASS/FAIL/NOT-RUN(reason), from agent reports
{{INTEGRATION}}         # one end-to-end check per acceptance criterion: PASS/FAIL/NOT-RUN
{{SPOT_CHECKS}}         # per agent: which claimed command the orchestrator re-ran + reproduced?
{{FEATURE_COVERAGE}}    # one line per spec feature: implemented / partial / absent (from the tree, not agent claims)

## Security & compliance
{{GUARDRAIL_RESULTS}}   # checklist item → PASS/FAIL/N/A + evidence

## Gaps to functional MVP
{{GAPS}}                # merged, deduped, ordered by severity

## Next steps (ordered)
{{NEXT_STEPS}}          # merged from agent reports, max 10

## Cloud-swap readiness
{{SWAP_TABLE}}          # OSS component → target provider → adapter location

## Token-efficiency notes
{{EFFICIENCY}}          # agent reports consumed: N lines total; re-reads: 0
```
