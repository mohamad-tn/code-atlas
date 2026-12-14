# Accessibility

This statement covers the standalone dashboard rendered as `CODE_ATLAS.html` or `atlas.html`, and the Pages demo at [mohamad-tn.github.io/code-atlas/demo](https://mohamad-tn.github.io/code-atlas/demo/). The renderer embeds the same viewer source in those files.

## Verified interface support

The dashboard includes a skip link, visible focus styles for keyboard-focused controls, and keyboard-operable buttons. Graph nodes and relationships are focusable and respond to Enter or Space. The view tabs support arrow-key navigation, Home and End, and a single tab stop. Each tab identifies its panel. Focus returns to the corresponding file, graph item, or filter after dashboard updates that replace those controls.

The expanded graph is exposed as a dialog. Tab and Shift+Tab cycle through its controls, and Escape closes it. Global search shortcuts do not move focus outside the expanded graph. Outside that dialog, `/` and Ctrl/Command+K focus search, and Escape clears a query.

The language and audience choices expose their selected state. Search and file controls have names, and file-row names include the full path and visible warning states. The dashboard has English and Arabic interface strings. Selecting Arabic sets the document language to Arabic and direction to RTL. CSS includes logical-direction rules and a `prefers-reduced-motion` rule that disables transitions and animations and uses automatic scrolling.

Calculated foreground/background ratios for the source-declared text, muted, and accent colors exceed 4.5:1 on the dashboard's page, card, and accent surfaces in both themes. The matching warning, error, and success color pairs also exceed 4.5:1. These calculations cover the named palette pairs, not every rendered component.

## Supported browsers

The project has not defined or verified a browser/version support matrix. The dashboard uses modern browser features, including inline JavaScript, SVG, CSS custom properties, and `color-mix()`. No specific browser or version is currently promised.

## Known limitations

Graph panning uses pointer dragging; keyboard users can use the zoom, fit, and reset controls, but there is no keyboard pan control. Graph nodes and relationships are individual tab stops, which can make large maps lengthy to traverse. Arabic layout and text have not had a dedicated visual or language review. No screen-reader or assistive-technology compatibility audit has been completed. The project does not claim WCAG conformance.

The automated tests check source markers, generated-file synchronization, JavaScript syntax, and declared color pairs. They are not a substitute for testing with browsers, screen readers, or other assistive technology.

## Report an accessibility barrier

Use the [accessibility barrier issue form](https://github.com/mohamad-tn/code-atlas/issues/new?template=accessibility_barrier.yml). Include the page or view, what blocked you, steps to reproduce, and browser or assistive-technology details if available. Do not post secrets or private repository content.