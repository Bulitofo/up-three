# Up Three
## Does the path to a lead matter?

**Shaojun Shen · MS in Business Analytics · Gies College of Business, University of Illinois Urbana-Champaign**

### Abstract

At 5:00 in the fourth quarter, does a team that erased a deficit have a better chance of winning than a team whose lead just shrank? Across seven seasons of NCAA women’s basketball, 1,575 games had a three-point leader at that instant. The leaders that gained at least two points of margin in the previous five minutes won 70.9% of the time. Those that lost at least two won 71.2%. To test how much the path added, we used logistic regression on a wider sample of 15,104 games within ten points, including ties. In 4,510 games from two later seasons, adding pregame Elo to margin and venue reduced Brier error by 0.004132. Adding net movement reduced it by 0.000001. Estimated gains for both features were uncertain in the 490-game exact-three subset. These results concern a five-minute scoring summary. They leave open whether specific possessions or uninterrupted runs carry information.

### A pair of identical scoreboards

On January 31, 2021, Virginia Tech trailed North Carolina 49–52 after three quarters. On December 29, 2024, Maryland led Michigan State 57–48 at the same point. After five minutes of the fourth, each home team led 60–57. Both ultimately won, 73–69 and 72–66. We chose these examples for their shared score, venue, similar pregame gaps and opposite six-point movements. The story lets a reader replay the staircase in each game. It tests the intuition on the full sample separately.

### The descriptive comparison

Each row below uses the eventual winner, including overtime. All rates refer to the team ahead by exactly three at 5:00. A game enters once per grouping. Wilson intervals capture binomial uncertainty and assume independent games.

|Group at 5:00|Wins / games|Win rate|95% interval|
|---|---:|---:|---:|
|Gained at least 2 points of margin|462 / 652|70.9%|67.3–74.2%|
|Moved by at most 1 either way|296 / 405|73.1%|68.6–77.2%|
|Lost at least 2 points of margin|369 / 518|71.2%|67.2–75.0%|
|Rated at least 50 Elo points above opponent|481 / 602|79.9%|76.5–82.9%|
|Absolute rating gap under 50|365 / 512|71.3%|67.2–75.0%|
|Rated at least 50 below opponent|281 / 461|61.0%|56.4–65.3%|

In the final two seasons alone, the rising group went 149/207 (72.0%) and the falling group 104/155 (67.1%). These smaller samples are noisy and differ in venue and pregame strength. We use paired predictive comparisons below instead of interpreting overlapping intervals as a test.

### What the simulator estimates

A reader can compare two hypothetical games at a common margin and venue. For the two leading teams, the pregame Elo differences and the changes in margin are set to equal magnitudes with opposite signs. This gives an interpretable probability contrast in percentage points.

|Controlled contrast at +3, neutral court|A|B|A minus B|Paired 95% range|
|---|---:|---:|---:|---:|
|Even teams, rallied from −3 vs slipped from +9|73.33%|73.08%|+0.25 pp|−2.35 to +3.02 pp|
|No change in margin, Elo +100 vs −100|80.03%|65.06%|+14.97 pp|+12.89 to +17.06 pp|

The second contrast spans a 200-point difference between two matchups. The first spans 12 points of movement. Their magnitudes depend on those choices. Model-based ranges reflect estimation uncertainty under a common slope across margins. A narrow fitted contrast is compatible with imprecise empirical results at exactly three. The opening games were played at home, so the neutral examples do not reconstruct their precise probabilities.

### The forward test

The target is the final result for the listed home team. Rates and forecasts name different sides where the leader is away. Brier and log losses are unchanged by reversing both the prediction and target. Lower loss is better.

|Inputs|Brier score|Log loss|Brier reduction vs prior row|95% paired week interval|
|---|---:|---:|---:|---:|
|Margin and venue|0.147826|0.454813|—|—|
|Add Elo gap|0.143694|0.443777|0.004132|0.002473 to 0.005877|
|Add five-minute movement|0.143693|0.443775|0.000001|−0.000018 to 0.000022|

The unrounded relative error reduction from Elo was 2.80%. Net movement gave a small positive gain in 2025 and a small negative gain in 2026. In the 490 three-point test games, Elo’s estimated gain was 0.002605 (−0.002879 to 0.008574). Movement’s was 0.000049 (−0.000021 to 0.000119). Both intervals include zero. Ratings helped across the broader close-game sample.

**Calibration matters.** Mean predicted home win probability was 56.0%, compared with 55.0% observed. The 50–60% band was less reliable, averaging 54.9% predicted and 48.3% observed across 259 games. A forecast just above half should be treated cautiously.

### How to use this result

For a broadcast, show the score, time and relative quality of the teams before calling a shrinking lead a collapse. For a coach, the study does not estimate the effects of a timeout, substitution or shot selection. A possession-aware replication could separate shooting sequences from a net point change.

[Methods and references](methods.md) · [Tables and checks](../results/) · [Interactive version](https://upthree.shenshaojun.com/)
