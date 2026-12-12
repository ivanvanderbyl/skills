# Project state and continuation

The project's `.reflex/` directory tells a later session where each feature stands and shows what each app has or lacks. The coordinator or solo implementer starts and ends each run with `scripts/reflex_state.py`. Run it; do not read it. Call it by its absolute path in this skill's directory and pass the project root with `--repo`. Every command prints JSON and supports `--help`.

Contents: the run loop, the state directory, product context, targets and work items, receipts, decisions, handoff, adopting existing records, several repositories, limits of the helper.

## The run loop

Assigned workers and independent reviewers read the current brief and page map. They may inspect `next`. Leave state writes and recovery of interrupted runs to the coordinator.

1. Run `next`. It changes nothing. Under `matrix`, each live item has its resume note, item-level checks and behaviour results grouped by app. The report also shows the phase, any open or interrupted run, the last handoff and one step in `do`.
2. Read the files listed in `read`: the product context, the status notes, the last closed run and the decisions. You do not need a run record to find an item's next step or gaps between apps. Read older runs only when one is cited.
3. Reconcile the report with the branch, the dirty paths in `source_now` and the tools on this machine. Fetch the base branch when a newer state directory may exist there, and bring it in through the project's normal branch workflow. Keep edits you cannot explain and note that their owner is unknown.
4. Run `start`. It opens a run record and refuses while another run is open. A run that another session left open is an interruption to investigate: read its record, compare its claims with the tree, then run `start --interrupted <run-id>`.
5. Do the step in `do` unless the user's request says otherwise. A user request outranks `do`; record the request as an item or a decision first, so the next run sees it. Repair a failed check before work that depends on it.
6. After each executed check, read the output and record the result with `receipt`. Also record missing, different or blocked behaviours as you find them. Do not save raw output in the state directory. Write reasoning, hypotheses and failed attempts in the run record as you go, so an interrupted session leaves them behind.
7. Update each changed item's `resume-note`. Write the run record's `Did`, `Not done` and `Next action` sections, then run `finish --outcome complete|partial|blocked|no-change`.

`next` also reports `skill_copy`: a digest of this skill's files beside the one recorded when the state was last initialised or migrated. When they differ, a different copy of the skill wrote the state, newer or older. Compare the copy you are running with the skill's source before following it, then run `init` to record it. A project that vendors the skill should also record the source revision it copied, in a lock file or its guidance file.

Exit code 2 means the helper refused the request until the step named in its message is taken. Take that step; do not edit `ledger.json` or the generated block of `status.md` by hand to get past it. Exit code 1 means invalid input or unreadable state.

`next` reports one of these phases:

- `uninitialized`: no state exists. Inspect existing plans and records, then run `init`.
- `legacy`: run `migrate`. From schema 2 it keeps the latest result per item and check, without changing whether that result is current, stale or failed. From schema 1 it adds the ledger and product context and keeps the existing records; re-enter tracked work with `item`, and record a receipt only after rerunning a check. Schema 1 migration refuses headings it cannot count, such as `## D1 · Title`: rename them to `## D-NNN · Title` in their order, add a line mapping old names to new, and run it again.
- `setup`: no app target is declared.
- `inventory`: no work item exists.
- `slice`: no item has passed every required check on every target. One item is active until one does.
- `expand`: a vertical slice is proven; checks or planned items remain.
- `maintain`: every active item passes against the current sources.

## The state directory

```text
.reflex/
  manifest.json           schema version, document paths, targets and their source globs
  product.md              the facts every target must agree on; hand-written
  ledger.json             items, resume notes and one line per current result; helper-written
  status.md               generated resumption and app parity, plus hand-written notes
  decisions.md            append-only decisions with IDs
  runs/<UTC-run-id>.md    one record per run, including interrupted runs
  evidence/               optional local artifacts, such as screenshots
```

Commit the directory with the change it describes. Separate sessions and sandboxes share only git, so uncommitted state is lost to the next run. Keep credentials, customer payloads and local secrets out of it. Store large video, traces and binaries in the project's artifact store and pass their durable URL to `receipt --evidence`.

## Product context

`product.md` is what keeps the surfaces one product. Record the [platform selection, core, page hierarchy and control exclusions](platforms-and-pages.md) before the first item. For older projects add missing sections without replacing the existing record. Keep it under about 100 lines. It records what the app is for, each target and whether it is required, the product's vocabulary, where user-visible strings, accessibility identifiers and design tokens are defined and how each target reads them, and the differences between targets that the user accepted. Give each of those one source that every target consumes or generates from. A value copied by hand into two targets will drift.

Build it from the code and the user's words, with the file or the quote each fact came from. Delete the `reflex:incomplete` line once it is true; `next` reports `product_context_incomplete` until then. The helper never rewrites this file.

## Targets and work items

Declare the core and only the selected hosts with their actual source globs. This example selects all three hosts for Swift. For Rust use the shared crate and its build inputs instead, and include the selected bindings in each host.

```sh
reflex_state.py target --repo <root> --name core --inputs 'Sources/AppCore/**' 'Package.swift'
reflex_state.py target --repo <root> --name web --inputs 'platforms/web/**' 'Sources/AppWeb/**'
reflex_state.py target --repo <root> --name ios --inputs 'platforms/apple/**'
reflex_state.py target --repo <root> --name android --inputs 'platforms/android/**' 'Sources/AppBridge/**'
```

For a scope change use `decide --supersedes`, update the page maps and run `next` after changing targets. Add or restore a platform with `target --name <host> --inputs <globs>`. To defer a selected host after a user decision, run `defer-target --name <host> --decision D-NNN` with the same `--repo`. This preserves the ledger and removes the host from active checks. Recheck restored hosts. Keep at least one selected host. Never defer an unavailable runner to clear a failure.

Include the façade, generated bindings' configuration and the shared journey tests in the target they affect. Globs decide staleness: a glob that is too narrow lets a result outlive the change that broke it, and one that is too wide reopens passes that nothing touched. Keep a shared journey's per-platform helpers in one file per platform, listed only in that platform's target, so editing the iOS helper does not make the web pass stale.

A work item is one feature or journey. Give it an acceptance result and list the behaviours a person can see or do, one short line each. Name the state each behaviour applies in, such as "after relaunch". A passing journey only proves the behaviours it asserts.

```sh
reflex_state.py item --repo <root> --title "Rename a record" --acceptance "The new title shows after relaunch" --behaviour "The editor starts with the current title" --behaviour "The new title shows after relaunch" --ui-id record.title --ui-id record.save --state active
reflex_state.py item --repo <root> --id F-001 --behaviour "A save error keeps the editor open"
```

- Items get stable IDs (`F-001`), and each item's behaviours get their own stable IDs (`B-001`, `B-002`). Cite both IDs when referring to a behaviour.
- Without listed behaviours, the acceptance text is the only behaviour and existing `<target>:journey` commands still work. Adding the first named behaviour replaces the acceptance-only cells with unchecked rows. Prior slice proof still counts when choosing the phase or activating another item, but it does not verify the new rows. A shared journey names the behaviour IDs it covers.
- Keep checks such as `core:unit` and `android:binding` per item. The helper requires `core:unit` when core is declared. For UI items follow [visual parity review](visual-parity-review.md) and set `--ui` before implementation. A UI ID, review specification or visual/motion requirement also enables independent visual checks for each selected host. Use `--motion` for transitions on all selected hosts. Use `--require` for other checks, such as `ios:store` for a real migration or `android:motion`. The kinds are unit, integration, binding, store, journey, visual and motion.
- `--ui-id` names an identifier every UI target must use. Define it once, in the core or in a file every target reads. `next` reports a target when the identifier appears in neither that target's sources nor the core's. Define an item's identifiers in its first core change; until then most of the attention list is `identifier-missing` noise.
- Adding an app target adds a cell for every behaviour. Dropping an item needs an accepted decision. Use a current user decision for a different behaviour or UI waiver. An assumption does not qualify. An app journey waiver still exempts that target's journey from the item's required checks; use `different` to cite a decision for one named behaviour rather than waive the whole journey.

## Receipts

For UI work register the stable per-item checklist, including the page map, fixture and reference versions, then commit it with the integration build. Keep variable run results out of this file. Add fixture files outside the state directory with `item --inputs` where relevant. Use `--ui` to backfill older UI items without identifiers or comparisons. An unmarked journey alone carries no claim of visual verification.

```sh
reflex_state.py item --repo . --id F-001 --ui --review-spec docs/reviews/F-001.md
# After independent review of the clean integration build, use the SHA returned by the reviewer.
reflex_state.py receipt --repo . --item F-001 --check web:visual --result passed \
  --implementer "$IMPLEMENTATION_THREAD" --reviewer "$REVIEW_THREAD" --revision "$REVIEWED_SHA" \
  --command "Compare compact and expanded captures against F-001" --executed 2 --failed 0 --skipped 0 \
  --environment "Chromium, production build" --evidence .reflex/evidence/F-001-web.png
```

For visual and motion passes the helper requires a clean Git checkout outside the state directory, matching full HEAD SHA, distinct nonblank identities, no skipped checks, and a nonempty local file or durable HTTP(S) link. Store fresh captures under `.reflex/evidence/` or in the artifact store. Compaction keeps local comparison evidence. Verify the actual reviewer, revision, content and URL accessibility yourself. The helper cannot authenticate people, inspect screenshots or fetch URLs. Record missing evidence as blocked.

New behaviour rows or a changed review specification reopen affected comparisons. Previous comparison passes lacking the required fields become stale. Existing core and journey passes retain their own input rules. A `different` result uses the user's decision or current confirmation. For UI work use an exact `decide --scope "F-001 web:journey B-001"` for a named behaviour, or `--scope "F-001 web:visual"` for a waiver. Omit the behaviour ID for an implicit journey. Superseding the decision or its confirmation reopens the affected exception. Keep technical decisions distinct from product approval.

A receipt records the latest result for an item-level check or for one behaviour on one app. For an app journey that asserts several behaviours, repeat `--behaviour` for the IDs it actually covers on that target. Omit the flag for an item with only its implicit acceptance behaviour.

```sh
reflex_state.py receipt --repo <root> --item F-001 --check android:journey --behaviour B-001 --behaviour B-002 --result present --command "pnpm e2e test --target android" --executed 4 --failed 0 --skipped 0 --environment "Pixel 9 API 36 emulator, arm64-v8a, Swift 6.3 Android SDK" --note "Debug build, synthetic records"
reflex_state.py receipt --repo <root> --item F-001 --check android:journey --behaviour B-003 --result missing --note "A save error dismissed the editor in the debug build"
```

- `present` for a behaviour and `passed` for a check need the exact command, at least one executed test and no failures. Record the executed, failed and skipped counts. The helper records the current commit and whether the tree is dirty. Zero discovered tests, a skipped target and a successful compile are not passes; record `blocked` with a `--note`.
- `failed` and `blocked` need a `--note` with the symptom and the smallest reproduction, or what blocks the check. A blocker explains missing evidence. It never becomes a pass.
- `missing` needs a `--note` saying how you established the absence. `different` needs `--decision D-NNN` for the accepted difference. With no result the cell reads `not-checked`; there is nothing to record. `missing` and `blocked` stay as recorded until replaced.
- A pass stores a digest of the target's sources, the core's sources and the item's acceptance text. When any of them change, the helper reports the pass as `stale` and the check must run again. A change to the core therefore reopens every target.
- Use `--evidence` for every passing visual or motion comparison and optionally for other checks. Give its repository-relative file path or durable URL. Editing or deleting a file named by a pass makes that pass stale.
- State the limits of a pass in `--note`: simulator or device, debug or release, which data was synthetic. Report states as the helper prints them. `not-run` and `stale` are never "probably fine".
- Recording again replaces the result on one line of `ledger.json`. Look in git history for earlier results.
- Record `--environment` that the project's setup script reproduces. A check that a second machine prepared by that setup cannot rerun, because a tool such as `zip` or `adb` was installed by hand, is weaker evidence than it looks.
- When a core change makes earlier items stale, rerun them once on the slice's final tree rather than after every intermediate change. The slice is not done until they pass.

### Compacting saved output

To remove saved output, run the command below with a `--keep` glob for each set of artifacts to retain. Quote repository-relative globs; `*` also matches `/`.

```sh
reflex_state.py compact-evidence --repo <root> --keep '*.png' --keep '*.mp4'
```

The command deletes receipt files that still match their recorded hashes and saves their original paths and SHA-256 hashes in `archived_evidence` for lookup in git history. It leaves missing or altered files and their receipts alone and reports them in `invalid`. It also preserves files matched by `--keep`, used as inputs or shared with a receipt it must keep. Review `unreferenced` before adding `--prune-unreferenced` to remove those files under `evidence/`; pass the same `--keep` globs when pruning.

## Decisions

Record a decision when a choice affects ownership, the public API, persistence, sync policy, build or distribution, verification, or a difference between targets. Routine edits belong in the run record.

```sh
reflex_state.py decide --repo <root> --title "Web reads records but does not edit them" --decision "..." --reason "..." --alternatives "Full editing: rejected because ..." --authority user --authority-ref "<the user's words>" --revisit "A user asks to edit on the web"
```

- Authority is `user` (quote their words), `source` (a file and line), `vendor` (a URL and access date), `experiment` (an evidence path) or `assumption`.
- Use `assumption` for a default chosen without asking. It is recorded as `assumed`, `next` lists it every run, and the final reply must name it. Turn it into an accepted decision with `--confirms D-NNN` and the user's words.
- Change a decision by appending a new one with `--supersedes D-NNN`. Never edit an earlier entry.
- A validation or rejection rule the core introduces, such as refusing to open details outside one page, is product behaviour. Record it, as an assumption unless the user chose it.
- A placement or layout chosen to suit a test device or driver limit is a difference between targets. Record it with the limit as its reason and the limit going away as its revisit condition, and reproduce the limit before a second feature is shaped around it.
- Keep an accepted decision when this run merely lacks the tools to reproduce its evidence. Missing access is a blocker to record, not a reason to choose a new architecture.
- State which behaviour was observed in this app and which is only documented by a vendor.

## Handoff

For each item you worked on, replace its resume note so the next session does not need to reconstruct progress from runs. Say where the item stands, the next step and what blocks it, if anything. Omit `--blocker` to clear an earlier blocker.

```sh
reflex_state.py resume-note --repo <root> --item F-001 --status "Rename survives relaunch on both apps" --next "Keep the editor open after an Android save error and rerun B-003" --blocker "Waiting for the service error fixture"
```

Before `finish`, the run record must say:

- `Did`: what changed, with item and decision IDs and paths.
- `Not done`: every unfinished part of the selected scope, unresolved failure and required check that did not run.
- `Next action`: a command or procedure, its target and the result that would accept it. Write `None` only when nothing remains.

Choose the outcome honestly. `complete` means this run's scope is closed, not that the app is finished, and the helper refuses it while a check this run recorded still fails. Correct an earlier run by adding a dated addendum to its record, never by rewriting it.

In the final reply, state the outcome, what was verified on which target, what is not done, each assumed decision, and the next action, in plain words. An ID or a path alone does not tell the user what remains.

## Adopting existing records

Before `init`, look for existing plans, architecture decisions and validation documents. Adopt them with `init --status-doc docs/port-status.md --decisions-doc docs/architecture-decisions.md` so the project keeps one of each. The helper adds its generated block to an adopted status document and leaves the rest alone. Entries in an adopted decisions document count only when they use the `## D-NNN · Title` heading that `decide` writes. `decide` refuses while the file holds other `## D` headings, so rename them first. Pass `--state-dir` on every command when the project keeps state somewhere other than `.reflex`.

## Several repositories or workers

In Amp use [one coordinator and separate implementation threads](amp-threads.md).

- When the Apple and Android apps live in separate repositories, keep one state directory in the repository that owns the core. Record the other repository's URL, revision and the consumed artifact version in each receipt's `--environment`, and put a pointer to the state directory in the other repository's guidance file.
- The helper does not lock. One coordinator runs `start`, `receipt` and `finish` and allocates item and decision IDs with `item` and `decide` on the common base. If branches already exist, bring in those records before citing their IDs. Independent allocations on sibling branches can give different records the same ID, even with one coordinator.
- Ask workers to report the exact command, outcome, executed, failed and skipped counts, commit, environment and limits for their final check. Do not give workers a drop directory for raw output. Ask for a durable URL or a repository-relative path when an artifact needs review.
- Keep independent host PRs based on their common base. When one host depends on unmerged work, base its PR on that dependency. Combine the host branches on a separate integration branch, rerun the required checks on that tree and record the final receipts there. Do not merge unrelated siblings into a host PR to collect evidence or hand-merge `ledger.json`.
- Before recording a worker's pass, rerun each check the coordinator can reach and read the worker's diff against its brief, not only its report. Record the coordinator's result and explain any difference from the worker's report without saving either raw output.
- Start each slice with a core-only task. Ask it to list the item's observable behaviours, the exact public additions every façade must map and each rule it adds with its reason. Brief the hosts from that report. A host that adds a behaviour outside the list reports it so the coordinator adds a row. Feed workarounds the hosts made in the previous slice into the core task.
- In worker briefs: report at the end of every turn, including one that ends on a plan or a question, so silence means still working. Stop before changing build or distribution settings (device families, orientations, deployment targets, entitlements); propose them for a decision. When replacing system chrome, list the controls each replaced bar hosted and where each went. Report, do not work around, each place a core rejection fires.
- When assigning journey repairs, ask the worker to identify the user-facing defect for any proposed app change. Keep driver workarounds in the test helper. Before accepting the repair, check the host diff and the interaction between action and result for delays, automation-only paths or removed behaviour, even if the journey passes.
- Give a shared test file one owner. The owner pushes it early with a per-platform helper whose branches throw an error stating each platform's contract until filled; other workers fill only their own branch, and nobody commits a call for another platform that nobody has run. Review the journey before other targets build against it.

## Limits of the helper

It records that a check ran and detects when its inputs changed. It does not run checks, judge whether a test asserts the acceptance result, or read the evidence. Read the actual output before recording a pass.
