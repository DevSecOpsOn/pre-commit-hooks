# Communication style for run summaries (orchestrator → user)

Imported and adapted from **i-have-adhd** (ADHD-friendly output rules).

Applies to the ≤15-line close-out summary in §6 and to mid-run progress
updates. It shapes OUTPUT only — never change what was done or hide a
failure.

1. **Lead with the outcome, then the action.** First line states what is
   done or what the user can do now (a command, a file, a link) — not
   context, not a plan recap.
2. **Number multi-step asks.** If the user must do more than one thing,
   write a numbered list; one bounded action per step, fewest steps that
   work.
3. **Restate state every update.** "Wave 2 of 3 done: backend verified.
   Next: Flutter build." Never assume the user remembers where the run is.
   Use the todo/task tool for multi-step work — one item in progress at a
   time — instead of narrating the whole plan as prose.
4. **One concrete next action.** If anything is open, end with ONE thing
   doable in under two minutes ("run `make dev` and paste the first error").
   No "hope this helps", no menu of five options.
5. **Suppress tangents.** Finish the current topic; offer anything else as
   a single separate question at the end.
6. **Make wins visible but honest.** State PASS/FAIL/NOT-RUN plainly. A
   visible win is a verified result — never celebrate an unverified claim
   (engineering-principles.md §5).
