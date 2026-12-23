# Method and pre-registered hypothesis

Recorded 2026-12-19, before any longshot pick in this ledger had been graded. Later changes are added as dated amendments below. The original text is never edited.

## Evidence already seen
- 2026-12-19, CHI @ BUF: the sim priced several backup anytime-TD scorers above their posted 20-1 to 30-1 odds. Examples were a CHI RB2 at 6.4% against 4.4% implied, and a CHI WR at 5.1% against 3.6% implied. Those prices motivated this ledger.
- Earlier internal work on the owner's other prop strategies left long-shot TDs out of ROI analysis because their variance swamps everything else. Before this ledger, no one had tracked the sim's longshot TD edges as a strategy of their own.

## Selection rule (v1)
- Anytime TD: for each game, take the sim's probability. Keep players whose best posted price from DraftKings or FanDuel is +1000 or longer and whose model EV is above 0. Take the top 2 by EV.
- Extra picks, such as alt spreads or overs, are allowed only with a posted price and a model probability. Each is tagged `rule: manual`, so the rule picks and the hand picks can be scored separately.
- Every pick is 1 unit at the posted price.

## Owner hypothesis
The owner has not stated a hypothesis beyond wanting to track "the sims and overall longshot strategy". None is invented here.

## Analyst hypothesis (Claude)
- **Prediction:** the rule picks lose money but lose less than the book's margin. Expected ROI on flat 1u is between -15% and +10%. A positive ROI over 100 or more picks would be a surprise.
- **Mechanism:** the sim's player TD shares come from play-by-play usage, and books may underprice deep backups who see goal-line work. But the sim's tails are its weakest part. Its edges on 4-6% events sit inside the model's own calibration error.
- **Strongest alternative (null):** the apparent edges are sim miscalibration in the tails. The hit rate will then fall below what the model expected.

## Evaluation
- **Primary metric:** hits against the model's expected hits, a calibration check on picks logged before kickoff. ROI on flat 1u comes second.
- **Uncertainty:** a binomial interval on the hit count, plus a bootstrap interval on ROI with picks resampled by game. At about 5% per pick, 100 picks give roughly 5 expected hits. ROI will be noise for a long time, so no claim of edge comes before about 300 picks.
- **What changes the view:** after 200 or more picks, actual hits at or below 70% of expected hits would point to tail miscalibration, and the rule would be dropped. Actual hits at or above expected, together with a positive closing-line move, would support the edge.
- **Tuning:** each change to the rule becomes a new version (v2, ...), recorded here before it goes live. Results stay split by version, and only picks logged after a rule was recorded count for that rule.

## Amendment 2026-12-21: strategy review before any public posting
The prediction below was written at 10:23 CT on 2026-12-21, before any result was looked at. The results were added at 10:27 CT. This public copy was edited the same day to remove internal file paths and study names. No number, prediction or conclusion was changed.

**Question:** before posting publicly, which kinds of longshot actually win? No hypothesis about which kind wins was stated in advance.

**Evidence already seen:**
- In an earlier backtest, long alternate spreads lost on this sim, with far fewer winners than the sim expected. The sim leans toward the underdog and its game margins run too wide.
- The sim's moneyline value picks were almost all underdogs, and they lost.
- In earlier weeks, long-shot TDs at +500 or longer made most of the units in a props backtest: 339 bets, 25 hits. Hits against expected were not computed.
- This ledger's first 7 graded picks (3-3 plus a void) are too few to mean anything.

**Data:** every sim run published before kickoff in 2026 W5-W15, with the prices quoted at that time.
- For each game, use the last run published before kickoff.
- Take the best DraftKings or FanDuel price per player and market.
- Grade from official box scores. A player with no snaps is a void, as a sportsbook would grade it.
- Only main lines and anytime TDs have stored prices, so alternate lines are out of scope here.

**Groups, fixed in advance:**
- ATD yes by best-price bucket: +300-499, +500-999, +1000-1999, +2000 and longer. Each bucket is shown two ways: every player, and EV > 0 only.
- A replay of rule v1: top 2 per game at +1000 or longer with EV > 0.
- Plus-money main-line props at +120 or longer with EV > 0.

**Primary metric:** hits against sim-expected hits, with a Poisson-binomial interval.
**Secondary:**
- ROI for 1u flat at the best posted price, with a bootstrap interval that resamples by game.
- The book-implied baseline, for comparison.
- Results per week.

**Prediction (Claude):**
- ATD at +1000 or longer: hits come in at 0.75-0.9 of expected (tails overstated), and ROI is negative with or without EV > 0.
- ATD +500-999: closer to calibrated, ROI between -15% and +5%.
- EV > 0 selection adds little: high claimed EV mostly marks sim error.

**Null / alternative:** the sim is calibrated in the tails (hits/expected near 1). EV > 0 picks then beat the book-implied baseline, and the +1000 rule shows positive ROI.

**What changes the view:** hits/expected of 0.95 or more, with an interval that excludes 0.8, in a +1000 bucket of 200 or more picks. Anything else means no public claim of edge for that group.

## Result 2026-12-21: strategy review
The sample is 130 games, W5-W15; W13 is missing. 442 players with no snaps were voided.

**Results:**
- **Calibration:** the sim's ATD probabilities are right on average. In every probability band, actual hit rates sit within about 2 points of the sim.
- **Disagreements with the book:** this is where the sim fails.
  - When the sim says a price is good (EV > 0), hits run 0.70-0.84 of sim-expected, and 0.41 at +2000 and longer.
  - When the sim says a price is bad, hits run 1.33 of expected.
  - Where the two disagree, the book is the better forecast.
- **Rule v1 replay:** 233 picks, 12 hits against 17.2 sim-expected and 10.5 book-implied, +1.0u. The ROI 90% interval runs from -45% to +54%. This is noise, not edge.
- **By bucket:**
  - +1000-1999 with EV > 0: +16% ROI on 217 picks, with an interval of -29% to +66%.
  - +2000 and longer: -35%.
  - +500-999 with EV > 0: -11%.
- **Plus-money main-line props with EV > 0:** -12% ROI, with an interval of -21% to -2%.

**Against the predictions:**
- The tails are overstated, as predicted. Selecting on EV did worse than predicted: it is adverse, not just neutral.
- No group meets the bar for an edge claim.

**What this means for the ledger:** sim longshots are tracked here as an open experiment, not sold as a proven edge. Any rule v2, such as shrinking the sim toward the no-vig book price before picking, is a new hypothesis. It is recorded here before it goes live and judged only on picks logged after that.

## Amendment 2026-12-21: NHL anytime goal scorer, rule nhl-v1 (recorded before any NHL pick)
**Decision:** agreed with the owner on 2026-12-21 after a review of earlier NHL goal-scorer studies. Those studies were all in-sample or post-hoc, so everything from here is forward-only.

**Evidence already seen:**
- The goal-scorer model is calibrated. Actual/expected goals is 1.01 over about 10.6k player-games.
- Books' no-vig prices overstate the chances of low-probability scorers. Below a 10% chance, players scored about 0.73 times what the books implied.
- A season replay at the best book price, using models trained on the same games (so optimistic), returned:
  - +150 to +300: -2%
  - +300 to +500: +8%
  - +500 and longer: +18%
- Stars lost or were flat in every study.
- The model beat the closing line by about 1.3-2 points, but that did not turn into profit at every venue. Edge thresholds and timing gave inconsistent results across studies.

**Rule nhl-v1**
- **When:** one snapshot about 60 minutes before puck drop.
- **Who qualifies:** players the model expects to dress, who are not flagged as stars, and who are quoted by at least 3 books.
- **Price:** the best fresh posted price (quoted within 15 minutes) for "to score a goal" among the whitelisted books captured: DraftKings, FanDuel, BetMGM, Caesars and Pinnacle. It must be +300 or longer.
- **Edge:** the model's probability must exceed the price's implied probability by at least 1 point.
- **Picks:** the top 3 per game by edge. Each is 1 unit at that book's price.
- **Ledger:** the `longshots` tier. Picks are hidden; about 65% are drawn public one hour after puck drop.
- **Grading:**
  - From the official NHL box score.
  - A player not in the box score, or with no time on ice, is void.
  - A player who played and did not score is a loss.

**Prediction (Claude):** ROI between -10% and +10%, and hits at about 0.95 of the model's expected hits. A typical pick is a 15-25% chance at +300 to +600.

**Null:** hits fall below 0.85 of expected, in which case the sim's longshot edge is an artifact.

**What changes the view:**
- Nothing is claimed before about 400 graded picks, roughly 50-70 hits.
- After that, the rule is dropped if hits are at or below 0.85 of expected.
- An edge is claimed only if ROI is above 0 with a game-clustered 90% interval that excludes 0.
- Any change to the rule becomes nhl-v2, recorded here first.

## Amendment 2026-12-21: stake sizes (recorded after the Week 15 Monday picks were logged)
- Picks logged before this note stay at 1 unit, as they were recorded. That includes the five Week 15 Monday NE@KC picks.
- From now on, stake follows the kind of bet. Prices of +1000 or longer get 0.5 units, in any market. Spreads get 1.5 units. Everything else gets 1 unit, including moneylines and plus-money props.
- ROI is units won over units risked. Hit rates and hits against model-expected hits are unchanged and do not depend on stake.
- The stake is written into each pick when it is logged and is never edited afterwards.

## Amendment 2026-12-22: stake sizes by kind of bet
For picks logged from now on, the first match applies:
- Anytime TDs at any odds: 0.5 units. Anything else at +1000 or longer: 0.5 units.
- Spreads and moneyline favorites: 1.5 units.
- Everything else, including moneyline underdogs and props: 1 unit.

Picks logged before this note keep the stake they were logged with.
