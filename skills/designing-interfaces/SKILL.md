---
name: designing-interfaces
description: "Design rules for interface components, each with CSS that was measured in a browser. Covers pill-shaped controls (buttons, chips, tags, badges, outlined labels, suggested-prompt buttons in an AI chat): the label's padding against a rounded end, an icon centred in the end, and the icon-to-label gap. Covers prompt inputs (the message field or composer of a chat or AI interface): a one-line pill that grows into a two-row panel, a capped scrolling editor, and where Attach, Send and Stop sit. Use when building, restyling or reviewing any web control with fully rounded ends, a custom-drawn one on iOS or Android, or a chat message field, or when a rounded control's text looks cramped or its icon looks off-centre. Not for page layout, navigation, or system controls that keep their default spacing."
---

# Designing interfaces

Rules for interface components. Each rule set is a reference file with its rules, its CSS, the conditions they depend on and the measurements that confirm them. Read the file for the component before writing or reviewing its styles.

- Pill-shaped controls (a button, chip, tag, badge, outlined label, suggested-prompt button or other control whose ends are full semicircles): read [Pill-shaped controls](references/pill-controls.md). Equal padding makes a label look under-padded against the round end and leaves an icon inward of the end's centre. On the web, apply the rules to every such control. On iOS and Android, apply them to a custom-drawn pill and leave a system control's default spacing alone.
- Prompt inputs (the message field of a chat or AI interface, with Attach and Send inside it): read [Prompt inputs](references/prompt-inputs.md). The field is a pill on one line. When the text wraps, the editor takes a full upper row and the controls move to a lower row. The rules were measured on the web only.

## Apply a rule set

- Keep each value as the formula on its custom property. The formulas follow the control's font size and line height; a pixel number copied from one size is wrong at the next.
- Map the selectors to the project's markup and existing component. Keep the custom-property names, so the reference still describes the code.
- Confirm the result with the measurements in the reference's "Check the result" section. A screenshot does not show a 4px inset.
- Keep the measured pill or icon geometry inside a separate interactive area. Reserve at least 44 × 44 pt on iOS, 48 × 48 dp on Android and 44 × 44 CSS px on touch-capable web. Prefer 48 × 48 CSS px for shared Android layouts. Preserve native control spacing. Check the actual hit bounds of Attach, Send, Stop and removal controls in both composer layouts. Tap near each edge and between neighbours to catch overlap, clipping and keyboard obstruction.
- Report each check as measured or not measured.
