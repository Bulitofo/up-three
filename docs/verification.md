# Verification record

Checked December 18, 2026. No competition entry was submitted.

## Analysis

- Verified SHA-256 for 13 original files and compared schema names, counts, identifier cardinality and numeric totals between the six parallel CSV and Parquet releases.
- Rebuilt the entire analytical pipeline with the CSV checks enabled. All 30 result files and the display payload matched their earlier SHA-256 digests on this machine.
- Recovered the 15,104 game IDs and the main margins from the event prefix alone. Recomputed the additional scoring and control inputs after deleting later events from a temporary copy. Tested score symmetry, chronological separation and the effect of reversing later outcomes on earlier Elo history.
- Checked replay scores at 6:00 and 5:00, row and column totals of every flow matrix for both samples, reversal counts, intervals, control diagnostics, neighborhood counts, all-season team totals, and the equality between the zero-bonus fit and the original strength model.

## Browser checks

The suite ran in Chrome, Playwright WebKit and Playwright Firefox locally. Both public hostnames were tested separately in fresh Chrome contexts. All five widths passed for each run, at 320, 390, 768, 1024 and 1440 CSS pixels. Narrow screens used touch emulation. Firefox used viewport sizing and touch without mobile emulation.

The checks cover both replay windows, start and pause, all three answers, all four shorter lookbacks, keyboard ribbon selection, a matrix cell, sample switches, three presets, probability and point intervals, scenario sliders, venue, all six fixed weights, the validation panels and all 160 team-season choices at 390 pixels. There was no horizontal page overflow, uncaught page error or failed resource response in those runs.

Axe-core 4.14.1 found no violations in the tested expanded Chrome states. Automated results cannot establish full accessibility. Playwright WebKit is a browser engine test. Physical devices, screen-reader sessions and independent human judging remain open.
