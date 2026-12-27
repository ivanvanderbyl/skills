# Design for iPhone Duo

Apply Apple’s [Designing for iPhone Duo](https://developer.apple.com/design/human-interface-guidelines/designing-for-iphone-duo) to the iOS host, including single-pane pages. Keep one hierarchy and the same content, state and actions across displays. Record the adaptations in the [page map](platforms-and-pages.md). Preserve accepted project placements until the user agrees to change them.

## Resize the existing page

Use the current container bounds, size classes, layout margins and safe area insets. The outer display normally has compact width and the inner display regular width. Split View can narrow the app while the phone stays open. Avoid fixed display widths, device checks and separate layouts for each pose. Check SDK and runtime availability before using new APIs. Keep the adaptive layout on older systems.

- **Navigation.** When showing a parent alongside its detail helps the task, prefer `NavigationSplitView` or `UISplitViewController`. Report changes in [pane capacity](pane-navigation.md) to the core and render its selection. A fold can change the space around content without changing capacity. Retain the item, draft, scroll anchor and logical focus without adding a history entry.
- **Paired content.** For two views within a page, consider `ArrangementView` or `UIArrangementViewController`. A split arrangement places them side by side when wider than tall and stacks them when taller than wide. An overlay layers them until a fold divides the space, then places one on each side. Keep navigation and tabs outside the arrangement. It does not own a path or add a pane to the core.
- **Content bounds.** Inset scrolling content and align controls within the safe area. Its margins can be asymmetric, so centre a card in the usable space rather than the screen. Backgrounds and artwork can extend under bars. A non-scrolling view without bars can span the display if content clears the status bar and Dynamic Island.
- **Games.** Keep the game playable in each pose. Prefer changing the aspect ratio to fill the display while keeping text and controls stable in size. Fill unavoidable bands with artwork.

## Accommodate reserved regions

Prefer [system containers and presentations](https://developer.apple.com/documentation/technologyoverviews/preparing-your-app-for-iphone-duo). Split views adjust column widths and margins. Sheets, alerts and context menus move clear of the fold. When custom content still conflicts, inspect active `ReservedRegion` frames in SwiftUI or `UIView.ReservedRegion` in UIKit.

- **Occlusion.** The outer camera always reserves space and its region can grow for a Live Activity in the Dynamic Island. The inner camera reserves space while active. Keep essential content and hit targets clear as the region changes.
- **Division.** A partial fold can divide the inner display. Move only the elements at risk. Prefer an even number of grid columns so items can fall on either side. Release the gap when the division becomes inactive.

## Let iOS place the bars

Use native navigation controls, toolbars and tab bars. The system normally places them vertically on the outer display and on the inner display in landscape. In portrait on the inner display, bars stay horizontal.

The outer display’s controls follow the camera. In Split View each app uses its outside edge. Mirror logical content in right-to-left layouts, but leave the hardware-aligned bar on its physical side. For custom content that needs the current edge, read `toolbarVerticalEdge` in SwiftUI or `verticalBarEdge` in UIKit. Position a custom UIKit bar with `layoutGuide(for: .bar(onEdge: edge))`.

- Preserve the relative order of controls across poses. Put Back or Close at the top, followed by prominent actions such as Done. Group related items with system spacing (`ToolbarItemGroup`). Keep actions near their content, such as filters above the list even when detail actions move to the side.
- Supply both a title and a symbol for toolbar items so iOS can show an icon on the side and a name in overflow. Use text-only buttons sparingly. They and custom views stay horizontal by default. Keep a control on the same axis when its state changes.
- Use the system overflow menu (`ToolbarOverflowMenu`) and reserve the ellipsis for it. Items overflow from the bottom up by default. Set visibility priority on groups first, then individual items, to keep frequent actions and important badges visible longer.
- When space runs out, preserve tabs for browsing by letting toolbar actions overflow. For tasks such as editing, minimise tabs first to keep task actions visible. Record how to reach each displaced action. See [Adjusting bar behavior on iPhone Duo](https://developer.apple.com/documentation/technologyoverviews/adjusting-bar-behavior-on-iphone-duo).

## Verify on Duo

Build with Xcode 27.1 or later to test vertical bars. Run the shared journey on a physical iPhone Duo or its simulator. An iPad resize can test capacity but cannot verify Duo’s reserved regions or bars.

Use Xcode’s Device Hub to preview poses. Check closed, partially folded and fully open in each supported orientation. Include both camera edges in closed landscape, a book or tabletop fold and both sides of Split View when open.

1. Start a task, then open, rotate, partially fold and close without restarting it. For example, type two digits into a centred form. Check that both digits and focus survive, the form follows the safe area and its actions stay above the keyboard.
2. Exercise the controls in constrained space, including overflow and pane-local actions. Check that labels and hit targets clear the fold and cameras with enlarged text, right-to-left layout and any affected sheet or popover. If the app uses the inner camera, check activation and deactivation.
3. Capture the settled layouts and record the transitions. Report the device, OS, pose, orientation and window configuration with the [receipts](evidence-and-resumption.md#receipts). Mark an unavailable required case `blocked`.
