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

Inventory every planned route and its parent. For each page, write the accessibility tree as **app frame → navigation → page → detail → transient surface**. Record each node's name, role, stable ID, visibility condition, action and return focus. Reuse a named shell across pages and spell out each page's differences. Mark absent levels explicitly.

Classify each region as shell chrome, a navigation pane or a temporary overlay. Specify its measured container, size ranges and exact boundary behaviour. Resolve each breakpoint once. Use the [pane snapshot](pane-navigation.md) for path visibility. A rail outside the path can adapt separately. Host CSS must never hide a pane the snapshot exposes.

Before assigning hosts, map [edge gestures, control locations and touch bounds](platform-interactions.md). Name the owner of Back, the outcome of commit and cancellation, and the visible alternative to each gesture.

### Example · Transactions with a selected entry

Shared hierarchy: account frame → main navigation → Transactions (search, filters, list) → transaction details (Edit, Close) → edit dialog (Save, Cancel). The list and detail are path panes. The navigation rail is shell chrome. The dialog is transient.

This example shows all three hosts after Android joins. Choose shell chrome from the outer safe window. A rail must never toggle based on space it consumes. Check compact height and keyboard visibility as well as width.

On iOS, use the horizontal size class. At compact width, use native tabs and show the list or the selected detail with Back. At regular width, keep sidebar access and show the list beside the detail with Close. Edit opens a sheet in either layout. For [iPhone Duo](iphone-duo.md), map the list’s filters, the detail’s actions and the sheet’s controls as the safe area and bar placement change.

On web and Android, replace these illustrative thresholds with project decisions. Measure pane capacity in the remaining space after shell chrome.

| Outer window width | Web | Android |
| --- | --- | --- |
| Compact, below 600 CSS px or 600 dp | Bottom navigation, list or selected detail with Back | Same layout, system Back also returns |
| Medium, 600 to below 840 in host units | Rail, one pane, Edit opens a dialog | Same rail, pane and dialog, handle IME insets |
| Expanded, at least 840 in host units | Rail, list beside detail, Close restores list focus | Same layout, avoid any separating hinge |

In this example, web and Android require at least 720 usable units for the pair of panes and 480 units of height. In an expanded window with less space or a separating hinge that obscures either pane, keep expanded chrome and fall back to one pane with the selected transaction.

On every host, retain the active item, draft, selection, scroll anchor and logical focus on resize, fold or rotation. Closing Edit returns focus to Edit. Closing the detail returns to the originating row. Check just below and at each threshold in both directions, with populated and empty states, large text and the keyboard open where relevant.

## Set control styling before implementation

| Control | Web and Android | iOS | What still has to match |
| --- | --- | --- | --- |
| Navigation, tab bars and toolbar actions | Same component treatment, hierarchy, icon roles, colours and states at equivalent sizes | Use native Liquid Glass where supported, otherwise the system fallback | Destinations, order, labels, action availability and results |
| Floating action or selection bar | Same solid surface, edge, shadow and spacing tokens | Native Glass when appropriate, with accessible system fallback | Actions, selection count, clearance and focus |
| Content, rows and custom controls | Shared tokens and layout | Same content treatment, no blanket glass effect | Copy, values, grouping, type hierarchy and interaction |

List the actual controls covered in the page map, including any native system spacing. Let the OS handle native material and accessibility preferences. Do not simulate iOS glass on web or Android. Treat only the listed material and system-drawn geometry as default styling exclusions. Check contrast, legibility, hit areas, safe areas and interaction on every host. A missing search action or clipped label is a gap even inside a native toolbar.

Give the map to reviewers before implementation. Record a matching default treatment as `present` when its behaviour passes. A departure beyond the map or a different behaviour still needs a user decision under [visual parity review](visual-parity-review.md).
