# Graphical design guide

How the design language **Graphical** is defined, built and applied, so any project can reproduce it. The examples come from a personal finance app with an assistant, called "the assistant" here. Swap its destinations and trees for the target app's own, and keep the method, tokens and controls.

Graphical has three layers:

- **Written rules:** the design principles in section 1, the surface rules in section 3, and the verification steps in section 7.
- **One token source:** JSON token files built into CSS variables, a Tailwind 4 theme, Swift and Kotlin (section 2).
- **One shell control set:** buttons, view tabs, tags, dots, badges and floating bars (section 4). Port it first.

## Pattern lineage: Slack, then Amp, then Graphical

The shell's patterns come from **Slack**, by way of Amp. The shell was first described as "like Amp", and that is accurate: Amp's mobile chat navigation (the circular sidebar button, a sliding conversations drawer, the floating tab bar) was the direct reference. But Amp's layout is itself built on Slack's. Treat Slack as the source of truth for structural and interaction patterns, and read Amp as one well-made application of them.

Slack patterns the shell follows:

| Slack pattern | Graphical equivalent |
| --- | --- |
| A narrow icon rail on the far left for top-level destinations, with unread badges | The 56px web rail: New chat, Home, Inbox (count badge), Transactions, Reports |
| A resizable, collapsible sidebar of conversations, grouped under section headings | The conversations list (216px to 400px), grouped under "This week" and "October" |
| Unread shown with a dot or bold row, and attention needed shown with a badge | `.gc-dot` on an unread conversation, `.gc-tag` "Needs you" when the assistant is waiting |
| Threads and details open in a pane beside the conversation, not as a new page | Artifacts open as `[Chat \| Artifact]`; transaction details open as a resizable split |
| A composer pinned to the bottom, with attach on the left and send on the right | The chat composer: attach, one input, accent send button |
| On a phone, the sidebar sits behind the content and slides in | The drawer under 768px, with the page sliding right |
| Activity collected in one place | The Inbox: replies, requests and changes, newest first |

When a pattern question has no answer in this guide, look at how Slack solves it before inventing something new: for example search, jump-to (Cmd+K), mentions, notification states, a "Later" or saved list, and keyboard shortcuts. Take the *pattern*, not Slack's look. The visual layer stays Graphical: tokens, colours, type and corners as set out below.

## Guiding principle: design the shell as an accessibility tree

Get the **shell layout** right before any screen's look. Design every screen as its accessibility tree first: what the page is, where it sits under navigation, its title, its one primary action, its controls, and the detail views and transient surfaces it opens. Layout and styling come after.

The same tree serves web, iOS and Android. A platform changes only **where** a node is placed (a rail or a bar, a split or a sheet), never **whether** it exists or **where it sits in the hierarchy**. This holds even while only the web app is being built: a web screen whose tree can't be placed on a phone is not finished.

Each node in the trees below reads *name: what it lets the person do or understand*. `[when …]` marks a conditional node, and indentation means "opened from" or "belongs to".

### The five depths

Every node in the product belongs to exactly one depth.

| Depth | What it is | Landmark or role | Examples |
| --- | --- | --- | --- |
| 0 · App frame | Holds everything; never changes between pages | Document, `banner` for space and person | The space (Personal or Team), the signed-in person |
| 1 · Navigation | Where the person can go, what they can return to, and the assistant | `nav "Main"`, `aside "Conversations"`, `search "Ask"` | Destinations (Home, Inbox, Transactions, Reports), New chat, the conversations list, the Ask bar |
| 2 · Page | One destination or one conversation: one title, at most one primary action | `main` with one `h1` | Inbox, an Inbox entry, Transactions, a chat |
| 3 · Detail | One item from the page, shown beside it or over it; never a new destination | `aside` with its own `h2` and a close control | Transaction details, an open artifact |
| 4 · Transient | A choice or edit that ends and returns focus where it came from | `menu`, `dialog`, popover, `toolbar` | Options menus, Change category, filters, the selection bar |

Rules for depth:

- **A detail is never a page.** On a wide screen it opens beside the page (a split); on a narrow screen it covers the page (a sheet). Either way it keeps the page's place in navigation, and closing it returns to the same scroll position and selection.
- **A page is reached from navigation, or from another page as a child** (an Inbox entry under the Inbox). A child page has Back to its parent, not the sidebar button.
- **Transient surfaces never navigate.** They complete or cancel and give focus back to the control that opened them.
- **Escape walks up the tree one level at a time:** a transient surface closes, then a detail closes, then the selection clears.

### The shell

```text
App (app frame)
├─ Space and person (banner)
│  ├─ Space (menu): show which space this is, and switch it
│  │  ├─ Personal
│  │  └─ Team
│  │  (a dot on the trigger when the other space has unread Inbox entries)
│  └─ Account (avatar menu): the signed-in person
│     ├─ Sharing
│     ├─ Notifications
│     ├─ Settings
│     └─ Sign out
├─ Navigation
│  ├─ New chat: start a conversation with the assistant
│  ├─ Main (nav)
│  │  ├─ Home: where things stand today
│  │  ├─ Inbox: what changed or needs me (unread count)
│  │  ├─ Transactions: review and categorise them
│  │  └─ Reports: trends and summaries
│  └─ Conversations (aside)
│     ├─ Search conversations: find an earlier conversation
│     ├─ This week (list)
│     │  └─ Conversation row: reopen it (unread dot, "Needs you" tag)
│     └─ October (list)
│        └─ Conversation row
├─ Hide or show conversations [when web, 768px and wider]: make room for the page
├─ Open sidebar [when under 768px]: reveal navigation and conversations
├─ Page (main): the current destination, entry or conversation
└─ Ask (search) [hidden while a chat, a sheet or a dialog is open, and while the selection bar shows]
   ├─ Ask about <this screen> (field): start a conversation with the current screen attached as context
   └─ Voice: ask by speaking
```

**Space and person live in the app frame, on every page.** No page puts its own space switcher or avatar in its header. The space is the scope of everything below it: changing it changes the Inbox, the destinations and the conversations list together. The avatar menu holds account things only, never page actions.

**The Ask bar is on every page.** Its placeholder names what it attaches, from the page or the open detail: "Ask about your Inbox", "Ask about this entry", "Ask about this account", "Ask about these transactions" (with the current filters and month). Sending creates a conversation with that context and opens the chat, which then shows the conversation's own composer. Rules:

- One bar, one place to ask. Pages don't add their own "Ask" buttons.
- The bar has no recent-conversations button: the conversations list in navigation already holds them (one home per fact).
- It yields to anything above the page: a chat, a sheet, a dialog, and the selection bar. Only one floating bar shows at a time, so the selection bar replaces it while rows are selected and it returns when the selection clears.
- Its context is visible, never implied: the placeholder says what the assistant will see before the person types.

### How each posture places the same tree

For Reflex, use the project’s platform selection and page maps throughout this guide. The dimensions and platform groupings below describe the example app. Keep web and Android controls visually aligned at equivalent sizes. Prefer native Liquid Glass on supported iOS shell controls with system fallbacks. Never remove a control to match platform chrome. The CSS treatment in the example only previews the iOS material in a browser.

| Tree node | Web, 768px and wider | iOS or Android, 768px and wider | Any platform under 768px |
| --- | --- | --- | --- |
| Space (menu) | Top of the rail, a square with the space's initial and a tooltip naming it (as Slack places the workspace) | Top of the sidebar, a pill with the space's name | Top of the drawer, a pill with the space's name |
| Account (avatar menu) | Foot of the rail | Top of the sidebar, beside the space | Top of the drawer, beside the space |
| Main (nav) | 56px icon rail on the far left, named by tooltips | Labelled bar under the conversations | Labelled floating bar under the conversations, inside the drawer |
| New chat | Top of the rail | Beside the bar | Beside the bar |
| Conversations | Resizable column beside the rail, collapsible | Always shown, resizable | Drawer behind the page |
| Page | Remaining width | Remaining width | Full screen; the sidebar button opens the drawer |
| Detail | Split beside the page (840px view width and wider) or a sheet over the view | Same as web | Sheet over the whole page |
| Transient | Popover, menu or dialog | Same, or a native sheet | Same, or a bottom sheet |
| Ask bar | Floating at the foot of the page, centred on the page column (720px at most) | Floating at the foot of the page, glass on iOS | Floating at the foot of the page, above the safe area |
| Selection bar | Floating, centred on the list, in place of the Ask bar | Floating, glass on iOS | Floating above the footer |

The hierarchy column on the left never changes. Only the placement columns do.

### The page template

Every page header follows one order, so a person, a screen reader and an agent find the same things in the same places:

```text
Page (main)
├─ Way out: Open sidebar [when top-level, under 768px] or Back to <parent> [when a child page]
├─ Title (h1): name the page
├─ View tabs [when the page has peer views]: switch between them
├─ Page actions: the primary action first, then secondary actions
├─ More options (menu): utilities that are not on the primary path
└─ Content
   ├─ Filters and controls: narrow or reorder what is shown
   ├─ The list, document or conversation
   └─ Empty state [when nothing to show]: what is missing and one next action
```

Rules for the page:

- **One title, one primary action.** The primary action is the only solid (white on black) button on the page. Peer alternatives sit at the same level, and utilities go in More options.
- **Controls sit above what they control.** View tabs and filters come before the list; a selection bar belongs to the list.
- **Name every node.** Every control has a visible label, or an `aria-label` when it is an icon. Use the same identifier on every platform: `aria-label` on the web, `.accessibilityIdentifier` in SwiftUI, `Modifier.testTag` in Compose.

### Inbox (`/`)

Primary task: see what changed or needs me, and open it.

```text
Inbox (main)
├─ Open sidebar [when under 768px]
├─ Inbox (h1)
├─ Inbox options (menu)
│  ├─ Mark all read
│  └─ Bring back Done
├─ Show (segmented control): All · Unread · Waiting on you
├─ Inbox entries (list)
│  └─ Entry: open it (unread, name, tag, notice, when)
└─ You're all caught up [when the list is empty]
```

The Inbox has no primary action: opening an entry is the task. The Ask bar reads "Ask about your Inbox".

### Inbox entry (`/inbox/$entryId`), a child page of the Inbox

Primary task: understand the change and act on it.

```text
Entry (main)
├─ Back to Inbox
├─ Page actions
│  ├─ Done: file the entry and return to the Inbox
│  └─ Entry options (menu)
│     └─ Mark unread
├─ Context, then the entry name (h1)
├─ Latest change (region) [when the entry has a change]
│  ├─ Tag and when
│  ├─ Summary
│  └─ Figures (label and amount)
├─ <The change's action> [when the entry has a change], such as Approve: the primary action; asks a person to confirm
└─ History (h2, timeline)
   └─ Event: title and time
```

The entry has no Ask button of its own: the Ask bar reads "Ask about this entry" and attaches it.

### Transactions (`/transactions`)

Primary task: review and categorise transactions.

```text
Transaction history (main region)
├─ Open sidebar [when under 768px]
├─ Transactions (h1)
├─ Transaction views (nav): By category · By date · Uncategorised (count) · Transfers (count)
├─ Tools
│  ├─ Search: show the search field
│  │  └─ Search transactions (field) [when open]
│  ├─ Find transfers
│  ├─ Refresh
│  └─ More options: open Display
│     └─ Display (popover): Group by, Sort
├─ Month: Previous month · the month · Next month
├─ Transaction filters
│  ├─ Add filter (popover)
│  │  └─ Filter by (search) and fields
│  └─ Filter chip: Remove <field> filter
├─ Transactions table
│  ├─ Column headers: Sort by <column>
│  ├─ Group row: select every transaction in the group · Expand or collapse the group
│  └─ Transaction row: select it · open its details · Change category for <merchant>
├─ Footer: count and note
├─ Selected transactions (toolbar) [when any are selected]
│  ├─ Count and total
│  ├─ Category: the primary action for the selection
│  │  └─ Change category (dialog)
│  │     ├─ Search categories
│  │     ├─ Category options (current one marked)
│  │     ├─ Summary (status)
│  │     ├─ Cancel
│  │     └─ Apply
│  └─ Clear
└─ Transaction details (aside, depth 3) [when a row is open]
   ├─ Merchant name (h2)
   ├─ Change category: open Change category
   ├─ Close details
   ├─ Amount
   └─ Facts: Date, Account, Category, Statement
```

The Ask bar reads "Ask about these transactions" and attaches the view, filters and month; with details open it reads "Ask about <merchant>". While rows are selected, the selection bar takes its place.

The resize handle between the list and the details ("Resize details") is part of the split posture, not of the tree. On a narrow screen the same details appear as a sheet with the same nodes.

### Chat with the assistant

Primary task: ask the assistant, read the answer, and act on its findings.

```text
Chat (main)
├─ Open sidebar [when under 768px]
├─ Conversation title (h1), with what it is about ("With the assistant · Personal")
├─ Close chat: return to the page underneath
├─ Conversation (log)
│  ├─ The assistant's message
│  ├─ Artifact card: open the artifact (title, one figure, sparkline or tag)
│  ├─ Approval [when the assistant asks to make a change]: Approve, Deny, Allow for this conversation, Always allow
│  └─ Suggestions: put a suggested question in the composer
├─ Composer (form)
│  ├─ Add attachment
│  ├─ Reply (field)
│  └─ Send message, or Talk when the field is empty
└─ Artifact viewer (region, depth 3) [when an artifact is open]
   ├─ Artifact title (h2)
   ├─ Expand artifact or Restore split view
   ├─ Close artifact
   └─ The artifact's own controls, such as a month picker, which also update its card
```

The Ask bar is hidden in a chat: the chat's composer is where the person writes. The heading names the space the conversation runs in, from the app frame.

Give each conversation its own route (such as `/chat/$conversationId`) so it can be linked to and restored on reload. A chat that only covers the current page loses both.

### Checking a tree

The trees are tested, not just drawn:

- ui-sdk's agent test (`createAgent` from `@ui-sdk/<framework>/agent`) takes a snapshot of every control on the rendered route, fails if any has no name, then drives the page by those names. An action marked as needing confirmation (`data-agent-confirm`) is refused until a person approves it.
- Write each new screen's tree in its design doc first. The agent test then asserts that the names in that tree exist.
- Native end-to-end journeys find controls by the same identifiers on iOS and Android.

### Decisions that belong to the product owner

Drawing the trees surfaces product decisions. List them in the design doc and ask, rather than deciding them in code. Typical ones:

- Whether the space switcher and avatar sit in the app frame on every page.
- Whether to add an app-wide Ask bar, and whether its Voice button opens a voice conversation or dictates into the field.
- Whether a chat gets its own route.
- Which of several peer icon buttons in a tool row are primary and which belong in More options.
- Destinations with no page yet: draw their trees before building them.

## 1. Design principles

These rules decide the look more than the tokens do.

- **Minimal by default.** Every visible element must add information, enable an action, or give context the person needs. A plain product title is a complete header. Leave out eyebrow labels, filler subtitles, slogans, decorative badges and workflow narration such as "Saved on this browser".
- **Every fact has one home.** Prose explains why something matters, a KPI highlights a value, a chart shows a trend, and a table gives exact lookup. Don't repeat the same headline number at equal emphasis in all of them.
- **A small visual vocabulary.** Use the fewest text steps and weights that work, and give peer headings one style. Use regular weight by default, and don't bold a number just because it is a number. Try spacing and grouping before adding another size, colour, surface or divider.
- **Deliberate widths.** Prose sits in a readable column on a shared grid: a 680px chat column and a 720px page column. Never justify text, pad copy to fill a box, or use `<br>` to fix one viewport. Set `text-wrap: pretty` once at the app scope.
- **What looks interactive must be interactive.** Read-only values render as metadata, never with a button surface, chevron or pointer cursor. One shared control handles the same input across all views.
- **Empty states** say what is missing and give one next action, with no slogan.
- **Finish by subtraction.** For each subtitle, badge, caption or footer line, name what it contributes, and remove it if it contributes nothing.

## 2. Tokens

Keep tokens in four JSON files:

- `foundations.json`: space, radius, border, text steps, font roles, shadows, motion, icon and opacity.
- `color.light.json`: the palette and roles.
- `color.dark.json`: only what changes in dark mode.
- `contrast-pairs.json`: the pairs the contrast test checks, and the known gaps.

**Format.** DTCG-style JSON with two additions. Dimensions are bare numbers: px on the web, pt on iOS, dp or sp on Android. A colour may carry an opacity in `$extensions["graphical.alpha"]`. A role always points at a palette colour, never at a literal, and a test enforces it.

**Build.** A small custom resolver script (no Style Dictionary needed) writes:

| Output | Platform | Contents |
| --- | --- | --- |
| `graphical.css` | Web | `--gt-*` variables on `:root`; dark values on `.dark` and `[data-theme="dark"]`; durations set to 0ms under `prefers-reduced-motion` |
| `graphical.tailwind.css` | Web | A Tailwind 4 `@theme inline` block. It clears Tailwind's defaults (`--color-*: initial;` and so on) and maps the `--gt-*` variables, giving utilities such as `bg-canvas`, `p-m`, `rounded-s`, `text-s` and `shadow-m` |
| `graphical.json` | Tests, galleries | Every token resolved per mode |
| `ThemeTokens.generated.swift` | iOS | Palette, colour names, `Space`, `Radius`, `TextStep`, `Elevation`, `MotionToken` |
| `ThemeTokens.kt` | Android | `ThemeColors` (light and dark), `ThemeSpace`, `ThemeText` (sp), `ThemeMotion` and the rest |

Prefix the CSS variables (`--gt-`) so they never collide with Tailwind's unprefixed names or another stylesheet's. Add a test that fails when any generated output is out of date, so no platform can drift.

### Foundations (same in light and dark)

| Group | Values |
| --- | --- |
| Space | zero 0 · xxs 5 · xs 9 · s 14 · m 18 · l 28 · xl 37 · xxl 55 |
| Radius | zero 0 · xs 6 · s 12 · m 16 · l 23 · xl 33 · full 9999 |
| Border | none 0 · s 0.5 · m 0 · l 0. Edges are drawn as box shadows |
| Text (size / line height, letter spacing 0) | xxs 11/15 · xs 13/18 · s 15/22 · m 18/26 · l 26/35 · xl 39/44 · xxl 53/57 |
| Font | Timeless Grotesk for every role (ui, brand, editorial, data). Regular 500, medium and heavy 600. The free fallback is Hanken Grotesk Variable (`@fontsource-variable/hanken-grotesk` 5.3.0) |
| Shadow | m: y 8, blur 24, neutral-10 at 12% opacity. s and l are 0% opacity, so effectively flat |
| Small motion | 200ms `cubic-bezier(0.16, 1, 0.3, 1)`: controls, menus, small popovers |
| Large motion | 360ms `cubic-bezier(0.22, 1, 0.36, 1)`: dialogs, drawers, navigation surfaces |
| Popups and presses | Popup scale 0.96, press distance 1px |
| Icons | Lucide, outlined (`@lucide/solid` in Solid, `@lucide/svelte` in Svelte, `lucide-react` in React) |

### Colours

**Palette (light mode):**

| Name | Value | Use |
| --- | --- | --- |
| neutral-1 | `#ffffff` | Canvas |
| neutral-2 | `#fcfbfa` | Surface |
| neutral-3 | `#f5f4f1` | Muted surface, disabled fill |
| neutral-4 | `#eae7e1` | Hairlines, segmented track |
| neutral-5 | `#d3cdc0` | Edges |
| neutral-6 | `#a6a195` | Disabled text |
| neutral-7 | `#827d71` | Muted text, input edges |
| neutral-8 | `#5a554a` | Secondary text |
| neutral-9 | `#383329` |  |
| neutral-10 | `#000000` | Primary text, emphasis fill |
| color-1 | `#00c853` | Primary action and focus ring |
| color-2 | `#07376b` |  |
| color-3 | `#ffb8da` |  |
| color-4 | `#b6ebd8` | Balance emphasis fill |
| success | `#00906c` |  |
| warning | `#ffea00` |  |
| error | `#fc032d` |  |

**Roles:**

- **Surfaces:** canvas is neutral-1, surface is neutral-2, surface-muted is neutral-3.
- **Text:** text-primary neutral-10, text-secondary neutral-8, text-muted neutral-7, text-disabled neutral-6.
- **Edges and focus:** border-default is neutral-4 at 20%; focus is color-1.

**Dark mode** inverts the neutral ramp (neutral-1 `#000000` up to neutral-10 `#ffffff`) and repoints three roles: primary-foreground, on-emphasis and shadow. Everything else inherits from light mode. Every colour also has a `-transparent` variant at 20% opacity.

### Contrast

Test every pair in both modes: text needs 4.5:1 (WCAG 2.2 AA) and focus rings 3:1. List the pairs that fail as known gaps. Make the test fail if a pair outside the list fails, or if a listed pair starts to pass, so the list stays exact.

| Known gap | Mode | Measured |
| --- | --- | --- |
| Muted text (neutral-7) on surfaces | light | about 4.1:1, so used only for descriptions, never facts |
| Success as text | light, dark | about 4.0:1 |
| Error as text | light, dark | about 4.05:1 |
| White text on the warning fill | dark | fails; use a fixed dark ink on yellow |
| Green focus ring on light surfaces | light | about 2.2:1 |

This is why the shell adds a blue accent for focus and highlights (see section 4). To close the gaps: darken neutral-7, add `success-text` and `error-text` roles, use a dark ink on the warning fill, and make the focus ring at least 3:1.

## 3. Component treatments

Write effective token assignments for each component (Accordion through Toast), by variant, part, state and light or dark mode. Treat them as styling specs, not as an importable component API.

**Buttons** have five variants (primary, secondary, outline, ghost, danger), each with rest, hover, focus and disabled states. Shared values:

- radius `s` (12), vertical padding `s`, horizontal padding `l`, gap `xs`
- text `s`, font ui at medium weight, control size `l`
- primary: background color-1, text neutral-1
- outline: no fill, a neutral-4-transparent edge at border `s`, neutral-3-transparent on hover
- danger: background error
- disabled: neutral-3 fill, label in neutral-6

**Rules for every surface:**

- Set the native `border` to 0 and draw edges with `box-shadow`, for example `0 0 0 var(--gt-border-s) …`. A divider is a one-sided inset shadow. Adding an edge then never shifts layout.
- Use all parts of a text step together: size, line height and letter spacing.
- Never paste a computed value such as `14px` where a token such as `--gt-space-s` is meant. Grid ratios, breakpoints and content widths are structural and may be literal.
- Keep a real keyboard focus ring alongside any hover, selected or pressed style.
- Disabled, read-only, invalid, loading and complete are distinct states, not one reduced-opacity treatment.
- A portalled popup must carry the theme's CSS variables into its own DOM scope.

## 4. The shell control set

One set of web controls, used by every screen. Port this first. The class prefix here is `.gc-` (Graphical controls); rename it to suit the project, but keep one prefix.

| Element | Specification |
| --- | --- |
| Painted control height | `--gc-control` is 32px with a pointer and 40px at `max-width: 767px` or `pointer: coarse`. Large controls are 40px, or 44px on touch. Reserve separate [touch bounds](#interaction-defaults) even for compact controls. |
| `.gc-btn` | Variants: ghost (transparent), outline, solid and accent. Radius `--gt-radius-xs`, text `xs` at medium weight, horizontal padding `--gt-space-s`, 16px icons. A leading icon gets `--gt-space-xs` padding. `.gc-btn-icon` is square. `.gc-btn-lg` uses radius `s` and text `s` |
| Primary emphasis | The current destination, the current view tab and the main action of a group are white on black (neutral-10). Other buttons are outlined or have no surface |
| `.gc-segmented` view tabs | A 3px-padded track on neutral-4 with radius `xs + 3px`. The active segment is a neutral-10 pill at radius `xs`. Counts use `tabular-nums` |
| `.gc-tag` | 20px high, amber fill with a 1px inset edge, text `xxs` at medium weight. Used for "Needs you" and "14 unfiled" |
| `.gc-dot`, `.gc-badge` | An 8px dot or a 16px count badge in the accent colour, with a 2px canvas ring so it sits cleanly on an icon corner |
| `.gc-float` | Floating bars (navigation bar, selection bar, Ask bar). On web and Android: solid canvas, `--gt-shadow-m` and a 1px edge. On `[data-platform='ios']`: glass, the canvas mixed to 72% with `backdrop-filter: blur(20px) saturate(1.8)` and inset highlight shadows |
| Corners | 6px on compact controls and rows, 12px on large controls and cards, 16px on floating bars. A part inside a padded track takes the track's radius minus the padding, so corners stay concentric |
| Text | Secondary text uses text-secondary (7.4:1), not text-muted (4.1:1) |
| Edges | Input and checkbox edges are neutral-7 (4.1:1). Hairlines are neutral-4 |

**Shell colours** sit beside the controls, each with a dark value. Move them into the token source once it has roles for them.

| Variable | Light | Dark | Use |
| --- | --- | --- | --- |
| `--gc-accent` | `#2b6fe0` (4.7:1 on the canvas and under white) | `#7ab0ff` | Focus rings, dots, badges, the chat's send button |
| `--gc-tag` | `#fbe8b4` | `#3d2e08` | Tag fill |
| `--gc-tag-foreground` | `#5c3700` | `#f7d070` | Tag text |
| `--gc-tag-edge` | `#e5c778` | `#6b5214` | Tag edge |

**Global stylesheet**, which maps ui-sdk's `--ui-*` variables onto the Graphical tokens:

```css
@layer ui-sdk;
@import 'tailwindcss';
@import '@ui-sdk/core/web.css' layer(components);
@import './tokens/graphical.css';
@import './tokens/graphical.tailwind.css';
@import '@fontsource-variable/hanken-grotesk';

:root {
  --gt-font-family: 'Timeless Grotesk', 'Hanken Grotesk Variable', ui-sans-serif, system-ui, sans-serif;
  --ui-background: var(--gt-canvas);
  --ui-foreground: var(--gt-text-primary);
  --ui-border: var(--gt-neutral-4);
  --ui-primary: var(--gt-color-1);
  --ui-ring: var(--gt-focus);
  --ui-radius: var(--gt-radius-s);
  --ui-font-sans: var(--gt-font-family);
}
body { font-family: var(--gt-font-family); background: var(--gt-canvas); color: var(--gt-text-primary); text-wrap: pretty; }
```

`@layer ui-sdk;` must come first, above `@import 'tailwindcss'`, so ui-sdk's optional default look sits under the app's own rules. ui-sdk (`@ui-sdk/core` with `@ui-sdk/solid` or `@ui-sdk/svelte`, 0.1.0-beta.16 from the public npm registry) supplies behaviour and ARIA only. Style its components from `data-slot` and state attributes such as `data-open` and `data-pressed`.

## 5. Layout and navigation

**One flat canvas.** Panes are divided by hairlines; there is no inset rounded "card sheet". This structure is borrowed from Vercel Board.

| Platform and width | Navigation | Conversations |
| --- | --- | --- |
| Web, 768px and wider | A 56px icon rail on the left, each icon named by a tooltip. The active item is white on black | A list beside the rail, resizable from 216px to 400px and collapsible |
| iOS or Android, 768px and wider (a tablet or an open foldable) | A labelled bar under the conversations, in the sidebar | Always shown, resizable from 288px to 400px |
| Any platform under 768px | The same labelled bar | Behind the page. A top-left sidebar button slides the page right by the drawer width, with the large motion curve and a `--gt-radius-l` left corner |

The layout depends on **platform and width** together, not width alone. During development, support `?platform=ios`, `?platform=android` and `?platform=web` to preview another platform's layout in any browser.

### Detail panes

- **Split:** at 840px of view width and wider, details are a full-height pane beside the list. It resizes from 360px to 640px by pointer or arrow keys, opens at 400px, and the browser remembers the width.
- **Sheet:** under 840px details are a sheet over the right of the view, and over the whole page under 768px.
- **Keyboard:** Escape closes the details; a second Escape clears the selection.
- **Selection bar:** centred on the list, clear of the pane, and hidden while a sheet is open.

### Tables

- At 768px and wider every column keeps the width its content needs. When the list is narrower than its columns, it scrolls sideways. The checkbox and the first data column stay locked on the left, with a shadow on their edge.
- Under 768px rows wrap secondary metadata to a second line. Rows are 44px on one line and 56px on two. Every row of a kind keeps a fixed height, so virtualisation stays simple.
- The floating selection bar floats above the footer instead of pushing it up.

### Chat and artifacts

- The assistant's findings arrive as **artifact cards** in the conversation: an icon, a title, a summary with one bold tabular figure, and a sparkline or a tag. Cards use radius `s` and a 1px edge.
- Choosing a card opens the full artifact beside the chat as `[Chat | Artifact]` at 768px and wider. It can expand to full width. Under 768px it covers the chat.
- The card and the open artifact share one state owner, so changing a control in the artifact updates the card.
- The composer has an attach button, one input and an accent send button that shows a voice icon while the input is empty.

### Mobile information architecture

- A small number of top-level tabs (four in the example: Home, Inbox, Transactions, Reports), each a destination from the Main nav.
- The Ask bar floats above the tabs on every screen. Tapping it starts a question with the current screen attached as context.
- A person reaches a conversation from the conversations list, from the Inbox, or from the thing the conversation is about.
- The space switcher and the avatar sit in the app frame on every page: at the top of the sidebar on phones and tablets, and on the rail on web.
- Mock up every screen at phone size before building it.

## 6. Fonts and icons

- Install fonts into the app, not the operating system.
- Timeless Grotesk is a licensed font. Keep it first in the font stack, with the free fallback (Hanken Grotesk) right after it, so licensed files can be added later without a code change.
- Load faces that cover the authored weights (500 and 600). Never rely on synthetic bold.
- Keep each source's license notice next to locally downloaded assets.
- Icons are Lucide outlined. Icon-only buttons need an `aria-label`; decorative icons get `aria-hidden`.

## 7. Verification

- **Contrast** is checked in a real browser (Chromium), never in jsdom, which has no layout or colour.
- **Browser previews:** drive a production web build with agent-browser. Assert each state before capturing it, at 2x scale, in light mode, with reduced motion: web at 1440×900, Android at 1180×820, iOS at 390×844. Check dark mode on screen too; token values alone don't prove it.
- **Component tests** include ui-sdk's agent test (`createAgent`). It fails if any control lacks an accessible name, and drives the UI the way an agent would.
- **Drift:** map symptoms to first checks. For example, "a popup has a different font: inspect the portal container's variable scope", and "layout changes when adding borders: use composed box shadows with native border width zero".

## Interaction defaults

Map the visible exit, destination, cancellation state and focus return for every page and size. Use leading and trailing positions so directional controls mirror. Prefer the project page map over example coordinates.

| Host | Gesture owner | Common locations | Touch area per control |
| --- | --- | --- | --- |
| iOS | Native leading-edge Back on pushed screens. Keep sheet dismissal separate. | Back or Cancel leading, Save or Done trailing. Native tabs or sidebar. | 44 × 44 pt minimum |
| Android | System Back on both side edges. Preserve predictive cancellation. | Up leading, actions and overflow trailing. Bottom destinations become a leading rail with room. | 48 × 48 dp minimum |
| Web | Browser owns edge history. Preserve Back and Forward. | Parent link leading, actions and overflow trailing. Match Android navigation at the same size. | 44 × 44 CSS px on touch as a project minimum, prefer 48 × 48 for Android parity |

Keep drawer openers and alternatives to swipe actions visible or reachable by menu. Keep custom drags clear of system edges. Test cancelled and completed gestures. Cancellation keeps the draft, focus and selection. Completion acts once. Check direct links separately from in-app history.

Measure the full clickable box independently of the artwork. Reserve non-overlapping space clear of system bars, keyboard and hinges. Test near each boundary and between neighbours with enlarged type. Check that a row action never activates the row as well.
