# Finding one question

Decision recorded before fitting the outcome models. Seasons use the year of the championship. The design screen uses 2020–23. Coverage and data-quality checks use all years. The five scores are editorial judgments out of 20 each, equally weighted. The last is fit to the four axes in the current BTAA-linked guide. These weights are internal.

|Candidate|Data|Novelty|Credibility|Visual potential|Guide fit|Total|
|---|---:|---:|---:|---:|---:|---:|
|The path to a late lead|18|19|18|20|20|95|
|Shooting efficiency vs extra attempts|19|15|17|18|17|86|
|The curve from strength to victory|20|11|18|16|16|81|
|Three-point styles in opposition|17|17|13|17|16|80|
|Changing competitive balance|18|13|14|17|16|78|
|Star scoring and shared creation|13|17|10|18|16|74|
|Rest and travel context|16|13|10|15|14|68|

### Evidence from the development seasons

- In 2,504 games with a lead of 1–3 at 5:00, 64.8% of leaders won. Among 2,377 leads of 4–6, 83.9% did. There were 814 exact three-point leads. The leading side could have opened the quarter anywhere from ten down to seventeen up. That variation supports a direct prediction test. See [clutch](../results/clutch.csv).
- Among games with unequal effective shooting percentages, the less efficient side won 28.2% when it took at least five extra field-goal attempts versus 10.1% otherwise. The arithmetic of final scores and game-end fouling limit interpretation. eFG% = (FGM + 0.5 × 3PM) / FGA. [Volume](../results/volume.csv)
- On non-neutral courts, win rates rose from 10.3% to 95.8% across five home-minus-away Elo bands. An informative baseline, familiar as a standalone story. [Strength](../results/strength.csv)
- Among teams with five prior game logs, crossing two indicators for at least 35% three-point attempt share in prior games produced home win residuals within 1.6 percentage points of zero across four cells. This does not rule out richer matchups. [Style](../results/style.csv)
- Games ending within five points ranged from 18.7% to 20.6% annually. Schedule composition, COVID disruptions and changing membership complicate comparisons. [Parity](../results/parity.csv)
- With reconciled individual totals, teams with a leading scorer at or below 20% averaged 15.5 assists versus 11.2 above 40%. Shared minutes cannot be established for most years. [Scoring share](../results/star.csv)
- For non-neutral hosts with both teams 1–10 days from their last recorded game, home wins were 63.5%, 58.0% and 59.6% for shorter, equal and longer gaps. Scheduling is selective. Site labels are imperfect travel proxies. [Rest](../results/rest.csv)

### Analysis decision

Test whether the change in margin from the third-quarter horn to 5:00 in the fourth improves a forecast beyond the current margin, venue and pregame Elo. Model one row per game within ten points, ties included. Compare margin + venue, then add strength, then net change. Use directional symmetry under team reversal. Primary measure is paired Brier improvement in 2025–26, with log loss, calibration and by-season checks. Train on 2020–23 and check 2024 separately. Freeze coefficients for the test. Estimate uncertainty by resampling calendar weeks. Stress-test the time window, score definition, nonlinearities, rating assumptions, and event quality. Keep the story even if there is no improvement. No causal claims or player ratings.
