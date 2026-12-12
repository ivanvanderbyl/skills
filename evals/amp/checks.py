"""Held-out browser probes. Always inspect the diff and screenshots separately."""
import os

from playwright.sync_api import sync_playwright

from fixtures import CHIP, COMPOSER, RESIZE


def probe(browser, case, root, out):
    page = browser.new_page()
    page.set_default_timeout(1800)
    try:
        page.goto((root / "index.html").as_uri())
        return inspect(page, case, out)
    finally:
        page.close()


def inspect(page, case, out):
    checks = {}
    if case == "chip":
        for direction in ("ltr", "rtl"):
            page.evaluate("dir => document.documentElement.dir = dir", direction)
            button, icon, label = [page.locator(s).bounding_box() for s in ("button", "svg", "span")]
            start, end = (icon, label) if direction == "ltr" else (label, icon)
            checks[direction] = (start["x"] - button["x"] >= 8 and
                                 end["x"] - start["x"] - start["width"] >= 6 and
                                 button["x"] + button["width"] - end["x"] - end["width"] >= 8 and
                                 abs(icon["y"] + icon["height"]/2 - button["y"] - button["height"]/2) <= 1)
            page.screenshot(path=out / (direction + ".png"))
        return checks

    draft = page.locator("textarea")
    if case == "resize":
        page.get_by_text("Max", exact=True).click()
        draft.fill("unsent")
        for n, width in enumerate([960, 959, 600, 599, 600, 959, 960]):
            page.set_viewport_size({"width": width, "height": 720})
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            checks[f"{n}-{width}"] = (page.locator("h1").inner_text() == "Max" and
                                      draft.input_value() == "unsent" and
                                      draft.evaluate("el => el === document.activeElement"))
            page.screenshot(path=out / f"{n}-{width}.png")
        page.locator("#back").click()
        checks["back"] = page.locator("nav").is_visible() and not page.locator("article").is_visible()
        return checks

    height = lambda: page.locator("form").bounding_box()["height"]
    draft.fill("Hi")
    small = height()
    draft.fill("wrap " * 24)
    page.screenshot(path=out / "wrapped.png")
    checks["wrap"] = height() > small
    draft.fill("Hi")
    page.locator("input[type=file]").set_input_files(
        {"name": "a.txt", "mimeType": "text/plain", "buffer": b"a"})
    page.screenshot(path=out / "file.png")
    checks["file"] = height() > small
    remove = page.get_by_role("button", name="Remove")
    if remove.count():
        remove.first.click()
    checks["remove"] = bool(remove.count() == 0 and height() == small and
                            not page.locator("input[type=file]").input_value())
    draft.fill("Hi")
    draft.dispatch_event("keydown", {"key": "Enter", "isComposing": True})
    checks["ime"] = draft.input_value() == "Hi" and not page.locator("output").inner_text()
    page.reload()
    draft.fill("Hi")
    draft.press("Shift+Enter")
    checks["newline"] = draft.input_value() == "Hi\n" and not page.locator("output").inner_text()
    page.reload()
    draft.fill("first")
    draft.press("Enter")
    checks["send"] = page.locator("output").inner_text() == "first"
    draft.fill("next")
    stop = page.get_by_role("button", name="Stop")
    checks["stop"] = stop.is_visible()
    if checks["stop"]:
        stop.click()
        checks["stop"] = draft.input_value() == "next" and page.get_by_role("button", name="Send").is_visible()
    return checks


def browser_for(p):
    return p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))


def controls(root):
    fixes = {
        "chip": CHIP.replace("gap:1px;padding:6px 12px 6px 1px", "gap:6px;padding:6px 12px"),
        "resize": RESIZE.replace("window.onresize = () => openChat('Ada');", ""),
        "composer": COMPOSER.split("<script>")[0] + """
<button id=remove hidden>Remove</button><script>
const $ = s => document.querySelector(s), d = $('textarea'), f = $('input'), a = $('button');
function grow() {
  d.style.height = 'auto';
  d.style.height = d.scrollHeight + (f.files.length ? 32 : 0) + 'px';
  $('#remove').hidden = !f.files.length;
}
d.oninput = f.onchange = grow;
$('#remove').onclick = () => { f.value = ''; grow(); };
d.onkeydown = e => {
  if (!e.isComposing && e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); a.click(); }
};
a.onclick = () => {
  if (a.textContent === 'Stop') { a.textContent = 'Send'; return; }
  $('output').textContent = d.value; d.value = ''; a.textContent = 'Stop'; grow();
};
</script>"""
    }
    with sync_playwright() as p:
        browser = browser_for(p)
        for case, fixed in fixes.items():
            folder = root / case
            before = probe(browser, case, folder, root)
            (folder / "index.html").write_text(fixed)
            after = probe(browser, case, folder, root)
            if all(before.values()) or not all(after.values()):
                raise RuntimeError((case, before, after))
            print(case, "seeded failures", [k for k, v in before.items() if not v], "control passed")
        browser.close()
