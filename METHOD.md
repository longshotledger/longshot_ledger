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
