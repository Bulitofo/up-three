# Verification record

Checked December 18, 2026. Browser tests only exercise the visualization.

## Analysis

- Verified SHA-256 for 13 original files and compared schema names, counts, identifier cardinality and numeric totals between the six parallel CSV and Parquet releases.
- Rebuilt the entire analytical pipeline with the CSV checks enabled. All 30 result files and the display payload matched their earlier SHA-256 digests on this machine.
- Recovered the 15,104 game IDs and the main margins from the event prefix alone. Recomputed the additional scoring and control inputs after deleting later events from a temporary copy. Tested score symmetry, chronological separation and the effect of reversing later outcomes on earlier Elo history.
- Checked replay scores at 6:00 and 5:00, row and column totals of every flow matrix for both samples, reversal counts, intervals, control diagnostics, neighborhood counts, all-season team totals, and the equality between the zero-bonus fit and the original strength model.

## Browser checks

The suite ran in Chrome, Playwright WebKit and Playwright Firefox locally. Both public hostnames were tested separately in fresh Chrome contexts. All five widths passed for each run, at 320, 390, 768, 1024 and 1440 CSS pixels. Narrow screens used touch emulation. Firefox used viewport sizing and touch without mobile emulation.

The checks cover both replay windows, start and pause, all three answers, all four shorter lookbacks, keyboard ribbon selection, a matrix cell, sample switches, three presets, probability and point intervals, scenario sliders, venue, all six fixed weights, the validation panels and all 160 team-season choices at 390 pixels. There was no horizontal page overflow, uncaught page error or failed resource response in those runs.

Axe-core 4.14.1 found no violations in the tested expanded Chrome states. Automated results cannot establish full accessibility. Playwright WebKit is a browser engine test. Physical devices, screen-reader sessions and independent human judging remain open.

## First-visit simulation

The short story opens from the header and stops for a reader-controlled change of window. The third scene draws exactly 1,575 dots, including 316 orange marks. The last scene compares 551 wins in 774 games with 467 in 652. Its recall question distinguishes a change in scoring direction from a change of leader. Both answers have explanatory feedback. No response leaves the page.

[First-visit test](../tests/first_visit.py) opens a fresh Chrome context at each size. It checks that all four scenes fit without scrolling inside the reading panel and that the quiz works. The test covers 320 × 568, 360 × 740, 375 × 667, 390 × 844, 430 × 932, 768 × 1024, 1024 × 768 and 1440 × 900. The suite also tests the nine large touch targets, alternate ribbon view, mobile navigation, plus and minus buttons, Escape and the chart controls.

The correct-answer path includes 106 space-separated words in headings, prose, forward buttons, question, options and feedback. At an assumed 120 words per minute, this takes 53 seconds. Allowing five seconds per graphic for labels and numbers, plus two seconds per tap for five taps through the answer, gives 83 seconds. At 100 words per minute the same assumptions give approximately 94 seconds. These are planning assumptions, not timed human sessions. Readers may take longer. There is no countdown.

To test recall with a new reader, show the story once. After hiding it, ask what changed, how often and which group held the lead more reliably. A strong answer identifies the window, the reversal in about one game in five, and the similar win rates. Ask separately why this does not establish a causal effect. Independent reader testing remains open.
