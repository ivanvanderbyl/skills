# Agent skills

Reusable agent skills for native application architecture, interface design and production operations.

## Install

Use the [Skills CLI](https://github.com/vercel-labs/skills) to select a skill and your coding agent:

```sh
npx skills add ivanvanderbyl/skills
```

To install the post-deploy watch skill for Codex in your current project:

```sh
npx skills add ivanvanderbyl/skills --skill post-deploy-watch -a codex
```

Add `-g` to install across projects. The repository uses the [Agent Skills format](https://agentskills.io/specification).

To install Reflex for web, iOS and Android with a shared Rust or Swift business core:

```sh
npx skills add ivanvanderbyl/skills --skill reflex-pattern
```

### Optional Amp platform reviews

To give a Reflex coordinator its own reviewer thread for each platform, copy [reflex-review.ts](plugins/reflex-review.ts) into the consuming project's `.amp/plugins/` directory and reload Amp's plugins. Install Reflex under `.agents/skills/reflex-pattern/` in that project. The skill works without the plugin.

Commit the shared checklist in a Reflex run record, including fixture instructions and reference captures the reviewers can open. Push the branch to `origin` under its local name. From the coordinator thread, run **Reflex: Review platforms**, choose the item and run record, then confirm the platforms and revision. Each reviewer gets its own orb and the same commit and checklist. The reviewers send evidence back; the coordinator decides which cells to update in `.reflex`.

Run the command again after pushing a repair to brief the same reviewers on the new revision. It sends to every required platform, including any that received an earlier request before an interruption. Amp keeps the thread IDs in the coordinator's local plugin cache. If the cache is cleared or the coordinator moves to another machine, the next dispatch creates new reviewers. Neither dispatch nor a reviewer reply closes a check automatically.

To install the Duo pattern skill for folding-iPhone layouts:

```sh
npx skills add ivanvanderbyl/skills --skill duo-pattern
```

To install the interface design skill for pill-shaped controls and prompt inputs:

```sh
npx skills add ivanvanderbyl/skills --skill designing-interfaces
```

To install the user interface skill for app shells and the Graphical design language:

```sh
npx skills add ivanvanderbyl/skills --skill user-interface
```

## Skills

| Skill | Use it to |
| --- | --- |
| [duo-pattern](skills/duo-pattern/SKILL.md) | Lay out and navigate an app for iPhone Duo as a window over an ordered path of panes, so folding keeps the pane the user was on, with a tested Swift state owner and motion values fitted to the reference clip. |
| [designing-interfaces](skills/designing-interfaces/SKILL.md) | Space pill-shaped buttons, chips, tags, badges, outlined labels and suggested-prompt buttons so a label keeps its padding against a round end and an icon sits concentric with it, using CSS formulas measured in a browser. The rules apply to every web pill and to custom-drawn pills on iOS and Android. Lay out a chat prompt input as a pill that grows into a two-row panel with a capped, scrolling editor. |
| [user-interface](skills/user-interface/SKILL.md) | Design an app's shell and screens as an accessibility tree first, with every node at one of five depths, mapped to each selected platform and size, then style it with the Graphical tokens and shell controls. Hand the design to another agent with the message template that had another agent rebuild the shell in one pass. |
| [reflex-pattern](skills/reflex-pattern/SKILL.md) | Select web, iOS and Android hosts, map each page across screen sizes and build one shared business core in Crux-inspired Rust or Foundation-free Swift with Wasm for web. |
| [post-deploy-watch](skills/post-deploy-watch/SKILL.md) | Discover recent merges, verify production exposure, and run a dedicated watch for each PR for at least two complete business dates. |

## Build one product for web, iOS and Android

Choose the platforms at the start and amend the selection later. Use one shared business core in Rust with ideas from [Crux](https://redbadger.github.io/crux/) or in Swift without Foundation, compiled to Wasm for web. [Map each page](skills/reflex-pattern/references/platforms-and-pages.md) across supported sizes and selected hosts before building. Match web and Android styling and use native Liquid Glass for applicable iOS controls. Keep the behaviour shared.

```text
$reflex-pattern plan a web and Android app with a Rust core and defer iOS
$reflex-pattern map the screens for all three platforms with a Foundation-free Swift core
$reflex-pattern convert this iOS repository into an Apple/Android monorepo
$reflex-pattern continue this project
$reflex-pattern add a web target on the same core
```

In Amp, use [one coordinator and separate implementation threads](skills/reflex-pattern/references/amp-threads.md). The coordinator integrates the work and records independent evidence from the reviewed revision. Mark UI work with `item --ui` or `item --motion`. See [comparison receipts and existing projects](skills/reflex-pattern/references/evidence-and-resumption.md#receipts).

Use [one shared TypeScript e2e journey](skills/reflex-pattern/references/visual-journeys.md) and compare browser and native screenshots at the same named checkpoints.

Each run starts from the project's `.reflex/` directory. The [project state helper](skills/reflex-pattern/references/evidence-and-resumption.md) reports the phase and the next step, records each executed check per target with its evidence, marks a result stale when its sources change, and keeps decisions with IDs. A later run therefore continues from the files, with no chat history. The Swift web route uses JavaScriptKit’s experimental BridgeJS.

Its design guideline for navigation is the Duo pattern's rule applied to every target: the core owns one window over an ordered path of panes, and each host sets how many panes fit from its width. The iPhone rule is checked against the reference clips; the Android and web mapping is taken from vendor documentation and has not been run on a device.

For pill-shaped controls the skill states the two spacing rules and points to the designing-interfaces skill for the web CSS. The web target applies them to every pill. On iOS and Android a system control keeps its default spacing, and only a custom-drawn pill follows the rules. The rules were measured in a browser only, not on iOS or Android.

The skill covers fresh projects, combining repositories and preserving an existing Apple package during migration. Its supporting references describe typed Rust and Swift boundaries, native storage and migrations, sync recovery, API ownership, authentication, background work, platform services and testing. The guidance recommends architecture and verification steps; it does not supply a prebuilt application framework or sync engine.

## Lay out an app for iPhone Duo

```text
$duo-pattern adapt this app's navigation for iPhone Duo
$duo-pattern review this fold recording against the pattern
```

The skill encodes one rule: the app is a path of panes from general to specific, the closed device shows the last pane, the open device shows the last two, and a fold changes how many panes fit without changing which pane is last. `assets/PaneWindow.swift` implements that rule as a value type, and `assets/PaneWindowTests.swift` checks it against each clip in the Claude for iPhone Duo team's thread.

The motion values come from a frame-by-frame fit of an explainer animation, not from a device. The fold APIs are listed by name from the iOS 27.3 SDK; only the closed pose was run on the simulator.

## Space a pill-shaped control

```text
$designing-interfaces fix the padding and icon alignment of this pill button
$designing-interfaces review these chips and suggested-prompt buttons against the pill rules
```

The skill holds design rules as reference files, one per component. Its first reference covers pill-shaped controls, which are buttons, chips, tags, badges, outlined labels, suggested-prompt buttons and any other control with fully round ends. A label gets an extra margin of the end's radius times `1 - π/4`, which is the width the round end takes from it, and an icon gets a negative margin that leaves it the same distance from the top, bottom and end.

On the web the rules apply to every pill. On iOS and Android a system control that draws its own capsule keeps its default spacing, and the rules apply to a pill the project draws itself.

The rules come from a written summary of a video, not from the video. The computed positions were measured in Chromium 157 for five arrangements of icon and label, in both text directions. The icon-to-label gap formula is the source's and was not checked by eye. Nothing was measured on iOS or Android.

## Lay out a prompt input

```text
$designing-interfaces build the message field for this chat
$designing-interfaces review this prompt input against the rules
```

The same skill has a reference for the message field of a chat or AI interface. On one line the field is a pill with Attach and Send inside it. When the text wraps, the editor takes a full upper row and the two controls move to a lower row. The text region stops growing at a cap and scrolls, so the controls stay visible. Stop takes Send's place while a reply runs.

The rules and reference sizes come from a written measurement guide for one production web prompt input. The reference's own CSS and script are a separate minimal implementation, and its layout was measured in Chromium 157 at two widths. The reference also names a colour role for each part, without colour values. Keyboard handling, Stop, attachments, focus rings and the colour roles were not run on it, and nothing was checked with a phone keyboard or on iOS or Android.

## Design an app shell

```text
$user-interface design this app's shell and screens
$user-interface port the Graphical design to this SvelteKit app
$user-interface hand this design to another agent
```

The skill starts every screen as an accessibility tree. Each node sits at one of five depths: the app frame, navigation, the page, a detail and a transient surface. A platform changes only where a node is placed, never whether it exists. Its reference guide adds a placement table for each platform and width, a page header template, example trees, every Graphical token value, the shell control set and verification steps. A second reference is the handoff message that had another agent rebuild the shell in Go + SvelteKit, with notes on how to reuse it.

The guide was written for one web app and then used to build a second one in SvelteKit. The iOS and Android placements were previewed in a browser, not built natively. The listed contrast gaps are still open, and dark mode values exist but have not been checked on screen.

## Start a watch

```text
$post-deploy-watch last 3 days
$post-deploy-watch merged by @teammate last 7 days in example-team
$post-deploy-watch https://github.com/example-team/service/pull/123
```

The default discovery relationship is **merged by** the authenticated GitHub user. Use `authored by` to select the PR author instead. The default scope is the current repository owner's organisation, unless you supply or configure a different scope.

Before collecting production evidence, the skill resolves the service's deployment path, resources, access rules, business timezone and holiday calendar. Keep that mapping in private service guidance or an operations state directory. See [service context](skills/post-deploy-watch/references/service-context.md) for the required information.

Watches use existing read-only production access and record coverage separately for each telemetry source. Recurring monitoring requires a durable scheduler and execution host. Each watch records the scheduler receipt, first completed tick and next check. When those capabilities are unavailable, the skill returns the immediate assessment with an explicit monitoring gap and a resume prompt.

## Repository layout

Each skill lives in `skills/<name>/` with a `SKILL.md` entrypoint and its supporting references. Service identifiers, credentials, customer data, watch state and reports belong outside this repository.

See the [paired Amp evaluation](evals/amp/README.md) for the six Astra and Sol scenarios and offline checks.
