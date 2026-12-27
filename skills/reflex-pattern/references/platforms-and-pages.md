# Platform selection and page maps

Before building a new app or migrating a screen, write the plan in `.reflex/product.md`. Link longer page maps from there. Reuse settled choices and update only affected pages on later runs.

## Select the platforms and core

Use the brief, supported releases and existing decisions. If a new project's platforms or core are genuinely unclear, ask for those choices together. Continue mapping known pages while they are open. Avoid adding a platform because a tool is installed or dropping one because its runner is absent.

Record one row per platform. This example starts with two hosts.

| Platform | Scope | Characteristics to record |
| --- | --- | --- |
| Web | Selected | Supported browsers, available content width in CSS px, pointer, touch, keyboard, history and zoom |
| iOS | Selected | Minimum OS, usable width in pt, size classes, safe areas, Dynamic Type, keyboard, split view and Glass availability |
| Android | Deferred | On selection, record minimum API, window width and height in dp, font scale, insets, fold constraints and system Back |

Record the chosen [core and bindings](core-and-contract.md), source paths and decision IDs. Declare `core` and only selected hosts with [target commands](evidence-and-resumption.md#targets-and-work-items). A single selected host still uses the shared boundary. Keep the other platforms in the selection table without claiming coverage.

When scope changes, record a superseding decision, update the table, and add or defer the target. Extend or retire the relevant map columns and checks, brief affected workers again and inspect `next`. Carry existing behaviours into every new host. Missing hardware, time pressure or failed tests cannot change scope.

## Map the shell and hierarchy

Inventory every planned route and its parent. Define each shared shell once, including its navigation, controls and input rules. Use the [page map template](#page-map-template) for each page. Name the shell it inherits and record only the page’s differences. Mark absent levels in the accessibility tree as `none`. Omit sections that do not apply.

Classify each region as shell chrome, a navigation pane or a temporary overlay. Specify its measured container, size ranges and exact boundary behaviour. Choose a rail from a width that the rail itself cannot change. Use the [pane snapshot](pane-navigation.md) for path visibility. Host CSS must never hide a pane the snapshot exposes.

Before briefing implementers, map [edge gestures, control locations and touch bounds](platform-interactions.md) and name the [shared journey checkpoints](visual-journeys.md). For [iPhone Duo](iphone-duo.md), distinguish changes to the safe area, reserved regions and bars from changes to pane capacity.

### Page map template

Copy the Markdown into `.reflex/product.md` or a page map linked from it. Replace the braces with project facts. Add one row per node, layout rule and checkpoint. Cover every selected host and supported size, grouping identical cases.

```markdown
### {Page name} · `{route}`

#### Hierarchy

{Shared frame} → {navigation and current destination} → {page} → {detail} → {transient surface}

{Parent route, ordered path of panes and surfaces outside the path.}

#### Controls

| Accessible name | Role | Stable ID | Visible when | Action | Return focus |
| --- | --- | --- | --- | --- | --- |
| {Name} | {Role} | `{id}` | {Condition} | {Outcome} | {Target} |

#### Layout

| Host and available space | Navigation | Panes and controls | Transient surface |
| --- | --- | --- | --- |
| {Host, measured container, range and units or size class} | {Shell placement} | {Capacity, placement and fallback} | {Presentation} |

{Touch bounds, control styling and native spacing.}

#### Adaptive behaviour

- {Resize, rotation and folding: what moves, what stays visible and what state survives.}
- {Safe areas, reserved regions, bar placement and how to reach actions in overflow.}
- {Keyboard, compact height, large text and zoom.}

#### Navigation

- {Back and gesture owner by host, visible alternative and destination on completion.}
- {Dismissal order, commit, cancellation, history and focus restoration.}

#### Verification

`{flow}.e2e.ts` · {Shared fixture and starting state}

| Checkpoint | Action | Expected result |
| --- | --- | --- |
| `{label}` | {Input or change of space} | {Observable content, state and focus} |

#### Exceptions

- Approved: {Decision ID, affected hosts, difference and reason.}
- Open: {Unresolved question, separate from approved behaviour.}
```

### Worked example · Transactions · `/transactions`

This example includes all three hosts after Android joins. Use the project’s own thresholds, identifiers and decisions in a real map.

#### Hierarchy

Account frame → Main navigation (Transactions selected) → Transactions → Transaction details → Edit note

Transactions is a root destination. The list and its detail (`/transactions/{id}`) form the pane path. Main navigation belongs to the account shell. Edit note overlays the detail.

#### Controls

| Accessible name | Role | Stable ID | Visible when | Action | Return focus |
| --- | --- | --- | --- | --- | --- |
| Transactions | List pane | `transactions` | Snapshot includes list | None | None |
| Transactions | Heading | `transactions-title` | List visible | None | None |
| Search transactions | Search field | `transactions-search` | List visible | Filter by merchant | Search field |
| Pending only | Switch | `pending-only` | List visible | Toggle the pending filter | Switch |
| Open {merchant} | Button | `transaction-{id}` | List visible and row matches filters | Open detail and focus its heading | Originating row |
| No matching transactions | Status | `no-matches` | List visible with no matches | None | None |
| Transaction details | Detail pane | `transaction-detail` | Snapshot includes detail | None | Originating row |
| {Merchant} | Heading | `detail-title` | Detail visible | None | None |
| Note: {saved note} | Text | `detail-note` | Detail visible | None | None |
| Back to transactions | Link on web, button on mobile | `detail-back` | Detail alone | Return to list | Originating row or list heading on direct entry |
| Close | Button | `detail-close` | Detail beside list | Remove detail | Originating row |
| Edit | Button | `edit-note` | Detail visible | Open editor and focus Note | Edit |
| Edit note | Dialog | `note-editor` | Editing | Contain focus | Edit |
| Note | Text field | `note` | Editing | Change draft | Note |
| Cancel | Button | `note-cancel` | Editing | Discard draft | Edit |
| Save | Button | `note-save` | Editing | Commit note and dismiss | Edit |

#### Layout

Web uses CSS px and Android uses dp. The outer safe window sets the navigation. Measure usable space for panes after subtracting shell chrome.

| Host and available space | Navigation | Panes and controls | Transient surface |
| --- | --- | --- | --- |
| Web and Android, below 600 wide | Bottom bar | List or selected detail with Back | Dialog |
| Web and Android, 600 to below 840 wide | Leading rail | One pane as at compact width | Dialog |
| Web and Android, at least 840 wide | Leading rail | List beside detail with Close if at least 720 wide and 480 high remain and no hinge obscures either pane. Otherwise keep one pane with Back on detail. | Dialog |
| iOS, compact horizontal size class | Native tabs | List or pushed detail with Back | Sheet |
| iOS, regular horizontal size class | Sidebar access | List beside detail with Close | Sheet |

Without a selection the list fills the available space. Search and Pending only sit above the list. Edit sits in the detail toolbar. Cancel and Save sit in the dialog’s action row or the sheet’s toolbar.

Web and Android share solid controls. iOS uses system spacing and native Liquid Glass or its fallback for navigation and toolbar buttons. Minimum touch targets are 44 × 44 pt on iOS, 48 × 48 dp on Android and 48 × 48 CSS px on web.

#### Adaptive behaviour

- When two panes fit, reveal the list beside the selected transaction. When only one fits, keep the detail. Resize, rotation and folding preserve the item, filters, list scroll anchor, draft, text selection and logical focus without adding history.
- On a partially folded Duo at regular width, inset only the controls that meet the centre division. Keep both panes and the same path. Remove the gap when the division clears.
- Keep controls inside the safe area and clear of the cameras. Let iOS place bars vertically or horizontally. Keep filters with the list. If Edit overflows, use More → Edit.
- With large text or zoom, wrap merchant names and stack the filters. Scroll the focused Note field above the keyboard and keep Cancel and Save reachable at compact height. On Duo, minimise tabs before displacing editing actions.

#### Navigation

- iOS owns the leading-edge pop. Android owns Back on both edges. Completing Back from a pushed detail returns to the row and keeps the path for Forward. Close removes the paired detail from the path. A cancelled gesture leaves the item, draft and focus intact.
- The browser owns history gestures. Opening a row and opening Edit each add one entry. Back and Forward restore the destination once. A direct link offers a visible parent link to Transactions.
- If the keyboard consumes Back, stop there. Cancel, Escape, Back from the editor and a completed sheet dismissal discard the draft. Save commits it. Both outcomes return focus to Edit.

#### Verification

`transactions.e2e.ts` · Start narrow with Harbour Books (posted), Station Market (pending) and Harbour Café (pending, ID `42`, note “Tea”).

| Checkpoint | Action | Expected result |
| --- | --- | --- |
| `filtered` | Search for “Harbour” and enable Pending only | Only Harbour Café remains. |
| `detail` | Open `transaction-42` | Only the detail is visible. Its heading, Harbour Café, has focus. |
| `paired` | Widen to two panes. On Duo, partially fold while still at regular width. | The filtered list appears beside Harbour Café. Both panes stay visible and controls clear the fold. |
| `draft` | Open Edit, replace “Tea” with “Lunch”, then narrow | Note retains “Lunch” and focus. Cancel and Save remain reachable. |
| `discarded` | Cancel | Harbour Café still shows “Tea”. Edit has focus. |
| `saved` | Edit again, enter “Lunch” and save | Harbour Café shows “Lunch”. Edit has focus. |
| `returned` | Go back | The filtered list returns with focus on `transaction-42`. |
| `empty` | Search for “Books” with Pending only still on | The list shows “No matching transactions”. Both filters remain available. |

Check just below and at each threshold in both directions, with populated and empty lists, large text and the keyboard open where applicable. Check Close separately in the paired layout and cancel an interactive dismissal mid-gesture with a draft present.

#### Exceptions

- Approved: Example decision `D-014` uses a sheet for Edit note on iOS to support native drag dismissal. Web and Android use a dialog.
- Open: Should the empty state offer a button to clear both filters?

## Set control styling before implementation

| Control | Web and Android | iOS | What still has to match |
| --- | --- | --- | --- |
| Navigation, tab bars and toolbar actions | Same component treatment, hierarchy, icon roles, colours and states at equivalent sizes | Use native Liquid Glass where supported, otherwise the system fallback | Destinations, order, labels, action availability and results |
| Floating action or selection bar | Same solid surface, edge, shadow and spacing tokens | Native Glass when appropriate, with accessible system fallback | Actions, selection count, clearance and focus |
| Content, rows and custom controls | Shared tokens and layout | Same content treatment, no blanket glass effect | Copy, values, grouping, type hierarchy and interaction |

List the actual controls covered in the page map, including any native system spacing. Let the OS handle native material and accessibility preferences. Do not simulate iOS glass on web or Android. Treat only the listed material and system-drawn geometry as default styling exclusions. Check contrast, legibility, hit areas, safe areas and interaction on every host. A missing search action or clipped label is a gap even inside a native toolbar.

Give the map to reviewers before implementation. Record a matching default treatment as `present` when its behaviour passes. A departure beyond the map or a different behaviour still needs a user decision under [visual parity review](visual-parity-review.md).
