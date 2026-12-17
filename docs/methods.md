# Data, estimands and reproducibility

## Source and data dictionary

The [BTAA student championship](https://btaa.org/technology/love-data-week/data-viz-student-championship) links the [official Box folder](https://uofi.app.box.com/s/vhbl9evt5aoqyiduq4pkgehm5on9cuaq). The accompanying Word dictionary identifies ESPN via SportsDataverse and wehoop. We used the release retrieved December 18, 2026, including all 18 current Big Ten schools. The league filter is a fixed set through time. The dataset contains NCAA women’s games, including games against opponents outside the team directory. We do not impose a two-Division-I-teams condition.

The dictionary describes field groups. Some names differ in the files. Actual names, types and null counts are in [fields.csv](../results/fields.csv). CSV and Parquet were checked separately for matching field names, row counts, distinct main identifiers and one numeric checksum per table. Those sums are home score for games and play-by-play, team score for team boxes, points for players and rankings, and team ID for teams. This checks gross agreement, without asserting cell-by-cell identity. [Format comparison](../results/parity_formats.csv) · [Source SHA-256 checksums](../inputs.json)

|Table|Grain and working key|Rows|Audit notes|
|---|---|---:|---|
|games|One scheduled game, game_id|114,705|2006–26, including cancellations, forfeits and nonpositive finals|
|play_by_play|Game and game_play_number|19,190,743|54,925 games. Event id is floating point. File order is unsafe|
|team_box|Game and team|120,032|60,016 games. 138 rows disagree with 2 × FGM + 3PM + FTM|
|game_box|Game, team and athlete|1,686,837|60,036 games. 46 missing athlete IDs, three excess composite-key rows and 489,195 missing minutes, including nonparticipants|
|teams|Team ID|362|Current reference list, including 18 Big Ten members|
|rankings|Poll, date, team|79|AP and Coaches snapshots dated April 6, 2026. Excluded from forecasts|

Only games, play_by_play and teams feed the published estimates and team filters. Player and team boxes informed the design screen. No outside game data, ratings, spreads or polls enter the models. Only the last two seasons have labeled substitution rows. Lineup and individual clutch interpretations would stretch the record.

## A five-minute landmark

We removed non-final statuses, ties and nonpositive scores, retaining 114,588 results for sequential ratings. A season is named for the year it ends. Calendar dates are the supplied game_date. Coverage increased from 1,542 play-by-play games in 2019 to 4,947 in 2020. To limit coverage shifts, the analysis starts in the season ending 2020.

1. Start with 38,147 eligible final results in 2020–26. Use one observation per game. Require matching team IDs. Sort events within each game by game_play_number. Parse the two string clock components as integers.
2. Use the last recorded third-quarter score as the quarter boundary. Require at least 25 third-quarter events, reaching the last 45 seconds. In the fourth, require at least 12 records through 5:00, one in the opening 45 seconds and one between 5:45 and 5:00. These data-quality cutoffs are analyst choices. Carry forward the last score, including actions stamped exactly 5:00. Missing scores are never filled from future events.
3. Within this segment reject out-of-order or invalid clocks, missing scores, falls in either team’s cumulative score, simultaneous increases and jumps above three per side between records. Score corrections and legitimate combined events can therefore remove games. A second implementation using only events through the landmark independently recovers the same IDs and margins for all modeled games. Later scores serve as outcomes and validation only.
4. Of 32,735 reconstructed games, retain 15,104 with absolute margin ≤10 including 804 ties. The descriptive lead explorer excludes ties. Among 15,672 prefix-eligible games in 2024–26 with parseable quarter totals, 24 had discrepant third-quarter scores. We kept a consistent primary rule across years. The stricter sensitivity check also requires later feed quality and agreement with the official final. [flow.csv](../results/flow.csv) is a separate full-feed diagnostic. The primary inclusion counts are in [selection.csv](../results/selection.csv) and [cohort.csv](../results/cohort.csv).
5. Missingness is selective. In 2026, 19.4% of retained games versus 17.5% of rejected games finished within five. In the 2021 season the schedule is shorter. This analysis does not represent all college basketball games or a full live data service.

## Ratings and forecast

Begin teams at zero before their first observed game. Each season, shrink every rating toward zero by retaining 70%. Using the pregame home and away ratings, set

    q = 1 / (1 + 10^(-(R_home − R_away + 65 V)/400))
    R_home ← R_home + 24 (Y − q)
    R_away ← R_away − 24 (Y − q)

V is one for a non-neutral home game and zero at a neutral site. Y is one for a listed-home win including overtime. Within each date, all games see the prior date’s ratings. All updates are applied together. Ratings continue to evolve during evaluation. The current game cannot enter its own rating. K, retention and home bonus are fixed modeling choices, independent of the test outcomes.

At 5:00, let M be the home margin, E the pregame Elo gap divided by 100 without the home bonus, and D = M − M_at_the_end_of_Q3. Net movement includes both teams’ scoring and ignores the order of baskets. This is a fixed-length comparison. The model never searches for the most favorable run.

    logit(p) = b1 M + b2 V + b3 E + b4 D
    Δ(m,v,e,d) = 100 × [p(m,v,e,d) − p(m,v,−e,−d)]

The interactive contrast Δ is expressed in percentage points. It evaluates two matchups, holding the game clock, current margin and venue fixed. Equal current margins do not guarantee equal possession, pace or personnel. With no intercept, reversing the team view negates the log odds. This also enforces 50% for completely balanced neutral cases. Estimate all nested specifications separately by minimizing summed logistic loss plus 0.005 times the squared coefficient norm. The primary slopes are 0.334995, 0.220767, 0.383240 and 0.001050. A symmetric linear logit imposes an S-shaped probability response. A richer alternative allows magnitude and movement interactions. [Coefficients and losses](../results/metrics.json)

## Validation and limits

Seasons ending 2020–23 supply 8,090 fitting games. The 2,504 games in 2024 form a validation slice. The specification was set before comparing outcome models, without tuning on either validation or test results. The final two seasons supply 4,510 held-out games. The validation slice is reported separately and excluded from fitting. Dataset coverage, dates and quality were inspected across all seasons in advance. This retrospective split is not prospective registration.

Primary loss is mean (Y − p)². We also report negative mean Y log p + (1−Y) log(1−p), with the negative sign applied to the whole expression, and reliability by ten equal-width probability bands. Brier improvement is old loss minus new loss on the same test games. We resample Monday–Sunday calendar weeks with replacement 5,000 times for percentile intervals conditional on the fitted models. Training-week resampling with 1,000 refits gives pointwise simulator ranges and paired differences. Resampling preserves within-week correlation. It holds the historical ratings fixed and cannot remove all dependence among games involving the same teams.

Post-analysis checks also independently resample train and test weeks together, retaining the full time split. Their 95% gain ranges are [0.002393, 0.005906] for ratings and [−0.000168, 0.000093] for movement. Excluding events stamped 5:00 changes 397 original margins. On the original cohort re-filtered to ≤10, this alternative retains 4,507 test games with a movement gain near 0.000001. It does not bring in previously excluded games. See [stress checks](../results/stress.json).

All 12 alternative specifications in [sensitivity.csv](../results/sensitivity.csv) yield movement intervals containing zero. They cover score bands, a two-minute window, nonlinear terms, excluding 2021, stricter late-feed checks, conference games, site, season timing, current Big Ten participation and rating parameters. These exploratory checks are correlated. A near-zero average change cannot establish zero effect for every team or situation. An especially narrow conditional error interval partly reflects how close the two frozen forecasts already are.

The evidence is predictive. Score paths are selected, and conditioning on the current margin can associate prior strength with scoring changes. The study cannot identify a psychological mechanism or an effect of interventions. It does not model possession, foul trouble, bonus status, lineups, or exact timeouts. Repeated matchups, schedule selection, roster changes and misclassified venues remain risks. Small team samples show counts only below five, with Wilson intervals otherwise. Team summaries are unadjusted.

## Research context

- [Maddox, Sides & Harvill, Bayesian estimation of in-game home team win probability for college basketball](https://arxiv.org/abs/2204.11777). Their combination of current score state and pregame information motivates separate baselines. Here time is fixed and the probability model is logistic.
- [SportsDataverse, Women’s college basketball win probability model](https://wehoop.sportsdataverse.org/articles/womens-college-basketball-win-probability-model.html). The possession-aware approach motivates a limitation of this simpler landmark study. Its model outputs are not inputs here.
- [A causal approach for detecting team-level momentum in NBA games](https://doi.org/10.3233/JSA-220592). The study compares interruptions to scoring runs. We instead ask whether a net change predicts a later outcome, without treating timeouts as an experiment.
- [Scoring dynamics across professional team sports](https://doi.org/10.1140/epjds29). Next-event predictability and eventual game victory are different targets. A weak signal for one target cannot settle the other.
