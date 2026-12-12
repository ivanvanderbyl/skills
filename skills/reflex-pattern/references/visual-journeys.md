# Python-driven visual journeys

For each UI flow, **write one e2e journey**. Python launches it against the selected targets and assembles the screenshots. Keep every action, state assertion and capture in the shared test. Never replay a second Python or Playwright script to approximate the browser state. A screenshot captured only on failure misses successful journeys with broken layouts.

## Plan the comparison

In the review spec pin the journey ID, fixture version, deterministic clock and data, locale, text scale, appearance, keyboard state, matched usable widths, selected target IDs and ordered checkpoint names. Use one profile per run. Record expected visible content and controls at each stop and the [mapped platform differences](platforms-and-pages.md). Include a real browser target whenever web is selected. If the project is native-only, compare the selected hosts and identify the missing browser column as out of scope. A blocked selected target stays on the checklist.

Use [one e2e configuration](shared-tests.md) with the web and mobile engines. Check the installed guides and inspect `e2e list --reporter json` for the same test on every requested target. Serve the built web app. Install the matching native builds. Reset the fixture before each target. Keep platform-specific input mechanics in adapters. Use a stable product assertion before each capture, including when the visible action differs by platform.

## Example · open a conversation

The fixture has two conversations. Max is the second. Use the same accessible roles and names in the actual product or substitute shared stable identifiers.

```ts
import { test, expect } from 'e2e';

test('inbox', async ({ app, screen }) => {
  await app.open();
  await expect(screen.getByRole('heading', 'Inbox')).toBeVisible();
  await app.screenshot('list');
  await screen.getByRole('button', 'Open Max').tap();
  await expect(screen.getByRole('heading', 'Max')).toBeVisible();
  await app.screenshot('detail');
});
```

Run from the app repository root. Use the actual target IDs, installed skill path and a fresh output directory. Narrow a multi-test file with `file:line`. The helper reads e2e's `report-1` format and labelled top-level PNG captures. The browser example was exercised with e2e 0.22.0 and @e2e-dev/web 0.15.4. Confirm the installed mobile engine produces the same artefacts before scaling up.

```sh
python3 "$REFLEX/scripts/visual_journey.py" Tests/inbox.e2e.ts \
  --targets web ios android --checkpoints list detail \
  --fixture inbox-v1-compact-light-en --output .reflex/evidence/F-014/run-01
```

## Review the result

Open `compare.html`. Each checkpoint has one column per target with the browser first. The browser is a comparison anchor even when a native host is the design reference. Inspect full-size originals in `results/` for clipping, hierarchy, text and control geometry. Check each column against the spec, then compare across hosts. Report the checkpoint, target, observed difference and reproduction. Keep per-host pixel regression baselines separate.

The driver refuses missing targets, different test IDs, retries, missing or reordered checkpoints and captures that fail the report hash check. A successful command only assembles evidence. Confirm the fixture and actual build identities separately. A checkout SHA alone cannot prove which app was installed. Keep the request, runner report, originals and comparison together. Use synthetic fixtures without personal data.

If runners are split, drive the **same test** with Python on each worker using the same revision, fixture and profile. The coordinator matches reports by test ID and ordered checkpoint label, opens the comparison pages side by side and records any missing column as blocked. Never substitute an older capture. If a runner fails, retain diagnostics and keep running available targets separately. A partial page cannot establish cross-platform parity.

Give each independent reviewer the comparison and the originals. Record [journey and visual receipts](evidence-and-resumption.md#receipts) separately after review. For animated or transient states add [timestamped motion evidence](motion-and-input.md). A still cannot prove gesture routing or timing.
