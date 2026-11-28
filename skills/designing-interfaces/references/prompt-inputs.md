# Prompt inputs: a pill that grows into a panel

A prompt input is the message field of a chat or AI interface: one shell that holds an editor, a leading Attach control and a trailing Send control. These rules were measured on the web only. Nothing in this file was run on iOS or Android or with a phone keyboard.

## Rules

- **One line:** make the shell a pill, with Attach, the editor and Send in one row. Set the shell's padding to `(shell height - control size) / 2`, so each control is the same distance from the top, the bottom and its end, and is concentric with the round end.
- **Wrapped text:** when the text needs a second line, move the editor to an upper row that spans the shell, and put Attach and Send in a lower row at the same ends. Text never wraps between the two controls.
- **Cap:** cap the text region's height and scroll inside it. Keep the controls row outside the scroll box, so Attach and Send stay visible at any text length. Do not limit the number of lines.
- **Stable switch:** choose the layout from the width the editor has in the one-line layout, in both layouts. A choice made from the editor's current width flips on every input for text that wraps between the controls but fits the full row.
- **Shrink:** when the text fits one line again, return to the pill.
- **Stop:** while a reply is running, show Stop in Send's place at the same size, and keep the editor editable so the person can draft the next message.
- **Empty draft:** disable Send while the draft is empty, unless the product sends an example prompt or an attachment-only message from an empty field.
- **Keys:** Enter sends a draft that is not blank, and Shift+Enter inserts a line break. Ignore an Enter that confirms an input-method composition: send only when `event.isComposing` is false.
- **Attachments:** show attachments as a wrapping strip inside the shell, above the text. A shell with attachments uses the two-row layout.
- **Focus:** give the editor no outline of its own. Show a ring on the shell when focus is anywhere inside it, and keep a separate keyboard focus ring on Send.
- **Transcript:** when the prompt input overlays the bottom of a transcript, reserve the shell's measured height plus its bottom offset at the end of the scroll content, so the last message clears it.
- **Phone keyboard:** keep the prompt input above the on-screen keyboard, and test that on real iOS and Android devices. A narrow desktop browser window does not show keyboard behaviour.

## CSS

```css
.composer {
  --control: 2.5rem; /* Attach, Send and Stop */
  --pad: 0.75rem; /* shell padding: (shell height - control) / 2 */
  --gap: 0.5rem;
  --line: 1.625rem; /* line height of the text */
  --cap: 12rem; /* tallest text region before it scrolls */

  position: relative;
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  gap: var(--gap);
  padding: var(--pad);
  border-radius: calc(var(--control) / 2 + var(--pad));
}

.composer > .attach,
.composer > .send {
  width: var(--control);
  height: var(--control);
  border-radius: 50%;
}

.composer > .editor {
  padding-block: calc((var(--control) - var(--line)) / 2);
}

.composer .text {
  min-height: var(--line);
  max-height: var(--cap);
  overflow-y: auto;
  line-height: var(--line);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

/* Wrapped text: the editor takes the upper row, the controls keep their ends below. */
.composer[data-expanded] > .editor {
  grid-area: 1 / 1 / 2 / -1;
  padding: 0.25rem var(--pad);
}
.composer[data-expanded] > .attach {
  grid-area: 2 / 1;
}
.composer[data-expanded] > .send {
  grid-area: 2 / 3;
}

/* Hidden copy of the text, laid out at the one-line editor width. */
.composer > .probe {
  position: absolute;
  visibility: hidden;
  pointer-events: none;
  line-height: var(--line);
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}
```

```html
<form class="composer">
  <button type="button" class="attach" aria-label="Attach"></button>
  <div class="editor">
    <div class="text" contenteditable="plaintext-only" role="textbox" aria-multiline="true" aria-label="Message"></div>
  </div>
  <button type="submit" class="send" aria-label="Send"></button>
  <div class="probe" aria-hidden="true"></div>
</form>
```

```js
function fitComposer(composer) {
  const text = composer.querySelector(".text");
  const probe = composer.querySelector(".probe");
  const style = getComputedStyle(composer);
  const controls = composer.querySelector(".attach").offsetWidth + composer.querySelector(".send").offsetWidth;
  const oneLineWidth =
    composer.clientWidth - 2 * parseFloat(style.paddingLeft) - controls - 2 * parseFloat(style.columnGap);

  probe.style.width = `${oneLineWidth}px`;
  probe.textContent = text.innerText.replace(/\n$/, "") + "\u200b";
  const wraps = probe.offsetHeight > parseFloat(getComputedStyle(probe).lineHeight);
  composer.toggleAttribute("data-expanded", wraps);
}

for (const composer of document.querySelectorAll(".composer")) {
  composer.querySelector(".text").addEventListener("input", () => fitComposer(composer));
  new ResizeObserver(() => fitComposer(composer)).observe(composer);
}
```

Map the selectors and the editor element to the project's own. The editor can be any element that grows with its content. Put Stop in the `.send` slot.

## What each value does

- `--pad` is `(shell height - --control) / 2`. With a 40px control and 12px padding the one-line shell is 64px tall, its radius is 32px, and each control is 12px from the top, the bottom and its end.
- `border-radius` is half the one-line height and stays the same in the two-row layout, where it reads as a panel's corner radius.
- The editor's block padding in the one-line layout centres one line of text on the controls: `(--control - --line) / 2`.
- In the two-row layout the shell's height is `2 * --pad`, plus the editor's 4px top and bottom padding, plus the text region, plus `--gap`, plus `--control`.
- `--cap` of 192px with a 26px line shows seven full lines and part of an eighth. The partial line shows that the text scrolls.
- `.probe` holds a copy of the text at the width the editor has between the two controls. `fitComposer` uses the two-row layout when that copy is taller than one line.

## Reference dimensions

These values come from one production web prompt input. Keep the relationships and take the sizes, type and colours from the project's own tokens.

- Shell: 64px tall on one line, 12px padding, 32px radius. The edge is a 1px shadow spread with no border, so the height and the insets contain no border width.
- Controls: 40px circles. The Attach plus is 20px, the Send arrow is 16px, and the Stop square is 12px.
- Text: 17px with a 26px line. The placeholder uses the same size and line.
- Gaps: 8px between columns and rows. Attachment chips are 6px apart, and the strip is 8px above the editor.
- Width in a conversation: a centred column of at most 704px with 16px side gutters, 16px above the bottom of the pane.
- Height changes have no transition.

## Colour roles

Give each part one colour role, and take the value for each theme from the project's tokens. These are the roles the measured prompt input uses in its light and dark themes.

- **Shell surface:** the floating surface colour, the one the project uses for popovers and menus.
- **Shell edge:** the border colour, drawn as the 1px shadow spread. A floating shell adds a large soft shadow outside that edge.
- **Draft text and the Stop glyph:** the foreground colour.
- **Placeholder and the idle Attach glyph:** the muted foreground colour. Both use the same role.
- **Send:** the fill is the primary action colour, and the arrow is that colour's foreground. Hover keeps the fill and adds a small shadow.
- **Disabled Send:** a neutral fill with a muted neutral glyph.
- **Attach and Stop:** no fill when idle. Hover adds a neutral fill, and the glyph takes the foreground colour.
- **Shell focus ring:** 2px of the primary action colour at 12% opacity.
- **Send keyboard focus ring:** 3px of the project's focus ring colour, separate from the shell's ring.

## Check the result

Measure the boxes in a browser with `getBoundingClientRect()`. Expected values are for the default properties and a 16px root font size.

1. Empty, and with one short line, the shell is 64px tall, and Attach and Send are each 12px from the top, the bottom and their end.
2. With three lines, the shell is 158px tall, the text region is 78px, and Attach and Send are each 12px from the bottom and their end.
3. With more text than the cap holds, the text region is 192px, its `scrollHeight` is larger than its `clientHeight`, the shell is 272px tall, and both controls are inside the shell.
4. With text that wraps at the one-line width but fits the full row, the shell uses the two-row layout, is 106px tall, and keeps that layout when the input event repeats.
5. After the text is deleted, the shell is 64px tall again.

## Evidence

The rules and the reference dimensions come from a written measurement guide for one production web prompt input. Its author measured it in Chromium at 390px and 1280px viewport widths, in light and dark themes. That product's source code was not read for this file.

The CSS, markup and script in this file are a separate minimal implementation of the layout rules. The values in "Check the result" were measured on it in Chromium 157 at 390px and 1280px viewport widths, with the text set by script.

Not checked on this implementation: typed and pasted input, Enter and input-method handling, Stop, attachments, focus rings, the colour roles and the transcript offset. The test page used placeholder colours. Not checked by either source: a phone keyboard, iOS, Android and browsers other than Chromium.
