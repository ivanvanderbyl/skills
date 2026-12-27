# Visual parity review

Read this reference before you accept a host's UI change, review a pull request that changes any target's screens, or report a work item as done. Shared state, a shared journey and a green build do not show that the screens match. A target can pass every check and still lack a control, a column, a nesting level or a state that the reference has.

Compare every selected host to the [page map](platforms-and-pages.md) first. Match web and Android styling at equivalent sizes. For listed iOS controls, verify native Liquid Glass or its system fallback. Exclude only the mapped material and system geometry from matching. Check legibility, focus, actions and outcomes everywhere. Include [gesture cancellation, control locations and hit tests](platform-interactions.md#prove-the-mapping) in the checklist where applicable. Compare each host with its mapped input behaviour. A native gesture cannot excuse a missing visible control. Treat other differences as gaps unless accepted by the user.

Use the [TypeScript e2e comparison](visual-journeys.md) for every UI flow. Require the same e2e test ID, fixture, profile and ordered checkpoint captures. Include the browser column whenever web is selected. Missing captures leave visual review open.

## Name the reference and the accepted differences

- Name a reference target for each screen in the brief. This is usually the first target to build the screen, or the one the user names. Review every other target against it.
- A mapped default treatment needs no separate approval. An additional accepted difference is a decision in `decisions.md` that the user settled. List it in `product.md` under the accepted differences, with the screen, the element, the form on each target and the platform reason. Examples are a system navigation or tab bar, a sheet in place of a side pane, a system picker, and haptics.
- Treat differences outside the map and accepted decisions as gaps. This includes a difference a worker chose because it is "simpler on mobile", "more native" or "a later task". An assumption recorded with `decide` does not become an accepted difference until the user confirms it.
- A platform convention changes the control. It does not remove the behaviour. When a sheet replaces a side pane, the sheet must show the same fields and actions.

## Inventory the reference screen

Before comparing anything, list the reference screen one line per element.

- **Controls:** every button, menu, search, filter, sort, view switch, selection control, row action and its result.
- **Content:** the fields on each row, group headers with their counts and totals, badges, tags, notes, footers and empty-state text.
- **Structure:** nesting levels, expand and collapse, previews such as "43 more", default expansion, pinned headers and the floating bars.
- **States:** default, empty, loading, error, selected, expanded, details open, disabled, dark appearance, the largest text size, and each width class the product supports.

Add each line that a person can see or do as a behaviour on the item (`item --behaviour`), so `next` shows a cell for it on every target. A screen inventory is a list of behaviours, not a description in the run record.

## Coordinate independent platform reviews

Before assigning implementation, put the review checklist in the active Reflex run record. Use one row per observable expectation and one result column per required platform, including the reference. Name the item, fixture, starting state, input and expected result. Give every implementation and review thread the same checklist, page map, default exclusions and accepted differences. Use `item --ui` for visual checks across selected hosts or `item --motion` for both visual and motion checks. Pin the reference, fixture and expectations with `--review-spec` as described in [receipts](evidence-and-resumption.md#receipts). Follow [Amp implementation threads](amp-threads.md) when coordinating in Amp. When the user changes the design, update the checklist, notify all affected threads and reopen the affected checks.

For iPhone Duo, include [pose and Split View checks](iphone-duo.md#verify-on-duo) in the iOS column of the same journey. Check each affected placement even when the width class stays the same.

Cover these four questions for each platform. Replace each example with the feature's actual acceptance check; if a category does not apply, say why.

| Review area | Example check on a dismissible overlay | Evidence to inspect |
| --- | --- | --- |
| Interaction | Release a short drag, commit a longer one, then dismiss. Does the original item still have its unsent draft and focus? | Drive the real control and assert the resulting item, value and focus. Repeat intermittent inputs and report successes out of attempts. |
| Visuals | Do the same rows, actions and selection cues fit at compact and expanded widths without clipping? | Compare screenshots of the same content and state at matched widths, text sizes and appearances. |
| Animation | Does the overlay track the drag and settle correctly on release, reversal and interruption? | Align recordings at the input; inspect the first change, intermediate frames and settled state, including reduced motion. |
| Visual effects | Does the background lose contrast before foreground labels become readable, in both directions? | Compare the same progress points for blur, tint, opacity and layering against the reference or the accepted native treatment. |

Assign an independent review thread to each required platform. Provide the revision it can run, the reference captures and the checklist. Ask reviewers to exercise the integrated build and compare the results with both the expected outcome and the reference. Implementers' reports help reviewers find the scenario; they do not clear its checks. If independent review or a target is unavailable, leave the affected checks open and name what is missing.

For each cell keep only the latest result, reviewed revision and a receipt or evidence link. The coordinator compares the reports across platforms, sends each mismatch and its reproduction to the owning implementation thread, then has the independent reviewer repeat the same check on the repaired integration revision. Recheck other hosts when a shared change affects them. Close parity only when each applicable cell matches or cites a user-accepted difference; hand off any unresolved cell with its owner and next check.

## Compare captures

1. Capture the reference and each target from the same fixture. Use the same logical width, appearance, text size and state for each capture. Use the core's sample data so every target shows the same rows.
2. Put the captures side by side and check them against the inventory one line at a time. Compare content and order as well as presence: the same row fields, strings, number and date formats, sort order and default expansion.
3. Compare the design tokens: colour roles, type steps, spacing, radii, and the current, selected and disabled treatments. For app-drawn controls a value outside the token source is a gap. For mapped system controls check the specified native treatment and fallback.
4. Use `<target>:journey` with `--behaviour` for individual behaviour results. Use item-level `<target>:visual` and `<target>:motion` receipts for executed comparisons, with `passed`, `failed` or `blocked` and a link to the relevant evidence. Keep raw test output out of the checklist.

Each passing comparison needs distinct reviewer and implementer IDs, the full reviewed SHA and evidence. Source reading can find a gap. It cannot close one. Close a gap with a capture of the state that showed it.

## Report gaps

- Record an observed absence as `missing`, a wrong result as `failed` and a user-accepted difference as `different` with its decision ID. A check you could not run is `blocked`, not evidence that the behaviour is missing. When you would write "simpler on iOS" or "web only" in a final reply, either fix the gap or ask the user whether to accept it, and restate what each target shows.
- Before building a difference outside the default styling exclusions and agreed map, ask the user and record the decision. Do not record it after it ships.
- Do not close a work item while any inventory line is `missing` on a required target, or `different` without a decision.
- When a slice cannot include a whole screen on one target, record the missing behaviours on that target and name the follow-up item. Do not add a smaller version of the screen and mark it present.

## Review checklist for a pull request

- Each changed screen changes on every required target in the same pull request. If not, the pull request names the item and the missing receipts for each other target.
- The pull request includes captures of each target in each changed state, from the same fixture.
- Visible constants (strings, timings, sample data, icon names and token values) come from the shared source, not from a literal in a host.
- When a change replaces system chrome, the pull request lists every control that chrome hosted and shows where each one went.
- Each control that is disabled or hidden on only one target cites the decision that allows it.
- Each difference outside the mapped defaults cites an accepted decision listed in `product.md`.
