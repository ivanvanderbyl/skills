---
name: user-interface
description: "Design, build or review app shells, screens and navigation. Map the accessibility hierarchy across sizes and selected platforms, apply Graphical controls and hand off designs. Use designing-interfaces for standalone pills or chat composers."
---

# User interface

Start with the selected platforms and the page hierarchy. For Reflex projects read the selection, page maps and control exclusions in `.reflex/product.md` first. They take precedence over the guide’s example placements and thresholds. Revisit the map whenever platforms change.

Match web and Android styling at equivalent sizes. Use native Liquid Glass for eligible iOS navigation, toolbar and floating controls with system fallbacks. List the affected controls before building. Only their material and system geometry are excluded from visual matching. Preserve content, actions, focus, contrast and accessible names.

Map edge ownership, cancellation, control locations and touch bounds with the [interaction defaults](references/graphical-design-guide.md#interaction-defaults). Include them in the handoff and verify them on each selected host.

For Reflex work, specify named visual checkpoints in the handoff. Run one shared TypeScript e2e journey across the selected hosts. Require a browser screenshot whenever web is selected and compare matching native captures before signing off.

## Resources

- [references/graphical-design-guide.md](references/graphical-design-guide.md): the full design guide. Read all of it before you build a shell or port the design. It holds the placement tables, example trees, token values and control specs.
- [references/handoff.md](references/handoff.md): how to hand the design to another agent, with a complete message and a follow-up that settles decisions.

The guide's examples come from a personal finance app with an assistant: Inbox, Transactions, a chat. Keep the method, tokens and controls, and replace the destinations and trees with the target app's own.

## Workflow

1. **Write the accessibility tree first.** For the shell and each screen, write a text tree before any layout or styling. Write each node as *name: what it lets the person do or understand*. Mark conditional nodes `[when …]`. Put every node at exactly one depth:
   - 0, the app frame: holds everything and never changes between pages.
   - 1, navigation: destinations, the item that creates a new thing, and the list of recent items.
   - 2, the page: `main`, one `h1`, at most one primary action.
   - 3, a detail: an `aside` with its own `h2` and a close control. Map its split or sheet presentation to usable space. It is never a new page.
   - 4, transient: menus, dialogs, popovers and toolbars. They never navigate, and they return focus to the control that opened them.
   Escape walks up one level at a time.
2. **Map every page before building.** Place each node for each selected platform and supported size. Name the measured region and its exact boundaries. Cover input methods, safe areas, font scaling, Back, focus return and what survives a resize. Reuse the shell across pages and record exceptions. For a path pane use the core’s visibility snapshot. An independent layout rule must never hide one of its controls.
3. **Follow the page template.** Every header uses the same order: the way out (Open sidebar, or Back to the parent page), then the h1, view tabs, page actions with the primary action first, More options, and the content. Inside the content, filters come first, then the list, then the empty state. The primary action is the only solid button on the page.
4. **Use Slack for patterns the guide doesn't cover,** such as search, jump-to, mentions and saved items. Take the structure, not Slack's look.
5. **Apply the look.** Map the Graphical tokens and shell controls to the selected platforms. On web use the `--gt-*` variables, the Tailwind 4 theme, the `.gc-*` controls, the accent `#2b6fe0` and the amber tag colours. Then follow the design principles: minimal, every fact has one home, a small visual vocabulary, deliberate widths, and finish by subtraction.
6. **Verify.**
   - For native screens inspect the actual accessibility tree and exercise controls before and after size changes. Browser previews count only as web evidence.
   - For web projects using ui-sdk run ui-sdk's agent test (`createAgent`) to prove every control has a name and that the names in the tree exist.
   - Check contrast in a real browser, not jsdom.
   - On web capture each posture at 2x with agent-browser and look at the captures.

## Stack notes for SvelteKit

- Use ui-sdk for behaviour and ARIA only: `@ui-sdk/svelte` with `@ui-sdk/core`, pinned at 0.1.0-beta.16.
- Put `@layer ui-sdk;` first in the global stylesheet, above `@import 'tailwindcss'`.
- Exclude `@ui-sdk/core` from Vite's `optimizeDeps`.
- Style ui-sdk components from `data-slot` and state attributes.
- Use Lucide outlined icons (`@lucide/svelte`).
- Use Timeless Grotesk, then Hanken Grotesk Variable as the fallback.
- Draw edges with `box-shadow` and keep the native `border` at 0.

## Decisions to flag, not make

Some choices are product decisions. List them and ask the user instead of deciding them yourself:

- whether the space switcher and avatar sit in the app frame
- whether to add an app-wide Ask bar
- whether a chat gets its own route
- which buttons in a crowded tool row are primary

## Handing the design to another agent

Follow [references/handoff.md](references/handoff.md):

- Name the stack, selected platforms and page maps, including control styling exclusions.
- Point at the full guide.
- Summarise each section of the guide in order.
- List the source files.
- Give the setup steps for the behaviour library.
- Separate the open decisions from what to follow as written.
- Pass on the user's standing rules in full.
