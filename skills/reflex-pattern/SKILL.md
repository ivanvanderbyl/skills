---
name: reflex-pattern
description: "Designs, builds, migrates or resumes web, iOS and Android apps with one shared business core in Crux-inspired Rust or Foundation-free Swift compiled to Wasm for web. Use for platform selection, page hierarchy, iPhone Duo layouts, core contracts, sync, cross-platform parity and tracked .reflex work. Skip isolated styling."
---

# Reflex for web, iOS and Android

Reflex builds one product for **web, iOS and Android** with **one shared business core**. Select the platforms in scope at the start. Amend that selection as the product evolves. Choose one implementation for all selected platforms.

- **Rust** with ideas from [Crux](https://redbadger.github.io/crux/). The core handles typed events, updates the model, projects view state and requests effects. Shells render and execute effects. Crux itself is optional.
- **Swift without Foundation** in the shared core, including its dependencies. Compile it natively for iOS and Android and to WebAssembly (Wasm) for web. Keep Foundation APIs in host adapters.

## Start with the platform and page plan

1. **Resume first.** Use the project state helper’s `next --repo <project-root>` command. Read the files in `read`, starting with `.reflex/product.md`. For a first run or a refused command follow [project state and continuation](references/evidence-and-resumption.md). For changes, the coordinator or solo implementer initialises or migrates state as needed, runs `start` and owns all state writes. Assigned workers and reviewers use the current brief and leave that run open.
2. **Set scope before implementation.** Follow [platform selection and page maps](references/platforms-and-pages.md). Record web, iOS and Android as selected or deferred, the core choice and the basis for each decision. Register the core and selected hosts. Preserve existing choices on resume. A missing test device leaves a selected host blocked.
3. **Map every planned page before briefing hosts.** Write its shell and hierarchy once, then place each node for every supported size and selected platform. Include navigation, controls, detail, transient surfaces, input, safe areas and resize behaviour. Apply [platform interaction defaults](references/platform-interactions.md) for edge gestures, control placement and touch bounds. For [iPhone Duo](references/iphone-duo.md), map reserved regions, vertical controls and pose checks even on single-pane pages. Resolve competing layout rules in the map. Keep **web and Android visually aligned**. Use **native Liquid Glass on supported iOS controls** by default. Exclude only the specified styling from visual matching. Preserve every action, state and accessible name.
4. **Choose the next slice.** Follow the user's request before the helper's `do`. Record observable behaviours. Mark UI items with `--ui` and changed transitions with `--motion`. Pin the checklist with `--review-spec`. For UI work, give implementers and independent reviewers the same map, fixture, reference, expected results and [review checklist](references/visual-parity-review.md#coordinate-independent-platform-reviews).
5. **Define one [TypeScript e2e journey](references/visual-journeys.md) per UI flow.** Run the same .e2e.ts test on every selected host. Capture a real browser screenshot whenever web is selected and matching native screenshots at each named checkpoint. Compare them side by side before accepting parity.

## Coordinate implementation in Amp

Follow [Amp implementation threads](references/amp-threads.md) for multi-host work. One coordinator owns the run, shared decisions, integration and receipts. Give independent implementation threads a common base, bounded files and a return brief. Review the integrated revision in separate platform threads. Workers report to the coordinator and never start another team.

## Build one production path

Keep working UI frameworks and public consumers. For a parity review alone, leave the architecture and state files unchanged. Inspect dirty files and existing boundaries first. Use [projects and migrations](references/projects-and-migrations.md) for a new app, extraction or repository consolidation. Use only the references that match the selected core, hosts and task.

- **Core.** Follow [core and contract](references/core-and-contract.md). Define data authority, typed actions, transitions, effects, failures and cancellation. Route the headless CLI and each host through the same production owner. Keep fixtures outside that owner. Test one real action end to end before widening.
- **Bindings.** For Rust use the [Rust boundary](references/core-and-contract.md#rust-core). For Swift on Android use [typed SwiftJava contracts](references/typed-contracts.md) and [Android packaging](references/swift-on-android.md). For either core on web use [the web target](references/web-target.md). Map core types exhaustively so adding an action breaks unmapped bindings at compile time. Keep diagnostic JSON separate from production bindings.
- **Storage and effects.** Use [persistence and sync](references/persistence-and-sync.md), [external APIs](references/external-apis.md) and [platform services](references/platform-services.md) as needed. Distinguish optimistic edits, local commit, queued work, acknowledgement and conflict. Prove recovery after restart for durable writes and offline refusal for online-only operations.
- **Interface.** Follow [pane navigation](references/pane-navigation.md) for multi-pane views. The core owns the path and the host reports capacity. Share strings, identifiers, icon roles, timings, tokens, sample data and journeys from one source each. For shell design use `user-interface` when available. For composers and pills use `designing-interfaces`. Preserve system capsule spacing. For custom pills and web pills add radius × (1 − π/4) at label ends and centre icons in their ends.
- **Special cases.** Read [motion and input](references/motion-and-input.md) for transitions, keyboards or streaming, [rich content](references/rich-content.md) for generated or embedded content and [troubleshooting](references/troubleshooting.md) for a failing boundary.

When resuming or reporting, reconcile the latest assignment, branch, local edits and pending checks. Avoid returning to an earlier completed assignment. Follow [worker coordination](references/evidence-and-resumption.md#several-repositories-or-workers) for parallel work.

## Verify and hand off

Use [shared tests](references/shared-tests.md) for core, binding, adapter and journey checks. Test each selected host against the map. For UI changes follow [visual parity review](references/visual-parity-review.md) before accepting the integrated build. Inspect captures and, for motion, timestamped sequences. Fix mismatches and repeat affected checks. An unavailable reviewer or device leaves its checks open.

For implementation runs use `receipt` for executed checks and each behaviour covered. A compile or zero executed tests cannot establish a pass. Recheck stale results, including all affected hosts after a core change. Use `decide` for material choices and `resume-note` for each changed item. Complete the run record and `finish` using the [handoff rules](references/evidence-and-resumption.md#handoff). Report each host's verified behaviour, missing evidence, assumptions and next action. Distinguish a completed run from full parity.
