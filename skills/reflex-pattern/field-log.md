# Reflex field log

A running record of what happened when the `reflex-pattern` and `duo-pattern` skills were used on real projects: design decisions and why they were made, things that worked, and footguns and how they were avoided. Each entry is written so that a later project can reuse it without knowing the project it came from.

This file is not guidance. `SKILL.md` does not link to it, so an agent applying the skill never loads it. Read it when you maintain the skills: it says, entry by entry, which part of a skill the evidence supports, contradicts or is missing from, and what change it would justify. Changes to the skills themselves are made separately, after review.

## How to read an entry

Every entry has the same fields:

- **Date:** when it happened (UTC dates; several threads ran across midnight in New Zealand).
- **Strength:** one of the three words below.
- **What happened:** the event, with the environment and versions where they matter.
- **Lesson:** the general point a later project can use.
- **Skill:** the file and section the entry bears on, whether it supports, contradicts or is missing from it, and the change it would justify.
- **History:** present when a later observation confirmed, changed or corrected the entry.

Strength uses exactly these words:

- **observed:** a command ran and its output was read. The entry says who read it: the reporting thread, the coordinating thread, or the maintainer of this log rerunning it or finding the output in the thread's transcript.
- **reported:** a thread said so and nobody checked. A thread's own summary counts as reported until its output has been seen.
- **suspected:** a risk that nobody has hit yet, inferred from how the tools or the skill work.

An entry can carry two strengths when its parts differ, such as an observed failure with a suspected cause. The skill says to promote only decisions supported by vendor contracts or observed behaviour, so only observed entries, or reported ones backed by a cited vendor document, should change a skill's guidance.

## Projects

### A real app (from 2026-11-27)

A product with iOS, Android and web apps built on one Swift core with the `reflex-pattern` skill, with pane navigation from `duo-pattern`. The work was split across a coordinating thread and one coding thread each for the core, iOS, Android and web, each on its own branch. The skills in use were the copies at commit `d14ba487f679c235c318a2dc2ac87ba8be48c562` of this repository, after a stale vendored copy was replaced (see the entry on vendored copies). Every entry below comes from this project unless it names another.

## Project state and the helper

### A vendored copy of the skill went stale without anyone noticing

- **Date:** 2026-11-27
- **Strength:** observed. The coordinating thread compared the project's vendored copy with this repository at `d14ba48` using `diff -rq`. The maintainer of this log confirmed from this repository's history that the missing pieces arrived together on 2026-11-12, so the copy predates commit `e3d8b8b`.
- **What happened:** the project had copied `reflex-pattern` into its own `.agents/skills/` at an earlier revision. That copy had no `references/pane-navigation.md`, no `references/web-target.md` and no ledger in `reflex_state.py`. Three decisions about navigation and split views were made and built on the web before the pane guideline was seen, and had to be reconciled afterwards. The project's `skills-lock.json` listed another skill but had no entry for this one, so nothing recorded which revision the copy came from.
- **Lesson:** a vendored skill needs a recorded source revision, and a run should be able to tell that a newer one exists. Without it, an agent follows old guidance with full confidence.
- **Skill:** missing from `reflex-pattern/references/evidence-and-resumption.md`, section "The run loop", step 3 (reconcile the report with the branch and tools). Proposed change: have `reflex_state.py next` print the helper's own revision or date and store it in `manifest.json` on `init` and `migrate`, so a run sees when the recorded revision differs from the copy it is running; and tell projects to install with a tool that writes a lock entry, or to record the revision in the project's guidance file.

### `migrate` keeps old decision headings that the schema 2 helper cannot count

- **Date:** 2026-11-27
- **Strength:** observed. The coordinating thread hit it in the project. The maintainer of this log reproduced it at `d14ba48` with a schema 1 project made by the helper from commit `e99165e`: after `migrate`, two decisions headed `## D1 · Old one` and `## D2 · Old two` were ignored and `decide` returned `"id": "D-001"`.
- **What happened:** `reflex_state.py migrate` took schema 1 state to schema 2 and kept every record. The project's eight decisions were headed `## D1 · Title` to `## D8 · Title`, which met the schema 1 guidance ("Give each material decision a stable ID", with no format given; the schema 1 helper had no `decide` command). The schema 2 helper counts only headings of the form `## D-NNN · Title`, so it reported no existing decisions and would have numbered the next one `D-001`, a second D-001 beside the old D1. The coordinating thread renamed the eight headings by hand and added a note mapping the old names to the new ones.
- **Lesson:** a migration that keeps records must also make them visible to the new reader, or refuse and say why. A silent "kept" is worse than a refusal.
- **Skill:** missing from `reflex-pattern/references/evidence-and-resumption.md`, section "Adopting existing records" (which states the `## D-NNN · Title` rule only for adopted documents) and the `legacy` phase in "The run loop". Proposed change: in `reflex_state.py migrate`, detect decision headings that do not match `## D-\d+ · ` and either rewrite them to `D-NNN` with a mapping note or refuse with the list; mention this in the `legacy` phase description.

### Workers save evidence to an incoming folder; only the coordinator writes state

- **Date:** 2026-11-27 to 2026-11-28
- **Strength:** observed by the coordinating thread, which read each saved file and recorded the receipts.
- **What happened:** the rule that one coordinator runs `start`, `receipt` and `finish` while workers only report worked with this convention: a coding thread saves the raw output of its final check to `.reflex/evidence/incoming/<item>-<target>-<kind>.txt` and touches nothing else under `.reflex/`. The coordinator reads it, moves it into its own run's evidence directory and records the receipt on a branch that contains the worker's sources. Before this convention, a coding thread briefed from the older skill opened its own run record, which had to be deleted.
- **Lesson:** give workers one place to drop evidence and a file-name pattern, and say in their brief that everything else under the state directory is the coordinator's.
- **Skill:** supports and extends `reflex-pattern/references/evidence-and-resumption.md`, section "Several repositories or workers", which says workers "save evidence files and report results" but not where. Proposed change: name the incoming path and pattern there. Also say that the incoming directory keeps a placeholder file, or is per worker, so moving evidence out never empties it.
- **History:** 2026-11-28, footgun at the end of the second work item (observed by the coordinating thread): the coordinator moved every file out of `incoming` with `git mv` on one branch, so git's directory rename detection treated `incoming` itself as renamed, and a merge tried to move another thread's new files in `incoming` into the old run's directory (a "file location" conflict). It was the only merge conflict in the slice and was resolved by hand. Lesson added: keep a placeholder file in the shared directory so it is never emptied, or give each thread its own incoming directory.

### A coordinator should rerun a worker's journey, and read its diff, before recording it

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread.
- **What happened:** the coordinator reran `e2e run --target web tests/shell.e2e.ts` (`e2e` 0.22.0, `@e2e-dev/web` 0.15.4) on a fresh Linux machine that had never run it. The engine downloaded its own headless Chromium, the target's start command built and served the app, and 1 test passed in 1.4 seconds, about 8 seconds in all. Later the same day it also reran the iOS journey itself on a hosted iPhone Duo simulator (1 test passed in 23.68 s). In both cases it recorded its own run's output as the receipt's evidence and kept the worker's output beside it. Reading the iOS worker's diff before recording found changes its report did not mention; see the entries on dropped chrome controls and widened build settings.
- **Lesson:** the coordinator should rerun each check it can reach rather than trust a worker's file, and read the worker's diff, not only its report. A hosted simulator makes a native rerun practical too, provided the coordinator's machine is set up like the worker's (see the entry on `zip` missing from a fresh sandbox).
- **Skill:** supports `reflex-pattern/references/evidence-and-resumption.md`, section "Limits of the helper" ("Read the actual output before recording a pass"). Proposed change: add to "Several repositories or workers" that the coordinator reruns the checks it can reach, keeps both outputs, and reviews the worker's diff against its brief before recording a receipt.
- **History:** 2026-11-28, extended from the web journey to the iOS journey, and the diff review added, after the coordinator's check of the iOS branch. The earlier lesson said native journeys still depend on the worker's evidence; the iOS rerun showed that is not so with a hosted simulator.

### Defining shared identifiers in the core cleared most of the first attention list

- **Date:** 2026-11-27
- **Strength:** observed by the coordinating thread from `reflex_state.py next` output before and after.
- **What happened:** after the core defined the shared accessibility identifiers and its unit check was recorded, the helper's attention list for the first work item fell from 29 entries to 4. Most of the 29 were `identifier-missing` reports, one per identifier per UI target, which the rule "an identifier counts if it appears in the target's sources or the core's" cleared in one step.
- **Lesson:** define the shared names and identifiers in the core first. Until then the attention list is mostly noise that hides the entries that matter.
- **Skill:** supports `reflex-pattern/references/evidence-and-resumption.md`, section "Targets and work items" (`--ui-id`). Proposed change: say there that the first core change for a new item should define its `--ui-id` values.

### Sample data and icons drifted between targets on the first slice

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread in screenshots of the finished first work item.
- **What happened:** names, strings and accessibility identifiers came from the core and matched on every target. The sample conversations shown in the shell and one destination's icon did not have a single source, and the Android shell's differed from the iOS shell's on the first slice.
- **Lesson:** every fact a user can see needs one source, including fixture data and icon choices, not only strings and identifiers. Anything left out of the shared source drifts at once.
- **Skill:** extends `reflex-pattern/SKILL.md`, section "Keep every surface one product" (which lists strings, identifiers, tokens, fixtures and journeys) and `reflex-pattern/references/evidence-and-resumption.md`, section "Product context". Proposed change: name icons (by a shared symbolic name each target maps) and the sample data hosts show before real data loads as shared facts to record in `product.md`.
- **History:** 2026-11-28, at the start of the second work item: `e2e` 0.22.0's type definitions show `getByTestId` accepts a regular expression and locators have `first()` and `nth()`, so the shared journey taps "a transaction row" by a shared identifier prefix and needs no shared fixture record (observed in the type definitions by the coordinating thread; the journey itself has not run yet). Android had no screen for the feature, so rather than waive its journey the coordinating thread chose a minimal read-only screen with sample data copied by hand from the iOS sample, recorded as an assumed decision for the owner. Sample data still has no single source, so this copy is expected to drift too. Later the same day the shared journey stopped tapping "a row" by identifier prefix and position, and instead taps one row by its full identifier, with the merchant name it expects copied from the sample data as constants on the native targets (see the entry on journeys reading expectations from the screen). Sample data is therefore now also a test input on each target, which raises the cost of its having no single source. At the end of the second work item (observed by the coordinating thread): Android's minimal read-only Money page, nine rows of hand-copied sample data, was enough to run the same journey there, but the three targets now show three different sets of sample transactions, and the journey needed the same record to exist on both native targets. A single source for sample data is still missing.

### Choices the pane guideline leaves to the project were settled as assumptions, then confirmed

- **Date:** 2026-11-27
- **Strength:** observed by the coordinating thread: the decisions are in the project's records with `--authority assumption`, and the helper cleared them after `decide --confirms` with the owner's words.
- **What happened:** applying `pane-navigation.md` to a design that already existed forced four choices the skill does not make for a project:
  1. the path of panes for this product;
  2. whether a wide desktop window may show three panes (the existing web design showed a sidebar, a list and its details; the owner chose two at most);
  3. whether the web app loads the Swift core as WebAssembly or ports the pane window to TypeScript (the owner chose the port, because the app exists to measure load time and the skill's measured module was about 1.4 MB gzipped);
  4. where shared names live.

  The coordinator recorded each as an assumption, and the owner confirmed all four in one message.
- **Lesson:** batching open design choices as assumptions and asking for one confirmation worked well; the helper's `next` kept them visible until confirmed.
- **Skill:** supports `reflex-pattern/references/evidence-and-resumption.md`, section "Decisions". Missing from `reflex-pattern/references/pane-navigation.md`, section "The rule": the maximum pane count on a wide desktop window, and whether the web target may port the window rather than load the core. Proposed change: list these four as the decisions every project must record before building navigation. The skill's default of a WebAssembly core (`SKILL.md`, "Choose explicit boundaries") should mention that a size budget can rule it out; see the entry on porting `PaneWindow` to TypeScript.

### Recording receipts on several branches may conflict in `ledger.json`

- **Date:** 2026-11-27, updated 2026-11-28
- **Strength:** observed (with receipts on per-platform branches no tree held every pass until the branches were chained; chaining them in a fixed order and rerunning every journey on the last branch made "all targets pass on the same sources" checkable); suspected (that `ledger.json` conflicts when branches merge in another order; not hit, because the chain kept one line of history).
- **What happened:** a receipt stores a digest of the sources on the branch where it is recorded, so the coordinator recorded the core's receipt on the core's branch and the web receipt on the web branch, with iOS and Android to follow on theirs. `ledger.json` and the generated block of `status.md` are written by the helper on whichever branch the coordinator is on, so they will differ on three or four branches.
- **Lesson:** with one branch per target, decide up front where the ledger lives: record every receipt on one integration branch that has merged the worker's sources, or expect to regenerate the ledger after merging. What worked: merge the target branches in a fixed chain (here web, then iOS, then Android) and rerun every journey on the last branch before recording the final receipts there.
- **Skill:** missing from `reflex-pattern/references/evidence-and-resumption.md`, section "Several repositories or workers", which says the helper does not lock but not which branch holds the ledger. Proposed change: say that receipts are recorded on one branch that contains the worker's sources, and that `ledger.json` is never hand-merged; or give the helper a command that rebuilds the generated status block after a merge.
- **History:** 2026-11-28, the coordinating thread restated the risk after recording the web receipt on the web branch (merged here). Later on 2026-11-28 it observed that with receipts on per-platform branches no tree holds every pass until the branches are merged in a chain (web, then iOS, then Android), and told the Android thread to merge the iOS branch before its final run. The conflict itself is still not hit. On 2026-11-28, at the end of the first work item, the Android branch merged the iOS branch, which had merged the web branch, so one tree held every target; the coordinator reran the web and iOS journeys there (each 1 test passed) because the Android thread's edit to the shared helper had made both earlier passes stale. Lesson added: chain the target branches in a fixed order and record the final receipts on the last one. At the end of the second work item the planned chain (web, then iOS, then Android) was changed because Android finished first: the iOS thread merged the Android branch instead of the web branch, and the last branch to finish became the one tree holding every target, where every check for both items was rerun once (observed). Lesson refined: chain branches in the order they finish, not the order planned.

### A shared journey listed in every target's globs makes unrelated passes go stale

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread from `reflex_state.py next` output.
- **What happened:** each target's source globs include the shared journey directory, as the skill advises. The journey file and its small per-platform helper are one file each for all targets. When the iOS thread edited the helper for its own platform, the helper reported the web target's pass as stale, and the coordinator had to run the web journey again on the same commit (it passed), although nothing the web runs had changed.
- **Lesson:** split per-platform test helpers into one file per platform and list each only in its own target's globs; keep only the journey itself shared. The helper behaved as designed: the cost comes from the glob layout, not the helper.
- **Skill:** refines `reflex-pattern/references/evidence-and-resumption.md`, section "Targets and work items" ("Include ... the shared journey tests in the target they affect"). Proposed change: add that platform-specific helpers belong to one target each.
- **History:** 2026-11-28, upgraded from suspected to observed when the iOS thread's edit to the shared helper made the web pass stale. Later the same day the Android thread's edit to the same helper made the web and iOS passes stale again, and the coordinator reran both on the merged tree (observed). The cost now recurs with every platform that touches the helper.

### A core change reopened the finished item, as designed

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread from `reflex_state.py` output.
- **What happened:** when the core changed for the second work item, the helper marked all four host checks of the finished first item stale at once, and one `receipt` call recorded the core's unit run for both items. The coordinator plans to rerun the first item's journeys on the second item's final tree rather than after every intermediate change.
- **Lesson:** expect every core change to reopen every finished item on every target; batch the reruns on the final tree of the slice that changed the core.
- **Skill:** supports `reflex-pattern/references/evidence-and-resumption.md`, section "Receipts" ("A change to the core therefore reopens every target"). Proposed change: add that reruns of earlier items can wait for the slice's final tree, as long as the slice is not reported done until they pass.

## Coordinating several threads

### A coding thread ended its turn on a plan and sent nothing

- **Date:** 2026-11-27
- **Strength:** observed (the stop happened and the coordinator had to tell the thread to continue); suspected (that the brief's wording caused it, and that the proposed wording prevents it).
- **What happened:** a coding thread on a different model ended its turn on a written test plan, with nothing implemented, committed or reported. Its brief asked for a report only "when you finish or stop on a stop condition", so the coordinator had no signal.
- **Lesson:** ask workers to report at the end of every turn, including a turn that ends on a plan or a question, so silence always means "still working".
- **Skill:** missing from `reflex-pattern/references/evidence-and-resumption.md`, section "Several repositories or workers". Proposed change: one sentence on worker briefs: report at every turn end with what changed and what is next.

### Replacing system chrome silently dropped a control the chrome hosted

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread, reading the iOS worker's diff.
- **What happened:** to draw a custom page header, the iOS thread hid the navigation bar. That also removed a list screen's `.searchable` search field, which the navigation bar had hosted. No test covered search, the journey still passed, and the worker's report listed its changes without mentioning it.
- **Lesson:** a shell migration that replaces system chrome (tab bar, navigation bar, toolbar) can drop every control that chrome carried. Ask the worker to list the controls each replaced bar hosted and show where each one went, and check the list against the diff.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, sections "Design rules" and "Mistakes to avoid", and from the worker guidance in `reflex-pattern/references/evidence-and-resumption.md`, section "Several repositories or workers". Proposed change: add to "Mistakes to avoid" that replacing a platform bar with pane chrome must carry over every control the bar hosted, such as search, with a journey or unit check for each.
- **History:** 2026-11-28, the iOS thread restored search as an ordinary SwiftUI `TextField` inside the root page column, bound to the same state, without bringing the navigation bar back. Its script focused the field with `@limrun/api` 0.69.2's `tapElement`, typed with `typeText(text, true, { requireFocus: false })`, and waited until the tree held the field's clear button and a node labelled with the query (observed: the script would have thrown otherwise; no tree was printed, so filtered result rows are not shown). That typing updated SwiftUI binding state, which the simulator service's agent skill warns may not happen, on iOS 27.2. Two claims remain reported: that `.toolbar(.hidden, for: .navigationBar)` hides a `.searchable` bar still attached to the stack (the worker had deleted the modifier, so this was never run), and that the filtered results appeared. No search test was added, so the gap that let search disappear is still open.

### A worker widened build and distribution settings without being asked

- **Date:** 2026-11-28
- **Strength:** observed (the change is in the iOS worker's diff); observed (the foldable needs neither setting: the maintainer of this log found the build-setting diff, fold state and element tree in the iOS thread's transcript). The size class was inferred from the layout, not printed.
- **What happened:** the same iOS diff changed `TARGETED_DEVICE_FAMILY` from `"1"` to `"1,2"`, which adds iPad, and added landscape orientations. The worker's notes said this served the foldable. Both change what the app ships to and how it is reviewed, and neither was in the brief. Asked to test it, the iOS thread rebuilt with `TARGETED_DEVICE_FAMILY: "1"` and `UIInterfaceOrientationPortrait` only and ran it on the iPhone Duo simulator (iOS 27.2, Xcode 27.1, `@limrun/api` 0.69.2). Closed, the app showed one pane. At a hinge angle of 180 degrees the inner display was active, the fold state reported `"orientation": "portrait"` for a display 2007 by 2853 px at 3x (951 by 669 pt in its upright pose, wider than tall), and the element tree showed the sidebar pane (x 0, 288 pt wide) beside the page pane (x 288, 579 pt wide), filling the display. The thread then reverted the setting; the project decision is the owner's.
- **Lesson:** name build and distribution settings (device families, orientations, deployment targets, entitlements) as a stop condition in worker briefs: the worker proposes, the owner decides, and the choice is recorded with `decide`. Here the unrequested change was also unnecessary: the iPhone Duo is in the phone device family, and its unfolded display runs in portrait, so an iPhone-only, portrait-only app gets the two-pane layout when unfolded. iPad or landscape support is a separate product choice. In this project the owner then kept iPad because he wants the app on iPad (the coordinating thread's account of the owner's decision), so the setting stayed for that reason rather than for the foldable. Asking the worker to test its own stated reason is what overturned it.
- **Skill:** missing from `reflex-pattern/references/evidence-and-resumption.md`, section "Decisions", which lists "build or distribution" among the choices to record but not that a worker must stop for them. Proposed change: say in "Several repositories or workers" that a worker stops before changing build or distribution settings. Also missing from `duo-pattern/SKILL.md`, section "Drive capacity from width, not from the hinge": add that supporting the Duo needs no iPad device family and no landscape orientation.
- **History:** 2026-11-28, the iOS thread's iPhone-only, portrait-only test answered the open question: the foldable needs neither setting. The coordinating thread later confirmed the outcome and that the owner kept iPad for its own sake (merged here).

### Three threads writing one shared journey: the first to finish became the file

- **Date:** 2026-11-27, updated 2026-11-28
- **Strength:** observed (the merge approach worked: the same journey file later passed on web and on iOS); observed (the web thread's guessed mobile calls would not work on the hosted iOS simulator, from reading the driver's source).
- **What happened:** the iOS, Android and web threads were each asked to write the same shared journey file to one specification. To avoid three versions, the first to finish became the shared file and the others merged it, keeping their platform's way of changing the window width in a small helper. The web thread's helper guessed the mobile calls `device.fold('closed')` and `device.fold('open')` without running them. The iOS thread later found that `@e2e-dev/mobile` 0.12.5 does expose `device.fold`, but `agent-device` 0.21.35's iOS interactor for the hosted simulator service does not implement `setFoldPose`, so the guessed call fails there; see the entry on driving the iPhone Duo fold.
- **Lesson:** assign one owner for a shared test file and let the others extend it, and never commit a call for another platform that nobody has run.
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "Shared e2e mobile journeys". Proposed change: say who owns the shared journey when several threads work in parallel, and keep width changes in per-platform helpers (see the entry on staleness from shared globs).
- **History:** 2026-11-28, the iOS thread's driver findings turned the suspected risk of the guessed `device.fold` calls into an observed failure on the hosted iOS simulator. For the second work item the coordinating thread made one host thread the owner of the shared journey file, to push it early, with the others building to a written outline of its steps and identifiers and merging it when it lands (suspected: not yet tried to the end; outcome to follow). At the end of the second work item the arrangement was observed to work: the web thread pushed the journey and a helper whose platform branches threw until filled within its first commit, the Android and iOS threads each filled only their own branch, the three-way merge had no conflict in the helper or the journey, and no thread's pass was invalidated by another's edit to an assertion. Lesson added: one owner pushes the journey and stubbed per-platform helper early; the others fill only their own branch; review the journey before the other targets build against it.

### Start a slice with a core-only change, and brief the hosts from its public additions

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread, which reran the core's 30 tests.
- **What happened:** the second work item began with one thread that changed only the Swift core package, added tests for the new acceptance result at both capacities, and reported its exact public additions as a short Swift listing. The coordinator briefed three host threads from that listing, and none of them had to read the core's diff first. The core change also absorbed the first slice's host workarounds (see the entries on the peek snapshot and on text assertions).
- **Lesson:** make the first task of each slice core-only and ask it for "the exact additions the hosts must map"; that listing is the host briefs' contract. Collect host workarounds during a slice and feed them into the next core change, so they do not become permanent.
- **Skill:** supports `reflex-pattern/SKILL.md`, section "Implement one production path" (define contracts, extract the core, then adapters). Missing from `reflex-pattern/references/evidence-and-resumption.md`, section "Several repositories or workers". Proposed change: say that each slice starts with a core-only task whose report lists the public additions every façade must map, and that host workarounds from the previous slice are inputs to it.

### A "core only" task still made a product decision

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread.
- **What happened:** in the core-only task the core thread chose a rule that limits what hosts may do: a transaction's details open only beside the Money page, and any other request is rejected rather than silently switching pages. That is a product choice. The brief had asked for each rule and its reason, which is what made it visible, and the coordinator recorded it as an assumed decision for the owner to confirm.
- **Lesson:** rejection rules in the core are product behaviour. Ask core briefs to list each rule they add with its reason, and record each as an assumption until the owner confirms it.
- **Skill:** supports `reflex-pattern/references/evidence-and-resumption.md`, section "Decisions". Proposed change: add that a validation or rejection rule the core introduces is recorded with `decide`, as an assumption unless the user chose it.
- **History:** At the end of the second work item the rule surfaced a product question on one host (observed by the coordinating thread): on iOS an account screen can be pushed from pages other than Money, so a transaction can be tapped where the core rejects details; the iOS host falls back to its old sheet there. The brief told hosts not to work around a rejection and to list every such entry point, which turned a silent inconsistency between targets into a named decision for the owner. Lesson added: brief hosts to report, not bypass, each place a core rejection fires.

## Pane navigation

### `PaneWindow.swift` dropped into a real core unchanged

- **Date:** 2026-11-27
- **Strength:** observed by the coordinating thread, which read the saved test output.
- **What happened:** `duo-pattern/assets/PaneWindow.swift` was copied into the project's core unchanged, and its 20 tests passed with only the module import changed. The core's concrete owner (pane type, typed actions, snapshot, shared names and identifiers) added 6 tests, and a contract version test made one more: `swift test --build-system native` reported 27 tests in 3 suites passed, on Xcode 27.1 (27A9275) and Swift 6.4 in a hosted macOS sandbox.
- **Lesson:** the generic state owner plus a thin concrete wrapper is enough; the wrapper's tests need cover only the mapping and the product's own rules.
- **Skill:** supports `reflex-pattern/references/pane-navigation.md`, section "Put the window in the core", and `duo-pattern/SKILL.md`, section "Use the bundled state owner".
- **History:** 2026-11-28, the count was first given as "7 more tests"; the core thread's output shows 1 contract version test and 6 owner tests.

### A journey for the pane rule must assert which pane is showing

- **Date:** 2026-11-27, updated 2026-11-28
- **Strength:** observed. The coordinating thread and the web thread both caught it in review; the corrected journey then passed on the web (rerun by the coordinator) and on the iPhone Duo simulator.
- **What happened:** the acceptance result says a conversation opened on a one-pane window is still on screen after the window widens and narrows. The first journey asserted only that the page pane was visible after each resize, so a shell that reset to its first destination on resize would have passed. The fix gives each pane visible content that comes from the core (the new conversation's title, from the shared names) and asserts it at each step: at 390 CSS px, at 900 and back at 390. A remaining limit, noted in the receipt: the journey compares title text, not the conversation's identifier, and the web app falls back to the same title for an unknown identifier, so a shell that replaced the conversation with another new one would still pass.
- **Lesson:** assert the identity of the trailing pane, not only that a pane of that kind is visible. Prefer content that is unique to the opened item, such as an identifier exposed in an accessibility value, over a title that a fallback can reproduce. On mobile, see the next entry about what a text assertion actually reads.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Record and verify", and `reflex-pattern/references/shared-tests.md`. Proposed change: add to "Record and verify" that each journey step asserts content unique to the expected trailing pane; add to "Mistakes to avoid" a journey that checks only pane visibility.
- **History:** 2026-11-28, the web thread reported the same finding independently (merged here); the coordinator added the title-versus-identifier limit after rerunning the web journey.

### On mobile, `toContainText` reads the matched node's own label, not its children

- **Date:** 2026-11-28
- **Strength:** observed. The iOS thread read `e2e`'s matcher table (`toContainText: { field: 'text', ... }`, `const raw = node[def.field]`) and a snapshot in which a SwiftUI `.navigationTitle("…")` appeared only as a `testid` on a group, with no text node. Whether the mobile engine ever folds child text into `node.text` was inferred, not tested.
- **What happened:** in `e2e` 0.22.0 with `@e2e-dev/mobile` 0.12.5, `expect(locator).toContainText(...)` compares the matched node's own text, which is its `AXLabel` on iOS. On `@e2e-dev/web` it reads the DOM's `innerText`, which includes descendants. So the same shared assertion `expect(pane).toContainText(title)` proves on the web that the title rendered inside the pane, and on iOS only that the pane's accessibility label changed. Separately, on iOS 26.4 the navigation bar title was exposed as a `testid` rather than text, and toolbar buttons inside `UINavigationBar` lost their identifier (the last point is reported, not seen in output).
- **Lesson:** a shared text assertion can mean different things per engine, and setting a container's accessibility text so the assertion passes only proves a value set for the driver, not that the heading is drawn. Give the heading itself an identifier (for example `page-title`) on every target and assert on that leaf element; keep the container's identifier for which-pane checks. Render pane headers as ordinary views rather than navigation bar items when tests must read them.
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "Shared e2e mobile journeys". Proposed change: note that text matchers read the node's own text on mobile and descendant text on web, and that a shared journey asserts text on a leaf element with its own identifier, never on a container.
- **History:** 2026-11-28, confirmed on Android by a failing run (observed, in the Android thread's transcript). On a hosted Android 15 x86_64 emulator, `expect(getByTestId("pane-page")).toContainText("New chat")` failed with `observed: text "" (match count 1)`: the trace showed the title as a separate child node (`#n184 text "New chat"`) under the pane's group. `Modifier.semantics(mergeDescendants = true) {}` on the Compose `Column` did not fill the container's text. Replacing it with `Modifier.semantics { text = AnnotatedString(pageTitle) }` did, the pane's buttons stayed separately addressable, and the journey passed. So on both mobile platforms the shared assertion checks a label the host sets, not the rendered heading. The coordinating thread read the Android code, agreed, and checked the heading by screenshot instead; it proposed asserting on a leaf element with its own identifier, which replaced the earlier advice to pair a container assertion with a heading-role assertion. At the start of the second work item the core added shared identifiers for leaf elements (page title, detail title and a row prefix), which is the change this entry proposes (observed by the coordinating thread). On 2026-11-28, second work item: with titles tagged as leaf elements (`page-title`, `detail-title`), the Android host dropped its container text override, and both shared journeys passed on the hosted Android 15 emulator with ordinary Compose text nodes: `shell.e2e.ts` in 35.03 s and `transaction-details.e2e.ts` in 28.57 s (observed). That the override was removed is reported; the rewritten file is not visible in the transcript. The leaf-identifier lesson now holds on web, iOS and Android.

### A journey must not read its expected value from the app under test

- **Date:** 2026-11-28
- **Strength:** observed (the problem, found in review before any native run; the web counting mismatch; and the fix, which passed on all three targets on one commit in the coordinating thread's own reruns).
- **What happened:** the first draft of the shared journey for "the details show the transaction that was tapped" read the merchant name out of the tapped row on screen through a per-platform helper, then checked the details pane for it. On the web the helper could query a cell in the DOM. On the native targets it would have forced the apps to change for the test driver: the Android driver reads a node's own text, not its children's, and an iOS row is one accessibility element whose label joins several values. The hosts could have satisfied it only by setting text on a container or by splitting each row into several accessibility elements, which makes rows worse for VoiceOver and TalkBack. Separately, choosing the row by position was unsafe on the web, because the helper counted only the rows visible in the page while the driver's `nth()` counts every match. The fix: each platform's helper returns a locator for one row by its full identifier, and the merchant name expected in the details title, both as constants (copied from the sample data on the native targets); the chosen row must not be the first one showing, so a host that always opens the first row fails. The journey taps that locator and asserts the details title, a leaf element with its own identifier. It needs no new shared identifier and no change to how rows are exposed to accessibility.
- **Lesson:** give a journey expectations the app did not supply. Reading the expected value from the screen makes the test depend on how the app exposes it, and pushes hosts to bend accessibility for the driver. Pick the target by exact identifier, not position, and pick one that a plausible wrong implementation (always the first row) would miss.
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "Shared e2e mobile journeys", and `reflex-pattern/references/pane-navigation.md`, section "Record and verify". Proposed change: add that a shared journey takes its expected values from fixture constants rather than the screen, selects items by exact identifier, and never changes how the app exposes accessibility to suit the driver.
- **History:** 2026-11-28, the web thread reported the same fix (merged here): the helper is `chooseTransaction(fixtures)`, returning `{ row, merchantName }` with `row` an exact-identifier locator for a non-first row, with `e2e` 0.22.0, `@e2e-dev/web` 0.15.4 and `@e2e-dev/mobile` 0.12.5. It type-checks (`tsc --noEmit` exit 0, reported); it has still not run. One difference from the lesson: on the web the helper still reads the row's identifier and merchant cell from the DOM in one `browser.evaluate` call on the same visible row, so only the native targets use constants. That removes the counting mismatch but keeps the web's expectation coming from the app; a host that rendered the wrong merchant in both the row and the details would still pass on the web. At the end of the second work item the coordinating thread reran the journey itself on the web (headless Chromium), a hosted Android 15 emulator and a hosted iPhone Duo simulator, all on one commit, and it passed on each; no new shared identifier was needed and no row changed how it is exposed to VoiceOver or TalkBack (observed). Upgraded from suspected. The web gap noted above remains: the web still reads the expected name from the tapped row. The coordinating thread also noted that the flaw was caught only because the journey's author pushed it early, before two other threads had built against it.

### Pane identifiers on iOS: what the accessibility snapshot keeps and drops

- **Date:** 2026-11-28
- **Strength:** observed in the iOS thread's transcript for the first, second and third points; the third point's claim that child buttons appear is observed as siblings of the marker, not as its children.
- **What happened:** the guideline asks for one accessibility identifier per pane on every target. On iOS, with `agent-device` 0.21.35 under `@e2e-dev/mobile` 0.12.5 on a hosted simulator:
  1. An unlabelled SwiftUI container (`.accessibilityElement(children: .contain)` plus `.accessibilityIdentifier("pane-sidebar")` on a `VStack`) was dropped: `getByTestId("pane-sidebar")` failed with `observed: no node (match count 0)`. The driver's iOS snapshot engine suppresses non-hittable `other` nodes that have an identifier and children but no label.
  2. Adding a label to that container, or wrapping the pane in a UIKit view with `accessibilityContainerType = .semanticGroup`, made the element tree return the pane as `AXGroup` with `children: []`, hiding every button inside it.
  3. What worked: a full-pane `Color.clear` sibling behind the pane's content in a `ZStack`, mounted only while that pane is in the snapshot's visible panes, with `.accessibilityElement(children: .ignore)`, the pane's identifier, a label naming the pane and its content, and `.allowsHitTesting(false)`. The tree then showed the pane node with full bounds and its label, and the pane's buttons alongside it.
- **Lesson:** on iOS, mark a pane with a non-interactive sibling element that carries the identifier and a label, rather than turning the pane's container into an accessibility element. Drive its presence from the core's snapshot so tests read the same truth the host renders.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Design rules" ("Give each pane the same accessibility identifier on every target"), and `reflex-pattern/references/shared-tests.md`, section "Shared e2e mobile journeys". Proposed change: add the iOS marker pattern and the two failure modes.
- **History:** 2026-11-28, the iOS thread's summary named the first failure `LOCATOR_NOT_FOUND`; its transcript shows `ASSERTION_FAILED ... observed: no node (match count 0)` for that run, and `LOCATOR_NOT_FOUND` came from a later run for a different identifier. Corrected here.

### A control near the trailing edge of the unfolded Duo vanished from the accessibility tree

- **Date:** 2026-11-28
- **Strength:** observed (the button was missing from the tree, and was still missing after switching it to `.buttonStyle(.plain)`, so the button-style explanation is ruled out; the snapshot reported a 669 by 951 viewport while the screenshot was 951 by 669; the clock appeared in the folded snapshot and not in the unfolded ones; all in the iOS thread's transcript); suspected (the new explanation, that the unfolded snapshot drops elements whose x origin is 669 pt or more: no output printed node coordinates, the positions cited were estimated from a screenshot, and the thread's own reasoning at one point put the button at x 556, inside that bound; the fix had not run when reported).
- **What happened:** on a hosted iPhone Duo simulator (iOS 27.2, Xcode 27.1, `e2e` 0.22.0), the shared journey failed with `LOCATOR_NOT_FOUND: locator matched no nodes within getByTestId("detail-close")`. The details pane's close button had `.accessibilityLabel(...)` and `.accessibilityIdentifier(...)` on the `Button`, used the app's custom button style, and its label was an icon view whose image is marked `.accessibilityHidden(true)`. The tree at failure held the details pane, its title and its text, but no close button. Two other icon-only buttons in the same tree (the sidebar toggle and the search field's clear button) were exposed with their labels and identifiers; the iOS thread says they use `.buttonStyle(.plain)`, which the transcript does not show. Its fix switches the close button to `.buttonStyle(.plain)` with a 44 by 44 pt minimum frame and a rectangular content shape, but the same edit also moved the buttons into the scroll content and changed their padding, so a later pass will not isolate the cause.
- **Lesson:** an identifier on a control does not guarantee the control reaches the accessibility tree; a journey that taps every control is what finds the one that does not. On the unfolded Duo, check that the snapshot covers the whole inner display before trusting an absent node, and when a control vanishes change one thing at a time: the first fix here bundled a style change with layout changes and still failed.
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "Native and visual checks", and `duo-pattern/references/ios-fold-apis.md`, section "Simulator"; related to the entries on pane identifiers on iOS and on driving the Duo fold (where the raw element tree was first seen following the inner display). Proposed change, once node coordinates show the bound: record that the unfolded Duo's accessibility snapshot on the hosted simulator uses unrotated bounds and misses the trailing part of the display, and that journeys there must not rely on controls near the trailing edge until the driver is fixed.
- **History:** 2026-11-28, corrected. The iOS thread first blamed a custom `ButtonStyle` whose label holds only a hidden image; after switching to `.buttonStyle(.plain)` and rebuilding, the journey failed the same way (`LOCATOR_NOT_FOUND` on `getByTestId("detail-close")`), so that cause is withdrawn. It now attributes the loss to the unfolded snapshot reporting unrotated 669 by 951 bounds (observed in the trace header, against a 951 by 669 screenshot) and omitting anything at x of 669 pt or more, citing the close button at about x 795 and the status-bar clock at about x 890, both missing unfolded, with the clock back once folded (the clock part is observed; the coordinates are estimates). Its fix moves the close button to the details pane's top-leading slot, where the one-pane back button sits, which also stops content jumping across a fold; the rerun had not finished when reported. At the end of the second work item the coordinating thread relayed the iOS thread's account without reproducing it (reported) and recorded the moved close control as an assumed decision for the owner: a visible difference between targets caused by a test environment limit. It is still not established which bound the snapshot applies.

### Two requested renderings conflict with the guideline's design rules and were kept as recorded differences

- **Date:** 2026-11-27
- **Strength:** observed by the coordinating thread: both are recorded decisions with the owner's words, and the core's snapshot is the same on every target.
- **What happened:**
  1. On a one-pane window the sidebar is drawn with the page slid aside and its edge still in view. The guideline says to show the root pane full screen on a narrow window, not as a drawer.
  2. Destinations are an icon rail on wide web windows but a labelled bar inside the sidebar pane on the native apps. On the web the icon rail is treated as chrome outside the pane window, not as a pane.

  In both, the core's snapshot is unchanged and only the host's drawing differs.
- **Lesson:** a host may draw the same snapshot differently without breaking the rule, provided the difference is recorded and the snapshot stays the single source of which panes are visible. Chrome that is not on the path (a rail, a toolbar) belongs outside the window.
- **Skill:** contradicts `reflex-pattern/references/pane-navigation.md`, section "Design rules" ("On a narrow window, show the root pane full screen, not as a drawer"), by the owner's choice; supports the rule in the same section that such a difference is recorded with `decide`. Proposed change: add that chrome outside the path, such as a destination rail, is drawn outside the pane window and is not a pane. The drawer rule can stay; this is one owner's preference.

### Drawing a peek needs the hidden next pane, which the snapshot does not carry

- **Date:** 2026-11-28
- **Strength:** observed. The iOS thread's unit test asserting that the snapshot shows only the sidebar while the host still draws the previous page ran and passed; the web thread's tests of its equivalent passed in jsdom and Chromium.
- **What happened:** with capacity 1, `back` from `[Page]` gives `[Sidebar]`. `PaneWindow.path` keeps `[Sidebar, Page]` and `canGoForward` is true, but the exported snapshot lists only the visible panes, so a host that draws the displaced page slid aside with its edge in view (the drawer difference in the entry above) cannot tell from the snapshot which page to draw. The iOS presenter cached the last page it had seen in the visible panes, while still gating hit testing and accessibility strictly on the snapshot. The web host did the same and made the peeking edge a tap target for `forward`, with `inert` and `aria-hidden` on an inner wrapper so focus and screen readers cannot enter the slid-aside page.
- **Lesson:** any host-side cache of navigation state is a second owner. If a design shows a pane that is on the path but outside the window, the core's snapshot should name it.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Put the window in the core" (the snapshot's fields), and `duo-pattern/assets/PaneWindow.swift`. Proposed change: add an optional "next hidden pane" (the pane after the trailing pane when `canGoForward` is true) to the snapshot the guideline describes, and to `PaneWindow`, with a test. It also serves an interactive swipe-forward preview. More generally, the snapshot should carry what a host needs to draw every pane it shows, including one that is only partly in view.
- **History:** 2026-11-28, the coordinating thread confirmed the iOS host's cache by reading its source at the reviewed commit, and stated the general rule now in the proposed change. Merged here. Later the same day the coordinating thread found, in the Android source, that the Compose host caches the last page for the same reason. All three hosts (iOS, Android, web) now carry the same workaround, which is the signal that the snapshot is missing a field. At the start of the second work item the core took this up: the snapshot now carries the retained page and a peeking flag, so the host caches can go (observed by the coordinating thread). This is the first proposed core change the project has made from this log's evidence. On 2026-11-28, the Android host deleted its page cache once the snapshot carried a non-optional `retainedPage` and `isPagePeeking` (the rewritten view model has no cache, observed as a file write; the journeys passed after it, observed). It hides the peeking page from accessibility with `Modifier.clearAndSetSemantics {}` while the one-pane sidebar is open; that this keeps `page-title` and the row identifiers out of the driver's tree is reported, since no tree was captured in that state and the journey only asserts that the sidebar pane is or is not showing.

### Motion and capacity values went into the design token source

- **Date:** 2026-11-27
- **Strength:** observed by the coordinating thread.
- **What happened:** the pane transition curve and the capacity threshold were added to the project's one design token source and generated for CSS, Swift and Kotlin: the curve with no duration, and the threshold as a width of 600 and a height of 480.
- **Lesson:** storing the curve without a duration keeps the skill's warning that the duration is not a device measurement; each platform chooses its duration on a device.
- **Skill:** supports `reflex-pattern/references/pane-navigation.md`, sections "Motion" and "Set capacity from width, with one threshold". For the web, see the next two entries on how the threshold is consumed.

### Measure the web pane container's width from an element that capacity cannot resize

- **Date:** 2026-11-28
- **Strength:** suspected. The web thread reasoned it out before writing the code and built around it; the loop was never seen.
- **What happened:** the guideline says the web reads "the width of the element that holds the panes". In this design a 56 px destination rail appears outside the pane window only at capacity 2. Measuring the pane container beside the rail would oscillate for total widths between 600 and 655 px: at capacity 1 the container is 620 px, so capacity becomes 2, the rail mounts, the container shrinks to 564 px, capacity becomes 1, the rail unmounts, and so on. The implementation measures the outer shell element with a `ResizeObserver` instead.
- **Lesson:** measure an element whose width does not depend on capacity. Anything that capacity mounts or resizes must sit inside the measured element.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Set capacity from width, with one threshold", web bullet. Proposed change: replace "the element that holds the panes" with "the outermost element whose width capacity does not change", and add the oscillation to "Mistakes to avoid".

### CSS cannot read the threshold token inside a container query

- **Date:** 2026-11-28
- **Strength:** observed. The web thread knew it from the CSS specification and avoided it; the maintainer of this log confirmed it in headless Chromium 157: `@container (min-width: var(--w))` did not apply where `@container (min-width: 600px)` did.
- **What happened:** the generated CSS token `--shell-two-pane-min-width: 600px` cannot be used as `@container (min-width: var(--shell-two-pane-min-width))`, because custom properties are not resolved in size query conditions. The web host instead sets `data-capacity` on the shell root from the owner's snapshot, and the stylesheet styles `[data-capacity='1']` and `[data-capacity='2']`.
- **Lesson:** let CSS follow the core's capacity through an attribute rather than a second breakpoint; then CSS and the snapshot cannot disagree, and the threshold lives in one place.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Set capacity from width, with one threshold", web bullet ("read with a container query or a `ResizeObserver`"). Proposed change: say that the threshold is compared in script, from the token's generated numeric value, and CSS reads a capacity attribute; a container query can only use a literal width.

### Hidden web panes kept mounted for transitions must be inert

- **Date:** 2026-11-28
- **Strength:** observed (the combination passed jsdom tests and the browser journey's `toBeHidden()` checks); that all three attributes are needed was reasoned, not compared against fewer.
- **What happened:** the one-pane sidebar stays mounted so it can animate, which leaves its links and buttons in the DOM. Setting CSS `visibility: hidden` together with the `inert` attribute and `aria-hidden="true"` whenever the pane is absent from the snapshot's visible panes hid it from the accessibility tree and Tab order in Chromium, and from Testing Library role queries in jsdom, where external stylesheets do not apply.
- **Lesson:** gate focus and accessibility on the snapshot, not on CSS alone, so headless tests and assistive technology see the same panes as the user.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Design rules". Proposed change: one bullet saying a pane outside the window is not focusable or exposed to assistive technology, even while it animates.
- **History:** 2026-11-28, second work item: the web host keeps the list page mounted while the details pane fills a one-pane window, so virtualised rows, scroll position and filters survive returning to the page. A visibility probe in the shared journey that checked `getComputedStyle(el).display === 'none'` on the page pane failed (`ASSERTION_FAILED: expected false to be true`, observed) because only an ancestor had `display: none`, and `display` is not inherited: the maintainer of this log confirmed in headless Chromium 157 that a `display: flex` child inside a `display: none` parent reports `flex` while `checkVisibility()` returns false. Setting `display: none` on the pane element itself, with `inert` and `aria-hidden`, made the probe pass (final evidence run: 1 test passed in 1.69 s, observed). Lesson added: hide the element the tests and assistive technology identify, not only a wrapper, or probe with `checkVisibility()`. The web thread also reported that the resizable panel library kept laying out the hidden panel, leaving the details pane at about half width until a CSS override made it fill the window; that was reasoned and fixed before any render, never measured (suspected).

### Mapping the browser's Back button to `back` needs history entries and a guard

- **Date:** 2026-11-28
- **Strength:** suspected for the two traps (reasoned and built in from the start; neither was seen failing); observed that the implementation passed a DOM test with a synthetic `popstate` event.
- **What happened:**
  1. Opening a pane without changing the URL pushes no history entry, so Back would leave the app instead of firing `popstate`. The host calls `history.pushState` on in-place forward transitions.
  2. If the app also syncs router changes into the owner, the router's handling of the same `popstate` can reopen the pane that `back` just hid. The host sets a flag while handling `popstate` and clears it in a microtask. When `canGoBack` was already false (both panes fill a wide window), the host instead sends the URL's destination to the owner.
- **Lesson:** Back on the web has two owners, the browser history and the core; decide which one answers each `popstate` and test both capacities.
- **Skill:** missing detail in `reflex-pattern/references/pane-navigation.md`, section "Put the window in the core" ("the browser's back button dispatch `back`"). Proposed change: add the two traps once a project has seen one fail.

### `PaneWindow` was ported to TypeScript instead of compiling the core to WebAssembly

- **Date:** 2026-11-27 to 2026-11-28
- **Strength:** observed (`vitest run` printed `Tests 26 passed (26)` in the web thread's transcript; the catalog command printed JSON with exit code 0); reported (the check mode is not yet in CI).
- **What happened:** after the owner chose a port over a WebAssembly core (see the entry on choices settled as assumptions), the web thread ported `PaneWindow` and the core's navigation owner to TypeScript with 26 of their Swift tests under the same names: the 20 `PaneWindow` cases, including the walk over every reachable state, and the 6 owner cases. The Swift-only contract version test was not ported. Swift's value semantics do not carry over: two equal pane values built separately are different objects in JavaScript, and assigning a window shares it. The port gives each pane a canonical string `key` and gives the window explicit `clone()`, `equals()` and `stateKey()` methods, which the tests needed from the first run. The web app's copy of the shared names and identifiers is generated from the JSON that the core's headless inspector prints, with a check mode that compares the committed file with a fresh run. That check needs a Swift toolchain, so on Linux without Swift it ran the inspector on a hosted Mac with `swift run --build-system native`.
- **Lesson:** a port is a second implementation and drifts unless the same tests, under the same names, run against both, and the shared names are generated from the core rather than copied. Model value semantics explicitly.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Put the window in the core", which covers copying the Swift files but not porting them, and from `reflex-pattern/references/web-target.md`, which assumes a WebAssembly core. Proposed change: allow a ported owner for the web when a size budget rules out the module, on condition that the ported tests keep their names and the shared names are generated with a check in CI.

## Shared journeys on the web

### The `@e2e-dev/web` engine ran in the same suite as the mobile targets

- **Date:** 2026-11-27 to 2026-11-28
- **Strength:** observed (the web thread's run and the coordinator's independent rerun; the version pin and peer ranges are in the web thread's output); reported (that the mobile-only test had to be scoped: it was scoped in the same step as adding the target, and no listing before the change exists); reported (that `http://localhost:0` is rejected; the thread cites `e2e guide setup`, but no output shows it).
- **What happened:** `@e2e-dev/web` 0.15.4 ran in the same `targets` array as the iOS and Android targets under `e2e` 0.22.0, and the shared journey passed in headless Chromium (Playwright Chrome Headless Shell 156) against a served production build, through a real viewport change from 390 to 900 CSS px and back. Details that mattered:
  - `e2e` 0.22.0 pins its siblings in `node_modules/e2e/dist/cli/init/sibling-versions.json` (`@e2e-dev/web` 0.15.4, `@e2e-dev/mobile` 0.12.5). `@e2e-dev/web` 0.15.5 declares a peer range of `e2e >=0.22.1`, so installing the latest web engine against `e2e` 0.22.0 leaves the peer unmet.
  - An existing mobile-only test was scoped with `platforms: ['ios', 'android']`; without a filter, every test file is collected for the web target.
  - `url: 'http://127.0.0.1:0'` with `{port}` in the start command's arguments let the engine choose a free port.
  - In a workspace that restricts which packages may run install scripts, `workerd` scripts were skipped, so a tiny Node static server with an `index.html` fallback was used as the start command instead of a local Workers runtime.
- **Lesson:** adding the web engine to a mobile suite works, but pin it to the version `e2e` lists for its siblings, and scope existing tests before the first web run.
- **Skill:** contradicts `reflex-pattern/references/web-target.md`, section "Shared journeys" ("This was read from the documentation, not run"). Proposed change: replace that sentence with the observed versions and the three details above; keep "check the installed `e2e guide setup`".
- **History:** 2026-11-28, upgraded from reported to observed when the coordinator reran the journey itself and the web thread's output was read.

### A shared journey must not destructure engine-specific fixtures

- **Date:** 2026-11-28
- **Strength:** observed in source (the web thread read `e2e/dist/run/fixtures.js`); not hit in a run, because the journey was written to avoid it.
- **What happened:** `e2e` wraps the test fixtures in a proxy that throws `UNSUPPORTED_CAPABILITY` on the first read of a fixture the active target's engine does not provide. The mobile engine provides `device` and the web engine provides `browser`, so a journey that runs on all three targets cannot write `async ({ app, screen, browser, device }) => …`. The shared journey accepts the fixture object, checks `fixtures.platform`, and reads `browser` or `device` only on the matching platform, inside the per-platform helper.
- **Lesson:** keep engine-specific fixtures inside per-platform helpers; the shared journey touches only fixtures every engine provides.
- **Skill:** missing from `reflex-pattern/references/web-target.md`, section "Shared journeys", and `reflex-pattern/references/shared-tests.md`, section "Shared e2e mobile journeys". Proposed change: one sentence on this, next to the `platforms` scoping.

## iOS and the iPhone Duo simulator

### Which simulators reach the wide layout

- **Date:** 2026-11-28
- **Strength:** observed from element frames in the iOS thread's transcript. The size class itself was not printed; it is inferred from the one-pane and two-pane layouts that the host derives from it.
- **What happened:** on Limrun's hosted simulators, driven by `e2e` 0.22.0, `@e2e-dev/mobile` 0.12.5, `@e2e-dev/limrun` 0.2.3 and `@limrun/api` 0.69.2:
  - The default iPhone, an iPhone 16 Pro on iOS 26.4, stayed on one pane after rotating to landscape (the page pane filled 750 by 382 pt), consistent with non-Max iPhones keeping compact width in landscape. Landscape had to be enabled in the app's supported orientations first; that change shipped in the worker's diff unasked (see the entry on widened build settings).
  - The iPhone Duo on iOS 27.2 stayed compact when the closed outer display was rotated (reported; not seen in output). Setting the hinge to 180 degrees made the inner display active (2007 by 2853 px at 3x) and the host drew two panes side by side (288 and 579 pt wide); setting it back to 0 returned to one pane.
  - An iPad Pro 11-inch (M4) on iPadOS 27.2 (`--model ipad`), which runs windowed apps by default, gave a live wide-to-narrow change without a fold (observed in the iOS thread's transcript, with a caveat below). With a conversation open in landscape, a touch drag from the bottom-right resize grabber inward (`touchDown` at 1204, 828, through 900, 800, to `touchUp` at 420, 780, via `@limrun/api` 0.69.2's `performActions`) shrank the app window to 375 by 814 pt. The element tree then had no sidebar pane, showed the sidebar toggle, and the page pane's label still named the open conversation. The two-pane state just before the drag was seen only in screenshots that were not recorded as text; the element tree showed two panes in portrait earlier. This build had the iPad device family, which the owner later chose for iPad split view (a decision relayed by the coordinating thread, not seen here).
- **Lesson:** to exercise the wide layout on iOS in a journey, unfold an iPhone Duo or use an iPad; rotating a standard iPhone does not change the size class. On an iPad with windowed apps, dragging the window's resize grabber is a second real width change, which also exercises arbitrary widths rather than two fixed poses.
- **Skill:** supports and partly fills a gap in `duo-pattern/SKILL.md`, section "Drive capacity from width, not from the hinge" ("The open pose was not observed. Confirm it reports regular width before relying on it"), and `reflex-pattern/references/pane-navigation.md`, section "Record and verify". Proposed change: record that the open pose produced the two-pane layout on the iOS 27.2 simulator, with the caveat that the size class was inferred from layout; and name an unfolded Duo or an iPad as the wide iOS journey device. Also missing from `reflex-pattern/references/pane-navigation.md`, section "Design rules": a wide window can be far wider than the unfolded foldable, so a pane needs a readable maximum width and the leading pane may grow between bounds; one wide layout then serves both without a third layout.
- **History:** 2026-11-28, the coordinating thread relayed the same finding as reported by the iOS thread; merged here, no change. Later the same day, the iOS thread reproduced the two-pane unfolded layout with an iPhone-only, portrait-only build (see the entry on widened build settings), so the Duo's wide layout does not depend on either setting. The coordinating thread later reported, having looked at the iOS thread's five iPad captures, that the same two-pane layout as the unfolded foldable worked on the iPad in portrait and landscape with no iPad-only code path, once two things were added: a readable maximum width for a page's column (720 pt, centred) and a sidebar width that grows with the window between its minimum and maximum (reported).

### Driving the iPhone Duo fold from a shared journey on a hosted simulator

- **Date:** 2026-11-28
- **Strength:** observed (the iOS thread read the driver packages' code and type declarations; the journey that uses the workaround passed); observed once (the element tree followed the inner display, read after a fixed 2.5 second wait rather than a settled fold).
- **What happened:** `@e2e-dev/mobile` 0.12.5 exposes `device.fold('open' | 'closed')`, but `agent-device` 0.21.35's iOS interactor for the hosted simulator service does not implement `setFoldPose`; only the local macOS fold helper does. `@e2e-dev/limrun` 0.2.3 types `ios.model` as `'iphone' | 'ipad'` but forwards `'iphone-duo'` at runtime. The working journey passes the model with a type cast, finds the worker's device lease, and drives the hinge with the vendor's own client (`setHingeAngle(0 | 180)`), polling the fold state until the target display is active (see the next entry for the settle condition). After the fold, the vendor client's raw element tree read the inner display, although the simulator service's own agent skill (`limrun-inc/skills` 0.4.9) says accessibility commands do not automatically follow the inner display.
- **Lesson:** check that the driver implements a capability on the host you will run, not just that the test API exposes it.
- **Skill:** missing from `duo-pattern/SKILL.md`, section "Verify", and `duo-pattern/references/ios-fold-apis.md`, section "Simulator". Proposed change: note that `device.fold` is not implemented for hosted iOS simulators at these versions and describe the hinge-angle route; recheck on newer driver versions, since both workarounds (the type cast, and reading the e2e device pool's `E2E_AGENT_DEVICE_POOL_*` environment variables to find the lease) depend on driver internals an upgrade may break.
- **History:** 2026-11-28, the coordinating thread confirmed both workarounds by reading the shared helper and config at the reviewed commit. Merged here.

### Wait for exactly one active Duo display after a fold

- **Date:** 2026-11-28
- **Strength:** observed. The error and the passing rerun after the fix are in the iOS thread's transcript.
- **What happened:** after `setHingeAngle(0)`, the journey waited until the outer display was active and then tapped. During the transition on iOS 27.2 the outer display becomes active briefly before the inner one turns inactive, and the tap failed with `Abort.409: Multiple Duo displays are active; retry after the fold settles or use coordinate input with an explicit display`. Waiting until the hinge angle equals the target and exactly one display is active, the expected one, fixed it: `launch.e2e.ts` passed in 2.51 s and `shell.e2e.ts` in 23.71 s, `Tests 2 passed (2)` on the iPhone Duo simulator, closed, open and closed again.
- **Lesson:** a fold is settled when exactly one display is active, not when the target display first becomes active.
- **Skill:** missing from `duo-pattern/SKILL.md`, section "Verify". Proposed change: add the settle condition.

### Hosted iOS simulator sessions cannot press Enter; tap the keyboard's return key instead

- **Date:** 2026-11-28
- **Strength:** observed (the `press('Enter')` failure, in the iOS thread's transcript); reported (that the software keyboard's return key appears as a button with test ID `Search` under `.submitLabel(.search)` and that tapping it submits and dismisses the keyboard: the rerun using it had not finished when the iOS thread reported, and the snapshot line was not seen in output); suspected (that other submit labels appear as `Return` or `Send` the same way: inferred, never inspected).
- **What happened:** in a shared journey on a hosted iPhone Duo simulator (iOS 27.2, `e2e` 0.22.0, `@e2e-dev/mobile` 0.12.5, a Limrun direct session), `fill('stores')` on a SwiftUI search field ran without error, then `press('Enter')` failed: `UNSUPPORTED_CAPABILITY: perform press failed: keyboard enter is not supported on this device Hint: Limrun iOS direct sessions do not expose keyboard actions.` The iOS thread changed the platform helper to tap the software keyboard's return key, which it says the accessibility tree exposes as `button "search" testid="Search"` because the field uses `.submitLabel(.search)`, when that key is visible.
- **Lesson:** keyboard key actions are a driver capability that differs by host; keep submitting a field inside the per-platform helper, and on hosted iOS sessions tap the on-screen return key. A field's submit label decides that key's name, so the helper depends on it.
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "Shared e2e mobile journeys", which already lists other driver gaps (such as `setNetwork('offline')` on iOS). Proposed change, once the tap is observed to submit: add keyboard Enter on hosted iOS sessions to that list, with the return-key route.

### The iPhone Duo reserves an 84 pt trailing safe area on iOS 27.2

- **Date:** 2026-11-28
- **Strength:** observed (the coordinating thread saw the system's camera and status pill on a trailing rail over the edge of the peeking page in screenshots of the closed Duo); reported (the 84 pt inset value and the display orientations, not yet checked against output). The display sizes match the screen sizes already recorded in `duo-pattern/references/ios-fold-apis.md`.
- **What happened:** the closed outer display captured upright at 1398 by 2034 px (466 by 678 pt at 3x), and the open inner display at 2853 by 2007 px (951 by 669 pt), wider than tall, while the fold state reported `"orientation": "portrait"`. On both displays iOS 27.2 places the camera cutout, clock and status indicators along the right edge, reserving an 84 pt trailing safe-area inset. Standard safe-area layout keeps trailing controls clear of it, but a view moved with `.offset(x:)` towards the right edge, such as a page slid aside to peek, goes under the status pill.
- **Lesson:** on the Duo, the trailing edge is not free space; a peeking pane or slide animation must respect the trailing safe area.
- **Skill:** missing from `duo-pattern/references/ios-fold-apis.md`, section "Simulator", and `duo-pattern/SKILL.md`, section "Design rules the author states". Proposed change: record that a peek or slide relying on the trailing edge collides with system chrome on this device; once the inset is observed, record its value and that the open display is landscape-shaped.
- **History:** 2026-11-28, the collision with the peeking page upgraded from reported to observed in the coordinating thread's screenshots.

### Floating iPad windows put window controls over a custom top-leading button

- **Date:** 2026-11-28
- **Strength:** observed (the button's frame before and after the fix, from the element tree, and the overlap and its clearance in screenshots, all in the iOS thread's transcript); reported (the 66 pt inset value and the controls' bounds, which no output printed; 66 is the button's move from x 18 to x 84; and that the inset is 0 on iPhone, iPhone Duo and full-screen iPad windows: none of those was rerun with output after the fix). The change was not yet committed in the project when reported.
- **What happened:** on an iPad Pro 11-inch (M4) simulator on iPadOS 27.2 (Xcode 27.1, iOS 18.0 deployment target), shrinking the app to a floating 375 by 814 pt window made iPadOS draw its window-controls capsule at the window's top-leading corner. With the navigation bar hidden for custom shell chrome, the sidebar toggle at x 18, y 38 sat underneath it, because the standard safe area reserved only the top 32 pt. The fix is a background `UIViewRepresentable` probe that, inside `if #available(iOS 26.0, *)`, compares `view.directionalEdgeInsets(for: .safeArea(cornerAdaptation: .horizontal))` with `view.directionalEdgeInsets(for: .safeArea())` and pads the header's leading edge by the difference. After it, the toggle sat at x 84, beside the controls.
- **Lesson:** custom chrome that replaces the system bars inherits the system's job of avoiding window controls. On iPadOS 26 and later, inset top-corner controls by the corner-adapted safe area, not the plain one.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Design rules", and related to the entry on chrome replacement dropping controls. Proposed change, once the zero inset on phones is observed: note that hosts drawing their own pane headers must use the corner-adapted safe area on iPadOS 26 and later.
- **History:** 2026-11-28, the coordinating thread saw the overlap in one capture and reported the same fix (merged here); its conclusion, that any shell with a top-leading control needs this on iPad, is now in the lesson.

### Liquid Glass behind an availability check builds for an iOS 18 deployment target

- **Date:** 2026-11-28
- **Strength:** reported. Builds containing the code succeeded on Xcode 27.1 with no Swift diagnostics from it, but no output shows the deployment target or a warning count.
- **What happened:** `.glassEffect(.regular, in: Capsule())` and `.glassEffect(.regular, in: Circle())` behind `if #available(iOS 26.0, *)` in a view modifier, with a solid surface, stroke and shadow as the fallback, built for an iOS 18.0 deployment target and drew glass on the iOS 26.4 and 27.2 simulators.
- **Lesson:** platform-specific materials belong in one view modifier with an explicit fallback, so the design token source does not need a per-OS value.
- **Skill:** not covered by either skill and probably should not be; recorded for completeness.

## Android and SwiftJava

### A toolchain that compiles can still fail at `dlopen`: the NDK must match the Swift SDK's libc++

- **Date:** 2026-11-28
- **Strength:** observed. Every step below is in the Android thread's transcript, including the logcat error, the `llvm-nm` output and the app's text on screen after the fix. The claim that switching NDKs causes the module cache error is an inference: the thread saw that error after moving the build cache, not after switching NDKs.
- **What happened:** on Ubuntu 24.04 x86_64 with the Swift 6.4.2 host toolchain, the `swift-6.4.2-RELEASE_android` SDK, OpenJDK 17, Gradle 9.8.0, Android Gradle Plugin 9.4.1 and Kotlin 2.4.20 (`compileSdk` 37, `minSdk` 26), the core cross-compiled for `x86_64-unknown-linux-android26` and `aarch64-unknown-linux-android26` with Android NDK 27.3.13750724, which the SDK's setup script accepts. The installed debug APK then crashed on an Android 15 (API 35) x86_64 emulator: `UnsatisfiedLinkError: dlopen failed: cannot locate symbol "_ZNSt6__ndk113__hash_memoryEPKvm" referenced by ".../lib/x86_64/libswiftCore.so"`. `libswiftCore.so` needs a libc++ symbol that NDK 27's `libc++_shared.so` does not export. NDK 30.0.16248370 (r30) exports it, and with it the app loaded and showed the core's contract version and snapshot. When a cached SwiftPM build pointed at the wrong NDK path, Clang failed with `could not build module '_sys_cdefs'` until `.build/out/ModuleCache.noindex` was deleted.
- **Lesson:** "it compiles and links" does not prove the Android toolchain. Prove it by loading the library in an installed APK, and pick the NDK whose `libc++_shared.so` the Swift SDK was built against, not the oldest one its setup script accepts.
- **Skill:** supports `reflex-pattern/references/swift-on-android.md`, section "Prove the toolchain before broad extraction", and the troubleshooting row "APK builds but native library will not load". Proposed change: add that the NDK's libc++ must export what the Swift SDK's runtime needs, with this symbol as the example, and that the setup script's minimum NDK is not a compatibility guarantee.
- **History:** 2026-11-28, an earlier report from the same thread listed NDK 27.3 in a matrix that "cross-compiled and compiled cleanly"; that was compile-only. Corrected here after the on-device failure. Later on 2026-11-28 the thread moved to Swift 6.4.3 (published 2026-11-20): the host toolchain's SHA-256 and GPG signature were verified (observed; the key came from a local copy, not swift.org), the Android SDK bundle's SHA-256 matched swift.org's release list (observed), and NDK 30.0.16248370 stayed the pin. An unpatched 6.4.3 build loaded on the device and reached Swift code (observed, through the string test in the entry on JNI strings); a complete patched 6.4.3 build and test pass is reported.

### Changing width on a hosted Android emulator: `wm size`, and keep the owner out of the activity

- **Date:** 2026-11-28
- **Strength:** observed (the device states, density, a manual `wm size` override and the passing journey are in the Android thread's transcript); suspected (that `device.fold` cannot change width, inferred from the single device state, since it was never run on Android; and that a session held in `remember {}` would reset on resize, since the app used a `ViewModel` from the start and the reset was never seen). The 900 dp size in pixels was computed by the helper and not printed.
- **What happened:** the hosted emulator image (`limdroid_x86_64_only`, Android 15, API 35, x86_64, checked on one manually created instance; the journey ran on a freshly leased one of the same image whose version was not queried) reports only `DeviceState{identifier=0, name='DEFAULT'}` in `cmd device_state print-states`, so there is no fold to drive. The shared journey's Android helper finds the leased instance from the e2e device pool's `E2E_AGENT_DEVICE_POOL_*` environment variables, reads `wm density` (280), and calls `wm size <w>x<h>` through `@limrun/api` 0.69.2's `adbShell`: 683 by 1477 px for 390 by 844 dp and 1575 by 1477 px for 900 by 844 dp. Compose's `currentWindowAdaptiveInfo().windowSizeClass` and the e2e engine's viewport both followed, and `shell.e2e.ts` passed in 35.67 s, keeping the open conversation through 390, 900 and 390 dp. `wm size` causes a configuration change that recreates the activity, so the app holds its core session in an AndroidX `ViewModel` whose `onCleared()` closes the Swift arena.
- **Lesson:** on an Android emulator without fold states, change the window width with `wm size` in dp times density, and keep the core's owner in a `ViewModel` (or another holder that outlives configuration changes), never in composition state, so a resize is a resize and not a restart. Because `wm size` recreates the activity, the same journey also exercises state surviving recreation, which a real fold causes too.
- **Skill:** missing from `reflex-pattern/references/pane-navigation.md`, section "Record and verify" (how to reach each width on Android), and `reflex-pattern/references/platform-services.md`, section "Account and process boundaries" (where the owner lives on Android). Proposed change: name `wm size` as the Android width-change route when the device has no fold states, and say the core session lives in a holder that survives configuration changes.
- **History:** 2026-11-28, the coordinating thread reported the same route (merged here) and noted that recreating the activity is a useful side effect, not only a hazard.

### Package the whole `NEEDED` closure of the bridge library, checked for 16 KB alignment

- **Date:** 2026-11-28
- **Strength:** observed. The build's provenance file lists both ABIs; the instrumentation run printed `OK (1 test)`.
- **What happened:** walking the `NEEDED` entries of the SwiftJava bridge library with `llvm-readelf -d` gave 15 libraries per ABI (x86_64 and arm64-v8a): the bridge, the Swift runtime and standard library pieces, Foundation Essentials, `libdispatch`, `libBlocksRuntime`, `libSwiftJava` and `libc++_shared`. All had 16384-byte `LOAD` alignment with no extra linker flags, and the bridge exported 131 `Java_` symbols. The build script stops if any library is below 16 KB alignment or if the exported JNI symbols differ from those expected. An `AndroidJUnit4` test then called the generated bindings from Kotlin on the emulator and drove the core's navigation owner.
- **Lesson:** compute the library closure from the binary rather than listing it by hand, and make alignment and the JNI symbol set build failures.
- **Skill:** supports `reflex-pattern/references/swift-on-android.md`, sections "Package and release" and "Evidence to retain". Proposed change: suggest the closure walk and the two build-time checks.
- **History:** 2026-11-28, the Android thread reported that with Swift 6.4.3 Android Gradle Plugin's `stripDebugDebugSymbols` strips 14 of the 15 libraries, against none on 6.4.2. The only 6.4.3 strip output in its transcript contradicts this: it listed 12 libraries it was "Unable to strip". Recorded as reported and unconfirmed; no 6.4.2 strip output was checked.

### `jextract` at swift-java 0.7.0: four footguns

- **Date:** 2026-11-28
- **Strength:** observed. Each error and generated file is in the Android thread's transcript.
- **What happened:** with `swiftlang/swift-java` 0.7.0 and `swift-java-jni-core` 0.5.1, `jextract --mode=jni`:
  1. Skipped `static let` properties with an inferred type (`public static let shared = Names()`) with `Failed to import ... missingTypeAnnotation`. The extractor reads syntax and does not type-check, so `public static let version: Int32 = 2` exports and the inferred form does not.
  2. When the module and a public type had the same name, wrote the type's Java file and then overwrote it with the module's loader class, leaving JNI thunks for the type in Swift with no Java wrapper. The fix was to exclude the type with `swiftFilterExclude` (or rename one of them).
  3. Kept the generic `PaneWindow` internal when it was listed in `swiftFilterExclude`, while the concrete façade class, structs and enums with associated values exported directly.
  4. Rejected `javaSourceLevel: 11` (`Supported values: [17, 18, 21, 22, 24, 25]`). At 17 it emitted Java records and sealed interfaces for enums with associated values, and Android Gradle Plugin 9.4.1 compiled and desugared them at `minSdk` 26.
- **Lesson:** write the façade with explicit types on every exported declaration, give the module and its types different names, and exclude generic internals by filter.
- **Skill:** supports `reflex-pattern/references/typed-contracts.md`, section "Shape the Swift façade for native callers", and the troubleshooting row "SwiftJava cannot export a core declaration". Proposed change: add the four points, pinned to swift-java 0.7.0.
- **History:** 2026-11-28, the first report said the façade was written with concrete types only so SwiftJava could export it but that nobody had run `jextract`. It has now run; the concrete-types approach held, with the four points above. On 2026-11-28, second work item: adding non-optional properties (`retainedPanes`, `retainedPage`, `isPagePeeking`, a `requiredPage` on the detail type), a new enum case and a string-taking instance method (`transactionRow(id:)` on the identifiers type) exported without new footguns: the Kotlin that calls them compiled and the build succeeded (observed), and the build's provenance file records 145 JNI symbols for x86_64, up from 131 (observed for 145; the arm64-v8a count was not shown). The binding instrumentation test passed again on the emulator (`OK (1 test)`, observed), though its coverage of the new members was not visible. The app keeps one identifiers instance on the session's arena so Kotlin does not allocate one per row (reported).

### Read Java strings over JNI as UTF-16, not modified UTF-8

- **Date:** 2026-11-28
- **Strength:** observed for the fix (the instrumentation test passed with the patched library on Swift 6.4.2); observed for the failure (an unpatched build failed the same test on the device, see History). The cause follows from the JNI specification: `GetStringUTFChars` returns modified UTF-8, which encodes NUL as the two bytes `0xC0 0x80` and supplementary characters as surrogate pairs.
- **What happened:** `swift-java-jni-core` 0.5.1 converts a `jstring` to a Swift `String` with `GetStringUTFChars` and `String(cString:)`. The project applies a local patch file at build time that reads `GetStringLength` and `GetStringChars` and decodes with `String(decoding:as: UTF16.self)`, and the build stops if the old call is still present. An instrumentation test round-tripped a string containing an emoji with a skin tone modifier, an embedded NUL and a combining accent through Kotlin, the generated Java wrappers, JNI and the Swift owner.
- **Lesson:** test the string boundary with emoji, NUL and combining characters on a device, and patch the binding if it uses modified UTF-8.
- **Skill:** supports `reflex-pattern/references/troubleshooting.md`, row "Non-ASCII text changes across JNI", and `reflex-pattern/references/shared-tests.md`, section "SwiftJava native API compatibility". Proposed change: name the `GetStringUTFChars` conversion in swift-java-jni-core 0.5.1 as a known cause, with the open upstream fix (`swiftlang/swift-java-jni-core` pull request 24) and the round-trip test as the check.
- **History:** 2026-11-28, upgraded from reported to observed. With Swift 6.4.3, swift-java 0.7.0 and the patch skipped, the instrumentation test failed on an Android 15 x86_64 emulator: `expected:<Conversation(id=chat-👩🏽‍💻-\u0000-é, …)> but was:<Conversation(id=chat-👩🏽‍💻-��-é, …)>`, so the embedded NUL came back as two replacement characters and the emoji survived. The Android thread confirmed with `gh` that upstream `main` still uses `String(cString:)` and that pull request 24 ("Decode non-BMP Java strings correctly and convert Swift strings with NewStringUTF", opened 2026-10-07) is open and unmerged. That the patch makes the test pass on 6.4.3 is reported; the patched 6.4.3 rerun's output was not seen. The coordinating thread reported the same result and added the context: the owner had asked to upgrade the tooling rather than carry a patch, and the upgrade did not remove the need, so the patch stays until pull request 24 ships. The coordinating thread describes the patch as 17 lines and the Android thread as 7; the size is unconfirmed and does not change the lesson.

### Other Android build footguns

- **Date:** 2026-11-28
- **Strength:** observed for the Gradle error; observed in source only for the arena (the class was read, and no test exercised it: the failing "unit test" in the thread used a fake written to throw).
- **What happened:**
  - Android Gradle Plugin 9.4.1 rejects a `Provider` passed to `AndroidSourceSet.srcDir` with `You cannot add Provider instances to the Android SourceSet API`. Adding generated directories with `java.directories.add(...)`, `assets.directories.add(...)` and `jniLibs.directories.add(...)`, with `preBuild` depending on the generator task, worked with the configuration cache on.
  - In SwiftKitCore 0.7.0, `ConfinedSwiftMemorySession.close()` (from `SwiftArena.ofConfined()`) calls `checkValid()` first and throws `SwiftArena is already closed!` on a second call. Kotlin wrappers that implement `AutoCloseable` guard `close()` with their own flag.
  - SwiftKitCore 0.7.0's Java sources do not compile inside an Android module, because two annotation files import `jdk.jfr`, which `android.jar` lacks: `:compileDebugJavaWithJavac` failed with `error: package jdk.jfr does not exist` (observed). Compiling SwiftKitCore with the host `javac --release 11` into a jar and adding that jar to the module worked: the resulting APK installed and its instrumentation test reached Swift code at `minSdk` 26 (observed indirectly; the build's own success line was not seen).
- **Lesson:** generate bindings into directories registered with the newer source set API, compile SwiftJava's Java support library on the host JDK rather than against `android.jar`, and make teardown idempotent in the host wrapper.
- **Skill:** supports `reflex-pattern/references/typed-contracts.md`, section "Async, callbacks and ownership", and the troubleshooting row "Native values fail after a screen or arena closes". Proposed change: mention the non-idempotent `close()` once a test shows it.
- **History:** 2026-11-28, the coordinating thread relayed the SwiftKitCore jar finding as reported by the Android thread; merged here, no change.

## Toolchains and sandboxes

### A fresh sandbox could not rerun the native journeys: `zip` and `adb` were missing

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread.
- **What happened:** the coordinator's first rerun of the iOS journey, in a fresh sandbox, failed before any test with `ENGINE_FAILURE (launch)`, "zip not found in PATH". The e2e Limrun provider (`@e2e-dev/limrun` 0.2.3) packs the iOS app with `zip`. Its README said so, but the project's sandbox setup script did not install it, so the worker's sandbox and the coordinator's differed. After that, the Android journey needed `adb` on the machine that runs e2e, because `@e2e-dev/limrun` runs `adb version` before leasing an emulator; the setup script installed neither tool.
- **Lesson:** a check that a second machine cannot rerun is weaker evidence than it looks. Put every tool a check needs in the project's setup script, and treat the coordinator's rerun as the test of that script. Every target's host-side tools count, even when the device itself is hosted.
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "CI and delivery", and `reflex-pattern/references/evidence-and-resumption.md`, section "Receipts". Proposed change: say that a receipt's `--environment` should be reproducible from the project's setup, and that a check passes only on a machine prepared by that setup.
- **History:** 2026-11-28, extended from `zip` for iOS to `adb` for Android when the coordinating thread prepared its fresh sandbox for the Android rerun. Later the same day the core thread for the second work item hit the same missing `zip` in another fresh Linux machine, this time for the iOS build script, and installed it with `apt-get` (observed: the install ran, after which the build restored a 1.9 GB snapshot in 31 s and built the app in 22.7 s). The same tool went missing three times because it was installed by hand each time and never added to the setup script.

### A cold Android build ran silent for minutes; wait for the log's end, not for new output

- **Date:** 2026-11-28
- **Strength:** observed by the coordinating thread.
- **What happened:** the Android build on a cold Limrun Gradle sandbox took 12 minutes, with several minutes of no output while Swift packages compiled. Waiting for the build log's final lines rather than for new output kept the coordinator from treating it as hung.
- **Lesson:** a long silence is normal for a cold Swift-for-Android build; judge completion by the log's final lines or the process's exit, and record the cold build time so the next run knows what to expect.
- **Skill:** missing from `reflex-pattern/references/swift-on-android.md`, section "Prove the toolchain before broad extraction". Proposed change: note that a cold build compiles the Swift packages with long silent stretches.

### `swift test` in a hosted Xcode 27.1 sandbox needs `--build-system native`

- **Date:** 2026-11-27
- **Strength:** reported (that plain `swift test` fails with the default build system: no thread has shown that output); observed (that `--build-system native` works and prints a deprecation warning, in the core thread's transcript for the second work item).
- **What happened:** in a hosted macOS sandbox with Xcode 27.1 and Swift 6.4, plain `swift test` failed before building, because the default `swiftbuild` build system exited with `Could not determine path to developer directory because no extensions provided a fallback value`. `swift test --build-system native` worked and printed a warning that the flag is deprecated. `xcodebuild test` failed there with exit code 70, `Failed to prevent system sleep during UI testing`.
- **Lesson:** in headless macOS sandboxes, try the native build system before concluding the toolchain is broken, and record the flag in the receipt's command, since it is deprecated and may disappear.
- **Skill:** missing from `reflex-pattern/references/troubleshooting.md`. Proposed change, once the default build system's failure is observed: a row for this symptom.
- **History:** 2026-11-28, the core thread working on the second work item ran every `swift test --build-system native` on Limrun's Xcode 27.1 sandbox with passing results (27, then 30 tests in 3 suites), each printing `warning: '--build-system native' has been deprecated and will be removed in a future release`. Upgraded the native half to observed. That thread never tried plain `swift test`, so the default build system's failure is still reported.

### `lim xcode run`: one call at a time per sandbox, and narrow the sync

- **Date:** 2026-11-28
- **Strength:** observed (the failure, the sequential rerun and the sync sizes are in the core thread's transcript); suspected (that the failure was the two calls racing on one sandbox's workspace sync, with `--quiet` hiding the reason: that is the thread's inference).
- **What happened:** the core thread ran Swift checks on a hosted Mac through Limrun's `lim xcode run` from a Linux machine. Two `lim xcode run` calls issued at once against the same sandbox from the same worktree: the test run passed, but the second, with `--quiet`, returned only `Error: Command failed with exit code -1` (exit code 255). Run alone with `--no-sync`, because the tree had not changed, the same command succeeded. Separately, syncing the whole monorepo sent about 72 MB in 5.6 to 7.1 seconds per call, while `--ignore` patterns that exclude unrelated top-level directories (`^backend/`, `^apps/` and others) sent 9.2 KB in 740 ms, and the incremental build then took 1.17 s.
- **Lesson:** serialise remote build calls per sandbox, pass `--no-sync` when nothing changed, and exclude everything a check does not build from the sync; a fast loop on a remote Mac depends on it. Do not use `--quiet` while diagnosing a failure. The web thread also used prefix patterns only, on the grounds that `lim` evaluates them with Go's RE2 engine, which has no lookahead (suspected: inferred from RE2's syntax, never tried).
- **Skill:** missing from `reflex-pattern/references/shared-tests.md`, section "CI and delivery". Proposed change: none to the skill's guidance, which is vendor-neutral; keep this as a field note for projects that build on a hosted Mac.
- **History:** 2026-11-28, the coordinating thread saw the lim CLI crash once while syncing, with Node's `ERR_INVALID_STATE` ("A FileHandle object was closed during garbage collection"), right after its remembered Xcode instance had expired and a replacement was created. No test ran, and the identical command passed on the next attempt (observed). Lesson added: a crash before any test executes is an infrastructure failure to retry once and note in the run record, not a failed check.

### An unprivileged Linux Swift toolchain needs its missing libraries beside it, not on `LD_LIBRARY_PATH`

- **Date:** 2026-11-28
- **Strength:** observed (the errors and the fix are in the Android thread's transcript); suspected (that `swiftbuild` strips `LD_LIBRARY_PATH` from child jobs: the output shows only that the child `swiftc` failed while the parent shell had the variable set).
- **What happened:** the Swift 6.4.2 Ubuntu 24.04 toolchain on a minimal container without root failed with `swift: error while loading shared libraries: libncurses.so.6`, and `libsqlite3.so.0` was also missing. With `LD_LIBRARY_PATH` set, `swift` started but the build failed in a child `swiftc` with the same error. Downloading the `libncurses6` and `libsqlite3-0` packages with `apt-get download` and extracting their shared objects into the toolchain's `usr/lib/swift/linux`, which is on the binaries' `$ORIGIN` run path, fixed it without root.
- **Lesson:** when you cannot install system packages, put missing shared libraries on the toolchain's own run path.
- **Skill:** missing from `reflex-pattern/references/swift-on-android.md`, section "Prove the toolchain before broad extraction". This repository's `.agents/setup` installs the same dependencies with `apt` and root; the workaround matters only where that is impossible.
- **History:** 2026-11-28, a cold build on a fresh sandbox found that its setup script checked missing libraries with `ldd` on `usr/bin/swift-frontend` only, so `swift --version` still failed with exit code 127. `usr/bin/swift` (a link to `swift-driver`) lists `libncurses.so.6` and `libsqlite3.so.0` as `NEEDED` (observed with `readelf` and `ldd`). That `swift-frontend` does not need `libncurses` is inferred, and an earlier report from the same thread said `ldd` on `swift-frontend` showed `libsqlite3.so.0` missing. Checking both binaries fixed it. Lesson added: check every toolchain binary you call, at least `swift` and `swift-frontend`.

### Python 3.14's `tarfile` refuses the Swift Android SDK archive

- **Date:** 2026-11-28
- **Strength:** observed (the error and the passing build after the fix are in the Android thread's transcript).
- **What happened:** a setup script that unpacked `swift-6.4.2-RELEASE_android.artifactbundle.tar.gz` with Python's `tarfile.extractall()` failed on Python 3.14.10, whose default extraction filter is now `'data'`: `tarfile.AbsoluteLinkError: '…/swift-android/swift-resources/usr/lib/swift/clang' is a link to an absolute path`. The bundle's own `setup-android-sdk.sh` replaces that link later, but extraction stopped first. Extracting with `tar -xzf` worked, and the build went on to succeed.
- **Lesson:** unpack vendor SDK archives with `tar`, or pass an explicit filter, because Python 3.14's safe default rejects the absolute symlinks these bundles contain.
- **Skill:** missing from `reflex-pattern/references/swift-on-android.md`, section "Prove the toolchain before broad extraction". Proposed change: one line on unpacking the SDK bundle with `tar`.

## Framework notes outside the skills' scope

### Solid 2 warns when the owner is created inside a context value

- **Date:** 2026-11-28
- **Strength:** reported; the log line was not seen in the part of the web thread's transcript that was checked.
- **What happened:** with `solid-js` 2.0.3 and strict diagnostics on, reading the router's path inside `<Context value={createStoreOwner()}>` logged `[STRICT_READ_UNTRACKED]`. Reading the initial path inside `untrack(...)` and creating the owner in a `const` before returning JSX removed it.
- **Lesson:** create the core's owner once, outside reactive tracking, and pass it down.
- **Skill:** not covered and should not be; recorded so a later web project using Solid finds it.

### Solid 2 and a resizable panel group in a pane window shell

- **Date:** 2026-11-28
- **Strength:** observed (the compiler error, the warning, the bundle sizes, the passing render-count test and the mutation counts are in the web thread's transcript); reported (that a top-level signal write in a component body throws in Solid 2 dev mode, taken from Solid's documentation and never hit; and that one resizable group keeps a separate saved layout per visible panel pair, taken from the library's documentation and never read back from storage).
- **What happened:** with `solid-js` 2.0.3, `@ui-sdk/solid` 0.1.0-beta.16, `vitest` 4.1.11 and Vite:
  - `createSelector` is gone (`TS2724: '"solid-js"' has no exported member named 'createSelector'`). A `createProjection` that clears the previous active row and sets the new one highlighted the selected row without re-rendering others: a render counter in a Vitest test stayed the same across opening, switching and closing details, and in Chromium a `MutationObserver` on the table body saw no child list changes, the same DOM nodes, and four attribute changes on the two rows involved. The browser check covered 4 rows, not the 400 the thread reported.
  - Importing the details component into the shell grew the shared shell chunk to 252.93 kB; having the list route register its details component and the shell render it through `<Dynamic>` brought it back to 170.25 kB.
  - Reading the accessor at the top of a `<Show>` callback logged `[STRICT_READ_UNTRACKED] Reactive value "condition" read directly in <Show> will not update` once in Vitest; reading it inside JSX props removed it.
- **Lesson:** a pane window shell that renders panes from several routes should take each pane's component by registration, so the shell chunk does not absorb every route.
- **Skill:** not covered and should not be, apart from the general point in the lesson; recorded so a later web project on Solid 2 finds it.
