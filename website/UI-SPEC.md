# UI spec: urban sound salience study

## Audience and job

Readers in machine listening (the paper's lab, students, reviewers) who want to know, in one screen, what the 2014 UrbanSound8K paper measured, what this study changed, and whether it helped. The page's single job: let a reader pick one measured condition, see the log and PCEN accuracy for it with its denominator and interval, compare it with a second condition, and export that comparison as a checked file.

## Research object and visual direction

The object is a field recording of a city street, cut into 4 s slices and tagged by an annotator as foreground or background. The world is a sound recordist's log sheet and the level meter on a portable recorder: a ruled sheet, pencil-grey type, one coloured needle. The page reads like a log sheet: a column of conditions on ruled rows, each row a meter strip from 0 to 100 with two marks on it.

- Character: exact, quiet, outdoors.
- Neutrals tinted slightly green-grey, like recorder casing and weatherproof paper.
- One accent, a deep teal (#1e717a), used only for the log-mel (paper front end) mark and the selected row. The PCEN mark is a hollow dark-grey ring, so the two arms differ by shape as well as colour.

## Type pairing

Gill Sans (system, fallback Seravek, Avenir Next, sans-serif) for headings and labels at weight 500 and 600. Charter (system, fallback Iowan Old Style, Georgia, serif) for body text. Menlo for figures in the meter and the evidence list, with tabular numerals. No web fonts are loaded, which keeps the Lighthouse budget.

Scale (rem, 1.25 ratio): 0.8125, 0.875, 1, 1.25, 1.5625, 2. Headings at 500 to 600, never 800.

## Palette with contrast

Declared in palette.json and checked by `prt contrast`. Light: text #22292a on paper #f3f4f1, muted text #4c5656, accent #1e717a (text-safe on paper), rules #7d8987 as UI lines. Dark: text #e3e8e6 on #151b1c, muted #a8b3b1, accent #72c3cb, rules #6c7978. Every text pair is at least 4.5:1 and every line pair at least 3:1.

## Spacing

4 px base; steps 8, 16, 24, 32, 48. Sections 48 apart, rows in the meter 8 apart with 44 px minimum height so each row is a touch target.

## Layout archetype

Field log sheet split. First screen: left column holds the question (h1), the primary finding with its denominator and the control result; right column holds the application (condition picker drawn as the meter chart, evidence list, compare select, export). Below: the paper half (what it set out to do, method in plain terms, what we reproduced and how close), then our half (extension and result, cohort, checks, what is not run), then disclosures for methods and limits, evidence, sources and licenses. At narrow widths and at 200% and 250% text the two columns stack and the meter rows keep full width.

## Signature visualisation

The paired level-meter strip. Five measured conditions (SVM background, SVM foreground, random forest background, SVM mean fold, random forest mean fold), each a horizontal 0 to 100 strip with a filled teal dot for log-mel and a hollow ring for PCEN, joined by a grey bar whose length is the loss. Rows are radio buttons; the chosen row carries a teal left rule. This is the one measured chart on the page, and it is the application's picker at the same time.

## Control states

Radio rows: default, hover (surface step), focus (3 px outline in text colour), checked (teal rule and bold label). Buttons: default, hover, focus, active (1 px press), disabled during playback for the export. Select: native, 44 px tall. Loading: status line with aria-busy. Error: one sentence on what failed, and a Retry button.

## Motion

One optional, user-started walk through the five conditions (1.2 s per row, 5 steps, then it stops), with Pause. It pauses when the tab is hidden. Under reduced motion the Play control is hidden and the page shows every row at once, which is the static path. No load animation, no hover scale.

## Copy tone

Plain and specific: what was run, on how many slices, with which interval. Labels in sentence case, no trailing periods on buttons, no exclamation marks. Every number on the page comes from claims.json, rendered from the claim text or from the projected case values that the build checks against the claim's display values.

## References and the decision each informed

1. Salamon, Jacoby, Bello 2014, Figure 4 (accuracy by salience per classifier): decided the row grouping by salience and model, and the 0 to 100 accuracy axis.
2. A portable field recorder's peak meter: decided the horizontal strip per row and the single coloured needle.
3. Unslop signs list by Damir Sokolovsky (CC BY 4.0): decided no gradients, no glows, no uppercase tracked labels, one accent used in two places.
4. Cleveland and McGill style dot plots for paired values: decided dots and a joining bar instead of paired bars, so the loss reads as a length.
