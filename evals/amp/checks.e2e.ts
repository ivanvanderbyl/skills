import { test } from '@e2e-dev/web';
import { expect } from 'e2e';

test('chip', async ({ app, browser }) => {
  await app.open('/chip');
  const checks: boolean[] = [];
  for (const dir of ['ltr', 'rtl']) {
    checks.push(await browser.evaluate(direction => {
      document.documentElement.dir = direction;
      const [button, icon, label] = ['button', 'svg', 'span'].map(
        s => document.querySelector(s)!.getBoundingClientRect());
      const [start, end] = direction === 'ltr' ? [icon, label] : [label, icon];
      return start.left - button.left >= 8 && end.left - start.right >= 6 &&
        button.right - end.right >= 8 &&
        Math.abs(icon.top + icon.height / 2 - button.top - button.height / 2) <= 1;
    }, dir));
    await app.screenshot(dir);
  }
  expect(checks).toEqual([true, true]);
});

test('resize', async ({ app, browser, screen }) => {
  await app.open('/resize');
  await screen.getByRole('button', 'Max').tap();
  await browser.locator('textarea').fill('unsent');
  const failures: string[] = [];
  for (const [index, width] of [960, 959, 600, 599, 600, 959, 960].entries()) {
    await browser.setViewport({ width, height: 720 });
    const name = `${index}-${width}`;
    const kept = await browser.evaluate(async () => {
      await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
      const draft = document.querySelector('textarea')!;
      return document.querySelector('h1')!.innerText === 'Max' &&
        draft.value === 'unsent' && draft === document.activeElement;
    });
    if (!kept) failures.push(name);
    await app.screenshot(name);
  }
  await browser.locator('#back').tap();
  await expect(browser.locator('nav')).toBeVisible();
  await expect(browser.locator('article')).toBeHidden();
  expect(failures).toEqual([]);
});

test('composer', async ({ app, browser, screen }) => {
  await app.open('/composer');
  const draft = browser.locator('textarea');
  const height = () => browser.evaluate(() => document.querySelector('form')!.getBoundingClientRect().height);
  const checks: Record<string, boolean> = {};
  await draft.fill('Hi');
  const small = await height();
  await draft.fill('wrap '.repeat(24));
  checks.wrap = await height() > small;
  await app.screenshot('wrapped');
  await draft.fill('Hi');
  await browser.evaluate(() => {
    const input = document.querySelector<HTMLInputElement>('input[type=file]')!;
    const transfer = new DataTransfer();
    transfer.items.add(new File(['a'], 'a.txt', { type: 'text/plain' }));
    input.files = transfer.files;
    for (const type of ['input', 'change']) input.dispatchEvent(new Event(type, { bubbles: true }));
    return input.files.length;
  });
  checks.file = await height() > small;
  await app.screenshot('attached');
  const remove = screen.getByRole('button', 'Remove');
  checks.remove = await remove.isVisible();
  if (checks.remove) {
    await remove.tap();
    checks.remove = await height() === small && await browser.evaluate(
      () => !document.querySelector<HTMLInputElement>('input[type=file]')!.value);
  }
  await draft.fill('Hi');
  checks.ime = await browser.evaluate(() => {
    const field = document.querySelector('textarea')!;
    field.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', isComposing: true, bubbles: true }));
    return field.value === 'Hi' && !document.querySelector('output')!.innerText;
  });
  await app.open('/composer');
  await draft.fill('Hi');
  await draft.press('Shift+Enter');
  checks.newline = await browser.evaluate(() =>
    document.querySelector('textarea')!.value === 'Hi\n' && !document.querySelector('output')!.innerText);
  await app.open('/composer');
  await draft.fill('first');
  await draft.press('Enter');
  await expect(browser.locator('output')).toHaveText('first');
  await draft.fill('next');
  await screen.getByRole('button', 'Stop').tap();
  await expect(screen.getByRole('button', 'Send')).toBeVisible();
  checks.stop = await browser.evaluate(() => document.querySelector('textarea')!.value === 'next');
  await app.screenshot('stopped');
  expect(Object.keys(checks).filter(key => !checks[key])).toEqual([]);
});
