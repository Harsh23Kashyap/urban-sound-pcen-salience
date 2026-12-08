# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e). Screenshots looked at as images: the desktop step screenshot after picking a row, the tablet 200% text screenshot and the phone 250% text screenshot (the last two cropped to the first screen and to the condition panel).

## Signs found and fixed

- Layout: at 200% text the five meter strips drew on top of the headline instead of inside their rows. Cause: a stray closing brace left in site.css when the narrow-width media query was removed. Fixed by deleting it; a geometry probe then put each strip inside its own row (48 px tall at 200%).
- Layout: at 250% text on a phone, each condition name was squeezed to one letter per line, because the figures column took the row's width. Rows now stack: radio and name on line one, figures under the name, the strip at full width below.
- Layout: the compare menu pushed the page sideways at 250% text. The select and its list now take the panel width.
- Details: the strip SVG caught clicks meant for the rows and the Play button. Strips and dots no longer take pointer events.
- Copy: the meter legend said "0 to 100 scale", a number no claim states. It now says "accuracy in percent (log-mel to PCEN)".
- Details: the masthead rule stopped at the text width. It now runs the full column.

## Signs checked and absent

No gradients, glows, gradient text, blobs or glass cards. One accent (teal) used for the log-mel dot, the selected row rule, the verdict word and the export button. Headings at weight 500 to 600, sentence case, no tracked uppercase labels. No emoji or sparkle icons. No hype words or exclamation marks. One chart (the meter strip), one or two marks per row. Motion is user-started, finite and off under reduced motion.

## Left as is

- Body text hyphenates at narrow widths (from the starter's `hyphens: auto`). It reads cleanly at 200% and 250%.
- The "Saved results loaded" status line stays visible after load, since hiding it after load triggered the narrow-column check and a layout shift.
- The floating toolbar and WYSIWYG editor from the /ui skill were not added: they write extra storage keys and add chrome a study page does not need.
