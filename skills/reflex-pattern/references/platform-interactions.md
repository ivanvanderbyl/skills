# Platform interaction defaults

Fill in the [page map](platforms-and-pages.md) before implementing a shell. For each size and platform record the visible way out, gesture owner, destination on completion, state on cancellation, return focus, control locations and effective touch bounds. Reuse a shell row where these stay the same. Preserve the same tasks, labels and outcomes across hosts. The input that invokes a task can differ.

## Who owns the edge?

| Host | Default | When there is nothing to go back to |
| --- | --- | --- |
| iOS | Keep the native navigation stack’s interactive pop from the leading edge on pushed screens. Preserve the visible Back control. Allow system-supported gestures elsewhere. A sheet uses its own dismissal path, including a downward drag where allowed. | At the stack root leave the edge alone. Do not open a drawer or switch tabs as a substitute for Back. |
| Android | With gesture navigation, both physical side edges belong to system Back. Use the platform Back dispatcher for gesture, button and predictive Back. Keep the bottom system gesture area clear. | Yield to the system. Toolbar Up follows the app hierarchy and can differ from Back after an external deep link. |
| Web | Leave edge swipes and trackpad history gestures to the browser. Restore the destination of the activated history entry once, including Forward. Give in-app navigation a real link or button. | Allow history to leave the app. For a direct link offer a visible parent link without relying on an earlier entry. |

Use logical leading and trailing positions in right-to-left layouts. Keep Android Back available on **both** sides. Give a drawer a visible opener. Start custom row swipes, carousels, range drags and canvas gestures inside the content. Avoid broad gesture exclusions, full-screen swipe recognisers and global scroll suppression. Give swipe-only actions an accessible button or menu alternative.

Let the host resolve keyboard and transient dismissal first. A consumed event ends there. For a browser overlay, decide up front whether it owns a history entry. Escape closes the top dismissible surface. Never trap history with synthetic entries. Apply the same unsaved-change policy to every exit from an editor.

Preview an interactive transition without mutating durable state. On cancellation restore the starting view, draft, selection, scroll and focus. On completion send exactly one intent for the resolved destination. Avoid dispatching again from the animation callback, route observer or history listener. A pane slide retains its path. Explicit Close can remove a pane. Resizing alone never adds a history entry.

## Where controls live

These defaults apply when a project has no more specific placement. Match web and Android chrome at equivalent widths. Use native iOS control roles and system spacing, including Liquid Glass where supported. On [iPhone Duo](iphone-duo.md#let-ios-place-the-bars), treat leading and trailing bar slots as semantic roles. Let iOS place them on the current axis and choose which edge carries vertical controls.

| Role | Web and Android | iOS |
| --- | --- | --- |
| Root navigation | Compact bottom destinations or a leading menu opener. Switch to a leading rail or sidebar with room. | Native tab bar on compact screens, sidebar where appropriate on wider screens. |
| Pushed page | Parent link on web or Up on Android in the top leading slot. Replace a collapsed sidebar opener there when navigating deeper. | Native Back at the leading end of the navigation bar. Avoid a second custom arrow. |
| Page actions | Search and filters near the list header. Primary action and overflow at the trailing end of the page toolbar. | Use native search placement and trailing toolbar actions. Keep frequent actions reachable when the title collapses. |
| Edit or dismiss | Close at the dialog’s top trailing corner when needed. Group Cancel then Save at the trailing end of the action row. For full-screen editing use leading Cancel and trailing Save. | For an edit sheet use leading Cancel and trailing Save or Done. Use the native dismissal affordance for a read-only sheet. |
| Persistent detail | Place Close in the detail header. Keep the list visible and return focus to the originating row. | Use the native split-view controls. A pushed detail uses Back. Give a dismissible inspector its own Close. |
| Composer | Attach leading, Send or Stop trailing, above keyboard and navigation insets. | Same roles in the keyboard-safe accessory area. |

Keep actions discoverable after a rail expands, a title collapses or a keyboard appears. If an action moves into overflow, record its new route. Never let an icon change meaning silently when the layout changes.

## Touch bounds

| Host | Project default for each independently tappable control |
| --- | --- |
| iOS | At least 44 × 44 pt |
| Android | At least 48 × 48 dp |
| Touch-capable web, including hybrid devices | At least 44 × 44 CSS px. Prefer 48 × 48 CSS px for shared Android layouts. |

Measure the interactive region separately from the painted icon, pill or row. A 24-unit icon centred in a 48-unit button has 12 units of padding per side. Use a real button or native hit region. Reserve space for the whole target in layout. Adjacent hit regions must never overlap or extend under a system inset, hinge or clipping parent. A row and its trailing action need distinct accessible targets. Reflow a crowded toolbar or move secondary actions into overflow before shrinking targets. Leave inline prose links in text flow.

## Prove the mapping

- **Transactions → detail → Edit.** Cancel an interactive dismissal halfway where supported. The same draft and field remain. Dismiss the editor deliberately. Focus returns to Edit. One further Back on a compact pushed detail returns to the selected row. On wide screens check the mapped Close separately. Verify browser Forward restores the recorded entry.
- **Gesture conflicts.** Test both layout directions, an interior row swipe and the adjacent system edge. On Android test both edges, predictive cancellation where supported and button navigation. On iOS test a pushed page and root. On web test direct entry and ordinary history. Record unavailable combinations as blocked.
- **Hit testing.** Measure effective bounds in host units. Tap just inside each side and between neighbours, including with enlarged text and the keyboard open. Verify only the intended action fires. Check keyboard and screen-reader access separately. Capture the procedure and observed outcomes. A screenshot alone cannot prove gesture routing or hit testing.

Platform references include [Apple navigation gestures](https://developer.apple.com/documentation/uikit/uinavigationcontroller/interactivepopgesturerecognizer), [sheets](https://developer.apple.com/design/human-interface-guidelines/sheets), [buttons](https://developer.apple.com/design/human-interface-guidelines/buttons), [Android gesture navigation](https://developer.android.com/develop/ui/views/touch-and-input/gestures/gesturenav), [Up and Back](https://developer.android.com/guide/navigation/principles), [Compose touch targets](https://developer.android.com/develop/ui/compose/accessibility/api-defaults) and [WCAG enhanced target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-enhanced.html). The web value here is a project default.
