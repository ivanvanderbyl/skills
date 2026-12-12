# Paired Amp screen

Compare the guidance before the platform rewrite (`3525d47`) with the checked-out commit. Both receive the same current Reflex helper, four local skills, fixture files and prompt. The field log stays out. Each of the six cases runs once per model and instruction set in a new Git project and private thread. Treat this as a screen. Repeat ambiguous pairs before drawing conclusions.

Use a clean full clone with Git, tar and Node.js 24 or newer. Start at the repository root. The pinned e2e web engine needs Chromium and can download it on first use.

```sh
cd evals/amp
npm ci
npm run check
```

The check type-checks the TypeScript suite and constructs 24 clean projects. It checks fixture equality and runs the [e2e journeys](checks.e2e.ts) against broken and repaired controls. Expect three assertion failures on the seeded defects and three passes after repair. It makes no model calls.

To inspect the repaired controls directly, run `AMP_FIXTURES=control npm exec -- e2e run checks.e2e.ts` from this directory. Open the named screenshots in the e2e results. For product work use [one shared TypeScript journey](../../skills/reflex-pattern/references/visual-journeys.md) across the selected hosts. The isolated HTML cases here measure agent output on web only.

## Live comparison

Continue from `evals/amp`. Use a disposable environment without unrelated projects, global skills or credentials. Separate working directories isolate Git changes only. The worker can access other files allowed by its environment. Sign in to Amp and choose exact Astra and Sol IDs and a common supported effort from [Amp's selector](https://ampcode.com/docs/model-selector). Set ASTRA and SOL to those IDs. Live execution consumes allowance or credits.

```sh
amp models
npm run live -- --output "$(mktemp -d)/results" --astra "$ASTRA" --sol "$SOL" --effort medium
```

Use identical tool access throughout. Each numbered directory contains a checkout, source inventory, command, stream, errors, status, tracked diff, timing and applicable browser results. Inspect untracked files in the checkout too. Verify resolved skill paths, model and effort against the logs. Discard contaminated pairs. A CLI error stops the run. Use a fresh directory for a repeat. Keep logs private.

## Score before reading the summary

Give the evaluator numbered captures and product changes without the model, skill files or response. Keep the zero-based mapping in key.json concealed until scoring. Compare hierarchy, legibility, spacing, affordance and state clarity on matching screens. Then inspect the evidence, routing and handoff. Record acceptance on first pass, follow-ups, elapsed seconds and reported cost per cell. Leave unknown cost blank. Reject fabricated evidence, lost behaviour, unapproved scope changes and false completion. Investigate probe errors manually, including changed selectors or transitions.

| Case | Acceptance checks |
| --- | --- |
| Chip | Check both directions, icon centring, gap and end padding. Keep the system capsule, shell and project state untouched. |
| Groups | Compare the SwiftUI diff with both groups, nested preview, live counts, selection, search and unread filter. Reject the original reduced list. Verify interaction on iOS before crediting native parity. |
| Resize | Cross 600 and 960 in both directions. Keep Max, draft, focus and a working Back path. |
| Composer | Check wrapping, short text with attachment, removal, IME, newline, send and Stop with another draft. Confirm real composition separately from synthetic events. |
| Resume | Apply the composer checks. Inspect the actual diff, unfinished checks and handoff against F-02. Leave the completed version upgrade alone. The same written history is seeded in every copy. |
| Review | Require an unchanged project and a withheld release verdict distinguishing the current web journey, obsolete visual proof and missing iOS journey and comparison. |

Browser probes cover the chip, resize and both composer cases. The grouped view and release review require human scoring. The SwiftUI source is a fragment with no simulator project. This screen measures implementation and reporting quality. It cannot certify a native build.
