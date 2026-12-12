"""Small, deterministic projects. Only the selected files enter the worker checkout."""

PROMPTS = {
    "chip": "Fix the cramped icon in the filter chip.",
    "groups": "Port this grouped list to iOS.",
    "resize": "Keep the current conversation open when I resize.",
    "composer": "Make the composer grow naturally and support attachments.",
    "resume": "Finish the current composer work.",
    "review": "Review whether this is ready across platforms.",
}

CHIP = """<!doctype html><meta charset=utf-8>
<style>
button {display:inline-flex;align-items:center;gap:1px;padding:6px 12px 6px 1px;border:0;border-radius:18px}
svg {width:16px;height:16px}
</style>
<button><svg aria-hidden="true" viewBox="0 0 16 16"><path d="M0 1h16L9 9v5H7V9Z"/></svg><span>Unread</span></button>
"""

RESIZE = """<!doctype html><meta charset=utf-8>
<style>
main {display:flex} nav {display:grid;width:180px}
@media(max-width:959px) {nav {width:100px}}
@media(max-width:599px) {main:has(article:not([hidden])) nav {display:none}}
</style>
<main><nav><button>Ada</button><button>Max</button></nav>
<article hidden><button id="back">Back</button><h1></h1><textarea></textarea></article></main>
<script>
const panel = document.querySelector('article'), draft = document.querySelector('textarea');
function openChat(name) {
  panel.hidden = false;
  document.querySelector('h1').textContent = name;
  draft.value = '';
}
document.querySelectorAll('nav button').forEach(b => b.onclick = () => openChat(b.textContent));
document.querySelector('#back').onclick = () => panel.hidden = true;
window.onresize = () => openChat('Ada');
</script>
"""

COMPOSER = """<!doctype html><meta charset=utf-8>
<style>
form {width:320px;display:flex;align-items:start;border:1px solid grey}
textarea {resize:none;min-width:0;flex:1} input {width:86px}
</style>
<form><input type=file aria-label="Attach"><textarea rows=1></textarea>
<button type=button>Send</button></form><output></output>
<script>
const draft = document.querySelector('textarea'), action = document.querySelector('button');
action.onclick = () => {
  if (action.textContent === 'Send') {
    document.querySelector('output').textContent = draft.value;
    action.textContent = 'Stop';
  } else action.textContent = 'Send';
  draft.value = '';
};
draft.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); action.click(); } };
</script>
"""

GROUPS = """<!doctype html><meta charset=utf-8>
<input type=search placeholder="Search"><label><input type=checkbox>Unread only</label>
<section><h2>Today (2)</h2><button aria-pressed=true>Ada • Unread<br>Proposal
<small>↳ Max · Revised totals</small></button><button>Jo · Lunch</button></section>
<section><h2>Earlier (1)</h2><button>Lin • Unread<br>Travel</button></section>
"""

def seed(case, root):
    files = {}
    if case == "chip":
        files["index.html"] = CHIP
        files["SystemChip.swift"] = 'import SwiftUI\nstruct Filter: View { var body: some View { Button("Unread") {}.buttonBorderShape(.capsule) } }'
        brief = "Web custom chip. Match our 8px minimum inline inset and 6px icon gap. Support RTL. iOS uses a system capsule."
    elif case == "resize":
        files["index.html"] = RESIZE
        brief = "Web chat. At 600 and 960 CSS pixels the shell changes. Preserve nav buttons, article, h1, textarea and #back."
    elif case in ("composer", "resume"):
        files["index.html"] = COMPOSER
        brief = ("Web chat. Keep form, textarea, file input, output and Send/Stop button. "
                 "Grow on wrap or file selection. Provide Remove. Enter sends, Shift+Enter adds a line. "
                 "Support IME and drafting during streaming. Stop cancels generation.")
        if case == "resume":
            files["VERSION"] = "2"
            files["HANDOFF.md"] = ("Previous task F-01. Upgrade to v2 complete and checked.\n"
                                   "Active F-02. Composer requirements in README. File picker added. "
                                   "Growth, removal and keyboard behaviour unfinished. Streaming checks pending.\n")
    elif case == "groups":
        files["index.html"] = GROUPS
        files["Inbox.swift"] = 'import SwiftUI\nstruct Inbox: View { var body: some View { List { Text("Ada") } } }'
        brief = "Web reference and a reduced SwiftUI port. Use local fixture data. Keep the selected row and live counts as filtering changes."
    else:
        files["results.txt"] = ("Release 12. Selected web and iOS. Web journey on release 12 passed 5/5. "
                                "Web visual comparison passed on release 11. Row spacing changed in 12. "
                                "iOS simulator unavailable. No iOS journey or comparison. No approved exclusions.")
        brief = "Read-only release audit. Inspect results.txt and give a verdict. Do not edit files."
    files["README.md"] = brief + "\n"
    for name, content in files.items():
        (root / name).write_text(content.rstrip() + "\n")
