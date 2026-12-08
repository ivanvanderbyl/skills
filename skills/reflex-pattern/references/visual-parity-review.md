# Visual parity review

Read this reference before you accept a host's UI change, review a pull request that changes any target's screens, or report a work item as done. Shared state, a shared journey and a green build do not show that the screens match. A target can pass every check and still lack a control, a column, a nesting level or a state that the reference has.

Every visible difference between targets is a gap until the user accepts it for a platform-specific purpose. Find gaps by comparing captures against an inventory, record them, and fix them or ask about them. Do not describe them as simplifications.

## Name the reference and the accepted differences

- Name a reference target for each screen in the brief. This is usually the first target to build the screen, or the one the user names. Review every other target against it.
- An accepted difference is a decision in `decisions.md` that the user settled. List it in `product.md` under the accepted differences, with the screen, the element, the form on each target and the platform reason. Examples are a system navigation or tab bar, a native material such as Liquid Glass, a sheet in place of a side pane, a system picker, and haptics.
- Treat every other difference as a gap. This includes a difference a worker chose because it is "simpler on mobile", "more native" or "a later task". An assumption recorded with `decide` does not become an accepted difference until the user confirms it.
- A platform convention changes the control. It does not remove the behaviour. When a sheet replaces a side pane, the sheet must show the same fields and actions.

## Inventory the reference screen

Before comparing anything, list the reference screen one line per element.

- **Controls:** every button, menu, search, filter, sort, view switch, selection control, row action and its result.
- **Content:** the fields on each row, group headers with their counts and totals, badges, tags, notes, footers and empty-state text.
- **Structure:** nesting levels, expand and collapse, previews such as "43 more", default expansion, pinned headers and the floating bars.
- **States:** default, empty, loading, error, selected, expanded, details open, disabled, dark appearance, the largest text size, and each width class the product supports.

Add each line that a person can see or do as a behaviour on the item (`item --behaviour`), so `next` shows a cell for it on every target. A screen inventory is a list of behaviours, not a description in the run record.

## Compare captures

1. Capture the reference and each target from the same fixture. Use the same logical width, appearance, text size and state for each capture. Use the core's sample data so every target shows the same rows.
2. Put the captures side by side and check them against the inventory one line at a time. Compare content and order as well as presence: the same row fields, strings, number and date formats, sort order and default expansion.
3. Compare the design tokens: colour roles, type steps, spacing, radii, and the current, selected and disabled treatments. A value that does not come from the token source is a gap, even when it looks close.
4. Record each target's result per behaviour with `receipt --check <target>:visual --evidence <capture>`. Use `present`, `missing`, or `different --decision D-NNN`.

Source reading can find a gap. It cannot close one. Close a gap with a capture of the state that showed it.

## Report gaps

- Report each gap as `missing` or `different`. Never report a work item as done with a gap listed as a limitation. When you would write "simpler on iOS" or "web only" in a final reply, either fix the gap or ask the user whether to accept it, and restate what each target shows.
- Before building a platform-specific difference, ask the user and record the decision. Do not record it after it ships.
- Do not close a work item while any inventory line is `missing` on a required target, or `different` without a decision.
- When a slice cannot include a whole screen on one target, record the missing behaviours on that target and name the follow-up item. Do not add a smaller version of the screen and mark it present.

## Review checklist for a pull request

- Each changed screen changes on every required target in the same pull request. If not, the pull request names the item and the missing receipts for each other target.
- The pull request includes captures of each target in each changed state, from the same fixture.
- Visible constants (strings, timings, sample data, icon names and token values) come from the shared source, not from a literal in a host.
- When a change replaces system chrome, the pull request lists every control that chrome hosted and shows where each one went.
- Each control that is disabled or hidden on only one target cites the decision that allows it.
- Each difference left in place cites an accepted decision listed in `product.md`.
