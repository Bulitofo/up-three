# Up Three
## Does the path to a lead matter?

**Shaojun Shen · MS in Business Analytics · Gies College of Business, University of Illinois Urbana-Champaign**

### Abstract

Would a comeback make you more confident in a three-point lead with five minutes left? We reconstructed the score at that instant in seven seasons of NCAA women’s basketball. In 316 of 1,575 three-point games, the direction of recent scoring reversed when the window narrowed from five minutes to one. The fitted model valued a six-point rise versus a six-point fall at 0.04 equivalent points of lead (95% interval −0.36 to +0.46) at equal strength. In 4,510 later games within ten points, adding pregame Elo to margin and venue cut Brier error by 2.80%. Five-minute net change cut it by less than 0.01% more. Neither gain was clear in the 490 games with a three-point lead. Exploratory checks with unanswered points and inferred possession also left uncertainty. We test prediction, without identifying a causal effect of momentum.

### A pair of identical scoreboards

On January 31, 2021, Virginia Tech trailed North Carolina 49–52 after three quarters. On December 29, 2024, Maryland led Michigan State 57–48 at the same point. After five minutes of the fourth, each home team led 60–57. Both ultimately won, 73–69 and 72–66. We chose these examples for their shared score, venue, similar pregame gaps and opposite six-point movements. The story lets a reader replay the staircase in each game. It tests the intuition on the full sample separately.

At 6:00 the home scores were 60–54 and 57–57. From then to 5:00 the leaders moved −3 and +3, reversing their longer changes of +6 and −6. The games illustrate the question and do not form a matched causal experiment.

### The same 1,575 games through two windows

Each cell counts games. Both windows end at 5:00. We always use the perspective of the team ahead then. Even means no net change in that team’s margin.

|Five minutes / one minute|Gain|Even|Loss|Total|
|---|---:|---:|---:|---:|
|Gain|388|209|**177**|774|
|Even|62|34|53|149|
|Loss|**139**|185|328|652|
|Total|589|428|558|1,575|

These leaders won 118 of 177 games in the upper right and 97 of 139 in the lower left. Of the other 1,259 games, 543 had at least one flat window and 716 had matching nonzero directions. The reversal count was 93 of 490 (19.0%) in the two test seasons. [Annual counts](../results/reversals.csv) · [All windows](../results/windows.json)

### The descriptive comparison

Each row below uses the eventual winner, including overtime. All rates refer to the team ahead by exactly three at 5:00. A game enters once per grouping. Wilson intervals capture binomial uncertainty and assume independent games.

|Group at 5:00|Wins / games|Win rate|95% interval|
|---|---:|---:|---:|
|Gained ground over five minutes|551 / 774|71.2%|67.9–74.3%|
|No change|109 / 149|73.2%|65.6–79.6%|
|Lost ground|467 / 652|71.6%|68.0–74.9%|
|Rated at least 50 Elo points above opponent|481 / 602|79.9%|76.5–82.9%|
|Absolute rating gap under 50|365 / 512|71.3%|67.2–75.0%|
|Rated at least 50 below opponent|281 / 461|61.0%|56.4–65.3%|

In the final two seasons alone, the rising group went 177/248 (71.4%) and the falling group 131/193 (67.9%). The original [two-point cutoff](../results/three.csv) gives 70.9% vs. 71.2% across all seven seasons. We use any nonzero movement in this version so that the groups match the flow diagram. These smaller samples are noisy and differ in venue and pregame strength. We use paired predictive comparisons below instead of interpreting overlapping intervals as a test.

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

The relative error reduction from Elo was 2.80%. Net movement gave a small positive gain in 2025 and a small negative gain in 2026. In the 490 three-point test games, Elo’s estimated gain was 0.002605 (−0.002879 to 0.008574). Movement’s was 0.000049 (−0.000021 to 0.000119). Both intervals include zero. Ratings helped across the broader close-game sample.

**Calibration matters.** Mean predicted home win probability was 56.0%, compared with 55.0% observed. The 50–60% band was less reliable, averaging 54.9% predicted and 48.3% observed across 259 games. A forecast just above half should be treated cautiously.

### Is a rally worth a point?

One scoreboard point changes fitted log odds by the margin coefficient. Divide the fitted difference between a +6 and a −6 swing by that coefficient. At equal ratings the contrast is **+0.04 points of lead**, with a 95% training-week interval of −0.36 to +0.46. With no swing, +100 versus −100 Elo is +2.29 points (1.96 to 2.63). That conversion relies on a common linear slope in log odds.

What if a forecaster insisted on a one-point bonus? Refit using adjusted margin M + D/12. The two three-point leads then enter as 3½ and 2½. Error rose by 0.19% across 4,510 games and fell by 0.40% in the nested 490. The corresponding intervals for **error reduction** were [−0.54%, +0.18%] and [−0.49%, +1.30%]. Neither established an improvement. [All six weights](../results/benchmark.json)

### Beyond net points

We revisited the original test years with new features. Across 4,510 games, the error reduction was −0.042% for unanswered points and +0.149% for inferred possession when each was added separately to margin, venue and ratings. Both intervals include zero. So did every estimate for net change over one to five minutes. In the smaller sample, adding inferred possession after both scoring measures gave a positive interval. Multiple unadjusted comparisons and reuse of seasons make this finding provisional. [Full checks](methods.md#exploratory-checks)

### How to use this result

For a broadcast, show the score, time and relative quality of the teams before calling a shrinking lead a collapse. For a coach, the study does not estimate the effects of a timeout, substitution or shot selection. A future season with verified possession and foul counts could test the most promising follow-up without reusing these outcomes.

[Methods and references](methods.md) · [Tables and checks](../results/) · [Interactive version](https://upthree.shenshaojun.com/)
