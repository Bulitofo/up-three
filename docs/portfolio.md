# Portfolio copy

## Personal website

**Up Three · A five-minute test of basketball momentum**

Two home teams lead 60–57. One has erased a deficit, the other has let a nine-point lead slip. Would you give them the same odds? This interactive study uses seven seasons of NCAA women’s basketball to separate the information in the score from the path to it. Replay both games, regroup 1,575 three-point leads and test your own matchups with uncertainty intervals.

[Explore the story](https://upthree.shenshaojun.com/) · [See the analysis](https://github.com/Bulitofo/up-three)

Python, DuckDB, NumPy, logistic regression, Elo, block bootstrap, JavaScript and SVG. Created with OpenAI Codex assistance.

## LinkedIn

What would you rather have with five minutes left in a basketball game, a three-point lead after a comeback or a three-point lead that used to be nine?

I explored that question in *Up Three*, an interactive story about NCAA women’s basketball. In 316 of 1,575 games, switching from a five-minute lookback to a one-minute lookback reversed the direction of the scoring trend. Both readings end with the same team leading by three.

The tougher test was predicting games from two later seasons. Across 4,510 games within ten points, pregame ratings improved forecasts beyond margin and venue. Five minutes of net scoring added very little. In the smaller three-point subset, there was more uncertainty about both signals.

Would you trade a point for a rally? My model valued a six-point rise versus a six-point fall at just 0.04 points of lead at equal strength, with a 95% interval from −0.36 to +0.46. The simulator lets you test your own guess on later games.

https://upthree.shenshaojun.com/

Built with the BTAA women’s basketball dataset and OpenAI Codex assistance for research, analysis, writing, design and development.

## Résumé

**Up Three | Sports analytics and interactive visualization | Python, DuckDB, JavaScript**

- Audited 19.2 million play-by-play events and reconstructed 15,104 close fourth-quarter game states using time-ordered score checks and pregame Elo ratings.
- Compared nested logistic models on 4,510 held-out games. Adding Elo reduced Brier error by 2.8% relative to a margin-and-venue baseline.
- Designed an interactive flow diagram tracing 1,575 leads and a simulator that translates log odds into points of lead with paired bootstrap intervals.

**Short version** · Developed an AI-assisted NCAA women’s basketball study using 19.2M events, chronological validation and an interactive simulator to test whether recent scoring improves win forecasts.
