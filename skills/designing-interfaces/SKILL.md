---
name: designing-interfaces
description: "Design rules for interface components, each with CSS that was measured in a browser. Covers pill-shaped buttons, chips, tags and badges: the label's padding against a rounded end, an icon centred in the end, and the icon-to-label gap. Use when building, restyling or reviewing a control with fully rounded ends, or when a rounded button's text looks cramped or its icon looks off-centre. Not for page layout or navigation."
---

# Designing interfaces

Rules for interface details where equal geometry looks wrong. Each rule set is a reference file with its formulas, the conditions they depend on and the measurements that confirm them. Read the file for the component before writing or reviewing its styles.

- Pill-shaped controls (a button, chip, tag or badge whose ends are full semicircles): read [Pill buttons](references/pill-buttons.md). Equal padding makes a label look under-padded against the round end and leaves an icon inward of the end's centre.

## Apply a rule set

- Keep each value as the formula on its custom property. The formulas follow the control's font size and line height; a pixel number copied from one size is wrong at the next.
- Map the selectors to the project's markup and existing component. Keep the custom-property names, so the reference still describes the code.
- Confirm the result with the measurements in the reference's "Check the result" section. A screenshot does not show a 4px inset.
- Report each check as measured or not measured.
