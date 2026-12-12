# Visual journeys in TypeScript

Write one `*.e2e.ts` test per flow. Run it directly with the project's pinned `e2e` CLI and [shared configuration](shared-tests.md). Keep actions, assertions, capture labels and screenshot comparisons in that test. Use the built-in fixtures and matchers. Avoid custom runners, report parsers and separate browser replays.

## Plan the comparison

Pin the same app revision, fixture, clock, locale, text scale, appearance, keyboard state and usable width profile across hosts. Record the target IDs, ordered checkpoint names, expected content and [mapped platform differences](platforms-and-pages.md) in the review spec. Include a real browser whenever web is selected. Serve the built web app and install matching native builds. Reset the fixture for each target.

## Example · open the second conversation

The fixture contains two conversations. Max is second. Use stable accessible roles and names or shared IDs from the product. Keep platform-specific input mechanics in typed helpers.

```ts
import { expect, test } from 'e2e';

test('inbox', async ({ app, screen }) => {
  await app.open();
  await expect(screen.getByRole('heading', 'Inbox')).toBeVisible();
  await app.screenshot('list');
  await expect(screen).toHaveScreenshot('list.png');

  await screen.getByRole('button', 'Open Max').tap();
  await expect(screen.getByRole('heading', 'Max')).toBeVisible();
  await app.screenshot('detail');
  await expect(screen).toHaveScreenshot('detail.png');
});
```

After each state assertion, `app.screenshot` saves a named capture even on success. This supplies the browser and native images for direct comparison. The built-in `toHaveScreenshot` matcher checks the current screen against that target’s own approved baseline. Keep changing data deterministic so both captures show the same state.

## Run and review

Use the project's installed CLI and actual target IDs. Inspect discovery for the same test on every selected host. Check the installed guide when changing e2e versions.

```sh
e2e list --reporter json
e2e run Tests/inbox.e2e.ts --target web,ios,android --retries 0 --output .reflex/evidence/F-014/run-01
```

- **Regression check.** Maintain reviewed baselines per target, OS and display profile. For a missing baseline, inspect the candidate before committing it. For a failure, inspect expected, actual and diff. Update only intentional changes and rerun without snapshot updates. Keep iOS system materials and other mapped differences in their own baselines.
- **Cross-platform check.** Use the e2e report to pair the same test and checkpoint across targets. Open the original captures side by side, browser first. Compare `list` with `list`, then `detail` with `detail`. Check each against the page map for missing actions, clipping, hierarchy, selection and control geometry. Record the checkpoint, target and observed difference. Separate passing baselines can still hide a missing feature.
- **Split runners.** Each worker runs the same TypeScript test with its own target filter and fresh output directory. The coordinator joins the evidence by revision, fixture, profile, test ID and ordered checkpoint labels. Keep missing, skipped, stale or mismatched captures open. Never substitute another run's screenshot.
- **Evidence.** Retain the e2e report, originals and any diffs. Give reviewers the complete set. Record [journey and visual receipts](evidence-and-resumption.md#receipts) separately. Add [timestamped evidence](motion-and-input.md) for motion and transient states.
