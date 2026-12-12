# Handing a design to another agent

A single message like the one below was enough for another agent to rebuild the full shell in a different stack (Go + SvelteKit) on its first pass. Copy its structure when you hand a design to another thread or agent:

1. Name the target stack and selected platforms. Supply the page hierarchy and placement by size, platform constraints and control exclusions. Use the project map ahead of the example app’s breakpoints. Keep web and Android styled alike and use native Glass for eligible iOS controls.
2. Point at the full guide and say how to read it, including in parts when it is long. Ask for the whole guide to be read before work starts.
3. Summarise every section of the guide in order, with the values the receiver needs most, so it knows what to look for.
4. List the source files that hold the tokens, the controls and the written rules, and say whether they are in the receiver's workspace.
5. Give the setup steps for the behaviour library, including the ones that fail quietly when missed.
6. Separate the open decisions from what to follow as written, and ask for the open ones to be flagged, not decided.
7. Pass on the user's standing rules, such as the rule that every message must stand on its own.

When the user later settles a decision, send a short follow-up that names the guide's section to re-read, states each decision with where every node now goes on each platform, and lists what is still open.

## The message

> The user asked me to hand this to you: please implement the Graphical design in your project's existing stack (Go + SvelteKit).
>
> The design is fully written up in the Graphical design guide: `<link or path to the guide>`. It is longer than 500 lines, so read it in parts. Read the whole document before you start. In order, it covers:
>
> 1. Where the patterns come from: Slack first, then Amp's adaptation, then Graphical. When the guide doesn't answer a pattern question, check how Slack solves it, but keep the Graphical look.
> 2. The guiding principle: design the shell as an accessibility tree. Build each screen's tree first, then lay it out and style it. One tree serves web, iOS and Android; a platform changes only where a node is placed, never the hierarchy. This applies even though only the web app is being built now. The tree has five depths:
>    - 0, the app frame: the space and the signed-in person
>    - 1, navigation: the Main nav with its destinations, plus New chat and the Conversations list
>    - 2, the page: one h1 and at most one primary action
>    - 3, a detail view: a split beside the page at a view width of 840px or more, a sheet over it below that, and never a new page
>    - 4, transient surfaces: menus, dialogs, popovers and the selection bar, none of which navigate
>    The section also has a placement table for each posture, a page header template, full example trees for the shell, an Inbox, an Inbox entry, a transactions table and a chat, and a list of open decisions.
> 3. Design principles: minimal, every fact has one home, a small visual vocabulary.
> 4. Every token value: space, radius, border, text steps, font, shadow, motion, the colour palette and roles for light and dark, and the known contrast gaps.
> 5. Component treatments, and how to draw edges with box-shadow.
> 6. The shell control set to port (button, segmented control, tag, dot, badge, floating surface), plus the accent colour #2b6fe0 and the amber tag colours.
> 7. Layout and navigation by platform and width: a 56px icon rail on web at 768px and wider, a labelled bar under the conversations on iOS and Android, and a slide-in drawer below 768px. It also covers detail panes, tables, chat artifacts and mobile information architecture.
> 8. Fonts and icons: Timeless Grotesk, with Hanken Grotesk as the free fallback, and Lucide outlined (@lucide/svelte).
> 9. How the work is verified.
>
> Source files you may want (these are in the source repository, not in your workspace): `<the token JSON and its build script>`, `<the generated CSS and Tailwind theme>`, `<the shell control CSS>`, `<the written rules>`.
>
> Behaviour primitives: ui-sdk publishes @ui-sdk/svelte next to @ui-sdk/core (pin 0.1.0-beta.16, from the public npm registry). Put `@layer ui-sdk;` at the top of the global stylesheet. Exclude @ui-sdk/core from Vite's optimizeDeps. Use ui-sdk's agent test (createAgent) to check that every control in the tree has a name.
>
> Some open decisions are still with the user, and they're listed in the guide's tree section:
> - whether the space switcher and avatar move into the app frame on every page
> - whether to add an app-wide Ask bar
> - whether chat gets its own route
> - which of the icon buttons in the transactions tool row are primary
> Use the guide as written for the rest, and flag those to the user rather than deciding them.
>
> The user's standing rule: every message you send must stand on its own. Never refer to anything only by a label or position, such as "option B" or "as mentioned above"; restate it in a short phrase and link it when it has a URL or a file. Apply that rule to everything you report, and pass it on to any agent you delegate to.

## A follow-up that settles decisions

> The user has settled two of the open decisions in the Graphical design guide. Re-read its section "Guiding principle: design the shell as an accessibility tree" before you build the shell.
>
> 1. The space switcher and the signed-in person's avatar menu now sit in the app frame on every page. Page headers no longer carry them; for example, the Inbox header keeps only its title and Inbox options. Where they go: on web at 768px and wider, the space is a square at the top of the icon rail and the avatar sits at the foot of the rail, the way Slack places them. On iOS and Android, and under 768px, both go at the top of the sidebar or drawer.
> 2. An Ask bar appears on every page. It floats at the foot of the page, centred on the 720px page column. It has a field whose placeholder names the context it attaches (such as "Ask about this entry" or "Ask about these transactions"), plus a Voice button. It has no recent-conversations button, because the sidebar already lists conversations. It hides while a chat, a sheet or a dialog is open. While rows are selected, the selection bar takes its place. Pages no longer carry their own Ask buttons.
>
> Two decisions are still open, so keep flagging them to the user: whether chat gets its own route, and which of the transactions tool row's icon buttons stay visible. A new open question: whether Voice on the bar opens a voice conversation or dictates into the field.
