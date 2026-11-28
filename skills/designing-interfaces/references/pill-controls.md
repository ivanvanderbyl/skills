# Pill-shaped controls: optical padding and concentric icons

A pill is a control whose ends are full semicircles and that holds a label, an icon or both. Buttons, chips, tags, badges, outlined labels and the suggested-prompt buttons of an AI chat are pills when their ends are fully round. Equal padding with a large `border-radius` goes wrong in two ways:

- The round end removes background beside the label, so the label looks under-padded. An inline padding of 16px on a 40px-tall pill reads as about 12px.
- An icon padded like text sits inward of the end's centre.

The fix treats the two kinds of content in opposite ways: move a label away from the end, and move an icon into it.

## Where the rules apply

- **Web:** apply the rules to every pill. The browser gives a pill no optical correction, so a pill without them has both faults.
- **iOS and Android:** a system control that draws its own capsule keeps its default spacing. Examples are a SwiftUI `Button` with a bordered style and `.buttonBorderShape(.capsule)`, and a Material chip. Do not add the correction to it. Apply the rules to a custom pill, where the project sets the padding and draws the capsule itself, such as hand-set padding over a `Capsule()` background.

For a custom native pill, compute the same two values in points or dp from the pill's radius `r`, its block padding and its inline padding:

- A label beside an end is inset from that end by the inline padding plus `r * (1 - π/4)`, which is `0.2146 * r`.
- An icon beside an end is inset from the top, the bottom and that end by the block padding.

## CSS

```css
.pill {
  --py: 0.5em; /* block padding */
  --px: 1em; /* inline padding */
  --pill: calc(var(--py) + 0.5lh); /* half the height of a one-line pill */
  --edge: calc(var(--pill) * (1 - pi / 4)); /* width a round end takes from a label */

  display: inline-flex;
  align-items: center;
  gap: max(var(--py), var(--px) - (1lh - 1cap) / 2);
  padding: var(--py) var(--px);
  border-radius: var(--pill);
}

.pill > .icon {
  flex: none;
  width: 1lh;
  height: 1lh;
}

/* An icon beside an end moves into it. */
.pill > .icon:first-child {
  margin-inline-start: calc(var(--py) - var(--px));
}
.pill > .icon:last-child {
  margin-inline-end: calc(var(--py) - var(--px));
}

/* A label beside an end moves away from it. */
.pill > .label:first-child {
  margin-inline-start: var(--edge);
}
.pill > .label:last-child {
  margin-inline-end: var(--edge);
}
```

The children are `.icon` and `.label` elements in one of these orders: label; icon, label; label, icon; icon, label, icon; icon. Wrap the label text in an element, because a bare text node cannot take the margin.

## What each value does

- `--pill` is the radius of the end. A one-line pill is `2 * --py + 1lh` tall, so half of it is `--py + 0.5lh`. Use it for `border-radius` so the other formulas work from the real radius.
- `--edge` is the padding a label loses to a round end. Each corner of radius `r` removes `r² * (1 - π/4)` of background. The two corners of one end, spread over the pill's height of `2r`, remove a width of `r * (1 - π/4)`, which is about `0.2146 * r`. The margin puts that width back.
- The icon margin `--py - --px` is negative. It leaves a `1lh` icon `--py` from the top, the bottom and the end of the pill, which makes the icon concentric with the end. An icon-only pill becomes a circle.
- `gap` is `--px` less half the difference between the line height and the cap height, and never less than `--py`. The source gives this as the icon-to-label space that matches the label's outer padding.
- Set `--py` in `em`. The source advises against `cap` for block padding, because the pill's height then changes with the font family.

## Reduced radius

For a corner radius smaller than half the height, scale `--edge` by the radius:

```css
.pill {
  --r: 0.75em;
  --edge: calc(var(--r) * (1 - pi / 4) * var(--r) / var(--pill));
  border-radius: var(--r);
}
```

- Keep `--r` at or below `--pill`, and use the same `--r` for `border-radius` and `--edge`. With `--r: 999px` the label's margin computed to more than 10000px.
- This formula divides a length by a length. Chrome 140, Safari 26 and Firefox 158 are the first versions that accept it. An older browser drops the declaration, and the label gets no margin. Use the default `--edge` for a full pill; it has no division.
- The icon margin is derived for a full pill. This variant was measured with a label only.

## Conditions the formulas depend on

- Give `.icon` and `.label` the pill's `font-size` and `line-height`. The `em` and `lh` units inside these custom properties resolve on the element that uses the property, not on the pill. An icon with `font-size: 0.75em` on a 16px pill measured 18px wide, 10px from the end and 11px from the top and bottom, so it was no longer concentric.
- Keep the label on one line. A wrapped label makes the pill taller than `2 * --pill`, and the ends stop being semicircles.
- When the pill has a border, as an outlined label or chip does, add the border width to the radius: `--pill: calc(var(--py) + 0.5lh + var(--bw))`. The border adds to the height, and `--pill` must stay half of it.
- The CSS needs the `lh` and `cap` units and the `pi` constant in `calc()`. Check them against the project's browser targets.

## Check the result

Measure the boxes in a browser with `getBoundingClientRect()`:

1. For an icon beside an end, the distances from the icon to the pill's top, bottom and end edges are equal.
2. For a label beside an end, the distance from the label to the end edge is `--px + --edge`, plus the border width.
3. For an icon-only pill, the width equals the height.

Expected values at `font-size: 16px` and `line-height: 1.5` with the default properties: the pill is 40px tall with a 20px radius, `--edge` is 4.29px, an icon is 8px from the top, bottom and end, and a label is 20.28px from its end. The gap measured 9.84px; it varies with the font's cap height.

## Evidence

The rules and formulas come from a written summary of a video about pill-button spacing. The video was not consulted. The values in "Check the result" and the measurements quoted in this file were taken in Chromium 157, in left-to-right and right-to-left direction, for all five child orders and for a 2px border. Whether the `gap` formula looks balanced is the source's claim and was not measured. Nothing in this file was measured on iOS or Android: the spacing of system controls was not inspected, and the native values for a custom pill are the same arithmetic without a device check.
