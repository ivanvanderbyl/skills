# Coordinate implementation in Amp

Use one coordinator thread for the feature. For each independent implementation boundary, start an [Amp thread with its own working copy](https://ampcode.com/docs/orbs/agent-to-agent). Keep tightly coupled changes with a single owner. Use ordinary [Task subagents](https://ampcode.com/docs/models-and-subagents) for bounded research inside a thread. A Task report alone supplies neither a branch nor independent platform evidence.

## Prepare the work

1. The coordinator reads `next`, opens one run, allocates the item and behaviour IDs and records the selected hosts and core. Give each new UI item `--ui` or `--motion` and a versioned `--review-spec` file. Include the [page map](platforms-and-pages.md), stable IDs, reference, fixture revision, expected outcomes and any approved exclusions. Include the [interaction map](platform-interactions.md) with gesture ownership, control placement and measured target sizes for each host. Ask reviewers for cancellation and hit-test results. Keep results in the run record, outside the specification.
2. Record one row per assignment in the run record. Include the item, role, host, thread ID, branch, base SHA, allowed files, dependency, expected handoff and latest status. The coordinator alone changes the ledger, decisions, run and shared checklist. Workers never interrupt the coordinator's open run.
3. Commit the common base. Make it available through the agreed remote branch or explicitly transfer the files. Each orb has a separate checkout. A message alone does not transfer a local edit. Ask workers to confirm their base and the current brief before editing.

## Dispatch and join

- When shared behaviour changes, start a core implementation thread first. Require the typed public additions, rejection rules, tests and resulting commit. The coordinator checks the diff, integrates the contract and makes its revision available before dispatching dependent hosts.
- Start one implementation thread per selected host with independent work. Use separate branches from the same contract revision. Give shared journeys and generated code one owner each. A worker needing a shared change reports the dependency back. Keep workers from merging siblings or delegating their own teams.
- For an isolated change, keep the coordinator and assign only the affected implementation. If separate workspaces are unavailable, do the implementation serially and report the limitation. Never invent a reviewer.
- Read the returned diffs, verify commits are reachable, and combine them on the integration branch. Rerun reachable checks there. Retain per-host results and failures. Commit the integrated build and checklist before review. The coordinator runs the [shared TypeScript e2e test](visual-journeys.md) directly with the e2e CLI. Assign one owner for the journey, pin the checkpoint labels and give reviewers the browser and native captures together.
- Start a **separate reviewer thread per selected host**, including the reference. Give every reviewer the same integration SHA, fixture and [review checklist](visual-parity-review.md). Require checks of the actual integrated app. A reviewer reports gaps without fixing them or writing state.
- Route each reproduction to the original implementer. Reuse its reviewer for the same item and host on the repaired revision. Reject replies for another assignment, build or checklist. Repeat affected comparisons on the new integrated build before recording receipts. Mark an unavailable host or reviewer blocked and continue other work.

## Example implementation brief

> Start an Android implementation thread in a separate orb. Report to coordinator &lt;thread ID&gt;. Work on F-014, B-003 and B-004 only. Check out &lt;branch&gt; at &lt;contract SHA&gt;. Read docs/reviews/F-014.md and use fixture chat-07. Keep the current draft and focus through resize during streaming. Edit only the Android shell and Android journey helper. The earlier dependency upgrade is complete. Report a missing core action or required build-setting change before widening scope. Leave .reflex untouched. Send the handoff below when done or blocked.

## Required handoff

Return the current item, behaviour IDs, role, platform, thread ID, branch, tested SHA, local changes and files touched. Include each procedure, environment, executed/failed/skipped counts, expected and observed result, evidence link and remaining blocker. Give the smallest reproduction for a mismatch. Name the next action if work remains. Report even when ending a turn with a plan or question.

On resume, compare that identity with the latest assignment, current checkout and last test output. If the report answers an old task, inspect the actual changes and reissue the current brief. Start a fresh thread for an unrelated assignment. If only delivery remains, request the missing commit or evidence without repeating checks whose inputs are still current.

The coordinator records results using [receipts](evidence-and-resumption.md#receipts), updates each resume note and closes the run. Dispatch, branch delivery and a finished review are separate from verified parity.
