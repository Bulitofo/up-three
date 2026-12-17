# Verification record

Checked December 18, 2026. No competition entry was submitted through these tests.

## Analysis

- Verified SHA-256 for 13 original files and compared schema names, counts, identifier cardinality and numeric totals between the six parallel CSV and Parquet releases.
- Rebuilt the entire analytical pipeline. The 23 files under results and the data.js display payload matched their previous SHA-256 digests on this machine.
- Recovered the same 15,104 game IDs and both margins using the event prefix alone. Tested score symmetry and chronological separation. Reversing later outcomes leaves the earlier rating history unchanged.
- Verified opening scores, text anchors, rate denominators, loss calculations, 18 member schools and sum consistency across seasons.

## Web

The local version, the public Sites URL and the custom domain were exercised with Playwright in fresh Chrome contexts at 320, 390, 768, 1024 and 1440 CSS pixels. Narrow screens used touch emulation. The test covers the clock slider, start and pause, game reveal, regrouping, exact-three holdout, three scenario presets, model sliders, venue, calibration disclosure, methods, team and season selectors. The 390-pixel run iterated all 160 combinations. No horizontal overflow, uncaught page errors or failed resource responses were observed in these checks.

Axe-core 4.14.1 found no violations in the tested expanded states. Automated results cannot establish full accessibility. Physical phone testing, screen-reader sessions, cross-browser verification and independent human judging remain open.
