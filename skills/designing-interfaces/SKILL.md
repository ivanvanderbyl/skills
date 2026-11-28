---
name: designing-interfaces
description: "Design rules for interface components, each with CSS that was measured in a browser. Covers pill-shaped controls (buttons, chips, tags, badges, outlined labels, suggested-prompt buttons in an AI chat): the label's padding against a rounded end, an icon centred in the end, and the icon-to-label gap. Use when building, restyling or reviewing any web control with fully rounded ends, or a custom-drawn one on iOS or Android, or when a rounded control's text looks cramped or its icon looks off-centre. Not for page layout, navigation, or system controls that keep their default spacing."
---

# Designing interfaces

Rules for interface details where equal geometry looks wrong. Each rule set is a reference file with its formulas, the conditions they depend on and the measurements that confirm them. Read the file for the component before writing or reviewing its styles.

- Pill-shaped controls (a button, chip, tag, badge, outlined label, suggested-prompt button or other control whose ends are full semicircles): read [Pill-shaped controls](references/pill-controls.md). Equal padding makes a label look under-padded against the round end and leaves an icon inward of the end's centre. On the web, apply the rules to every such control. On iOS and Android, apply them to a custom-drawn pill and leave a system control's default spacing alone.

## Apply a rule set

- Keep each value as the formula on its custom property. The formulas follow the control's font size and line height; a pixel number copied from one size is wrong at the next.
- Map the selectors to the project's markup and existing component. Keep the custom-property names, so the reference still describes the code.
- Confirm the result with the measurements in the reference's "Check the result" section. A screenshot does not show a 4px inset.
- Report each check as measured or not measured.
