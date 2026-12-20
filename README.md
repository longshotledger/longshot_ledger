# Longshot Desk ledger

A public, append-only record of NFL longshot picks (anytime touchdowns at long odds, alt spreads, player props) priced by a play-by-play game simulation.

- `events.jsonl` is the ledger. Each line is one event, either a pick, a price, a grade or a void. Each line carries the SHA-256 hash of the line before it, so an edit, deletion or reordering of any past line breaks the chain.
- Every pick is committed before kickoff. The git history and its push times show when each line first appeared.
- `python3 ledger.py verify` checks the chain and the rules. `python3 ledger.py record` recomputes the record from the events alone. Both need only Python's standard library.

How the picks are graded:

- Every pick is 1 unit at the posted American odds of a named book. There are no -110 stand-ins.
- A pick with no price yet does not count until it is priced before kickoff.
- Results come from official box scores.
- A pick is voided only when the bet itself would be void, for example when the player is inactive.

This is a paper record. It is not betting advice.

See `METHOD.md` for the selection rule and the hypothesis being tested.
