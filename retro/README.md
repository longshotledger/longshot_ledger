# Retro: 2026 season to date (NOT part of the chain)

**Disclaimer.** These picks were **not** logged ahead of time in this ledger. They are a replay, built afterwards from sim runs that were saved before each kickoff, with the prices quoted at that time. The sim outputs and prices are real and were made before the games. The selection rule was written afterwards. Treat this as a description of what the rule would have done, not as a tracked record. Only `events.jsonl` is a tracked record.

## `2026_w05_w15_rule_v1_replay.csv`

- **Rule v1** (see `METHOD.md`): for each NFL game, take the sim's anytime-TD probabilities. Keep players whose best DraftKings or FanDuel price is +1000 or longer with positive model EV. Take the top 2.
- **Data:** the last sim run before kickoff, 2026 Weeks 5-15. Week 13 is missing.
- **Picks:** a pick is made before kickoff and then graded. A player who did not take a snap is voided, as a sportsbook would grade it.
  - This leaves 197 graded picks, with 12 hits and **+37.0 units** at 1u flat.
  - Voids are not in the file.
- **Noise:** this is a small number of hits at long odds. One more or one fewer +2000 hit moves the total by 21 units. The 90% interval on ROI spans losing and winning.
- **A different version:** our pre-registered review used a version that removed inactive players *before* picking. That let the next player fill the slot, so it had 233 picks, 12 hits and +1.0 units. That version is not how the picks would have played out in real time, which is why this file uses the void rule.

The same review found that, across all longshot TDs, the sim's hit rate falls short of its own expectation exactly where it disagrees most with the books. No edge is claimed. See `METHOD.md`.
