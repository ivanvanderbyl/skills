---
name: user-interface
description: "Designs and builds application shells and screens in the Graphical design language: write each screen's accessibility tree first at one of five depths, place the same tree on web, iOS and Android, follow one page template, take navigation patterns from Slack, then apply Graphical's tokens and shell controls. Use when building a new app UI, porting the design to another stack such as Go + SvelteKit, adding or restructuring screens, navigation, detail panes, tables or chat, or handing a UI design to another agent. For the spacing of a single pill-shaped control or a chat prompt input, use designing-interfaces."
---

# User interface

Build an app's interface from its accessibility tree, then style it with Graphical.

## Resources

- [references/graphical-design-guide.md](references/graphical-design-guide.md): the full design guide. Read all of it before you build a shell or port the design. It holds the placement tables, example trees, token values and control specs.
- [references/handoff.md](references/handoff.md): how to hand the design to another agent, with a complete message and a follow-up that settles decisions.

The guide's examples come from a personal finance app with an assistant: Inbox, Transactions, a chat. Keep the method, tokens and controls, and replace the destinations and trees with the target app's own.

## Workflow

1. **Write the accessibility tree first.** For the shell and each screen, write a text tree before any layout or styling. Write each node as *name: what it lets the person do or understand*. Mark conditional nodes `[when …]`. Put every node at exactly one depth:
   - 0, the app frame: holds everything and never changes between pages.
   - 1, navigation: destinations, the item that creates a new thing, and the list of recent items.
   - 2, the page: `main`, one `h1`, at most one primary action.
   - 3, a detail: an `aside` with its own `h2` and a close control. It is a split beside the page at a view width of 840px or more and a sheet below that. It is never a new page.
   - 4, transient: menus, dialogs, popovers and toolbars. They never navigate, and they return focus to the control that opened them.
   Escape walks up one level at a time.
2. **Check that the same tree works on every platform.** A platform changes only where a node is placed, never whether it exists or where it sits in the hierarchy. Fill in the guide's placement table for web at 768px and wider, iOS or Android at 768px and wider, and any platform under 768px. A web screen whose tree can't be placed on a phone is not finished.
3. **Follow the page template.** Every header uses the same order: the way out (Open sidebar, or Back to the parent page), then the h1, view tabs, page actions with the primary action first, More options, and the content. Inside the content, filters come first, then the list, then the empty state. The primary action is the only solid button on the page.
4. **Use Slack for patterns the guide doesn't cover,** such as search, jump-to, mentions and saved items. Take the structure, not Slack's look.
5. **Apply the look.** Port the Graphical tokens and the shell control set from the guide. That means the `--gt-*` variables, the Tailwind 4 theme, the `.gc-*` controls, the accent `#2b6fe0` and the amber tag colours. Then follow the design principles: minimal, every fact has one home, a small visual vocabulary, deliberate widths, and finish by subtraction.
6. **Verify.**
   - Run ui-sdk's agent test (`createAgent`) to prove every control has a name and that the names in the tree exist.
   - Check contrast in a real browser, not jsdom.
   - Capture each posture at 2x with agent-browser and look at the captures.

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

- Name the target stack.
- Point at the full guide.
- Summarise each section of the guide in order.
- List the source files.
- Give the setup steps for the behaviour library.
- Separate the open decisions from what to follow as written.
- Pass on the user's standing rules in full.
