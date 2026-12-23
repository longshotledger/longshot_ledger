# Longshot Desk ledger

A public, append-only, hash-chained record of sports picks, starting with NFL player props and longshots and adding NHL goal scorers. A play-by-play simulation prices every pick. **If it wins, it wins. If it loses, it is on the record anyway.**

- [`RECORD.md`](RECORD.md) is the scoreboard, regenerated from the chain.
- [`events.jsonl`](events.jsonl) is the ledger itself.
- [`BOOKS.md`](BOOKS.md) lists the books we grade against.
- [`METHOD.md`](METHOD.md) holds the pick rules and the hypotheses we recorded before testing them.
- [`retro/`](retro/) holds season-to-date replays. These are not part of the chain; read the disclaimer there.

## How the chain works

Every line of `events.jsonl` is one event, and it carries the SHA-256 hash of the line before it. Editing, deleting or reordering any past line breaks every hash after it. Git history and GitHub's push times show when each line first went public.

```
python3 ledger.py verify            # every hash link and every rule; exit code 1 on any failure
python3 ledger.py verify --online   # also re-fetches every drand beacon from drand
python3 ledger.py record            # the record, recomputed from the events alone
```

Both commands use only Python's standard library. You don't need to trust our scoreboard, because you can recompute it yourself.

## Picks in the clear and hidden picks

| Kind | What the public sees before the game | Later |
|---|---|---|
| **Public pick** | The full pick: player, market, line, side, book, odds. | Graded. |
| **Hidden (subscriber) pick** | A *commitment*: the SHA-256 of the pick plus a random salt, and the pick encrypted for subscribers. It fixes the pick without showing it. | Graded and counted in the record either way. Some are revealed, decided by a public draw. |

**Subscribers** receive a monthly key per tier and can read every hidden pick the moment it is pushed:

```
pip install cryptography
python3 ledger.py read my_keys.txt   # one line per key: key_id:base64key
```

Each decrypted pick is checked against its commitment, so you know you are reading exactly what was committed before kickoff.

**Which hidden picks go public.** An hour after kickoff we copy a [drand](https://drand.love) randomness round into the chain. drand is a public randomness beacon run by independent organisations, and nobody can know its value in advance. A hidden pick is revealed when

```
sha256(commitment + randomness)  <  the tier's reveal fraction
```

The fraction is written into each commitment, so it can't be changed later. The verifier fails if a drawn pick isn't revealed within 24 hours. We cannot choose which picks you see.

| Tier | What | Revealed to the public |
|---|---|---|
| `longshots` | Anytime TDs and goals at long odds, long alternates | about 65%, one hour after kickoff |
| `props` | Main-line player props: yards, receptions, carries and similar | about 10%, one hour after kickoff |

Settings live in [`tiers.json`](tiers.json). Model probabilities are not included in hidden picks at present.

## Grading

- **Odds:** every pick is graded at a named book's posted American odds, as quoted before kickoff. Its stake (0.5, 1 or 1.5 units by kind of bet, see METHOD.md) is fixed when it is logged. No -110 stand-ins.
- **Results:** taken from official box scores.
  - Public picks: the verifier recomputes profit from the odds.
  - Revealed picks: profit must match the revealed odds, or verification fails.
  - Hidden picks: the result is stated in the chain. Subscribers can check every one, and the public can check the revealed sample.
- **Voids** follow the book rule that a player who does not play is no action:
  - NFL: no offensive, defensive or special-teams snap in the official snap counts (nflverse / Pro Football Reference).
  - NHL: no time on ice in the official NHL box score.
  - A player who played and recorded nothing is a loss, not a void.
- **Pushes** are refunded.
- **The record counts every pick, hidden or not.** `RECORD.md` also shows how many hidden picks are open, graded and voided.

## What is not published

The model itself is never published: its code, inputs and weights. Only its outputs appear here, as the picks.

## Disclaimers

This is a record of picks for information and entertainment. It is not betting or financial advice, and it is no guarantee of profit. Past results do not predict future results, and small samples are mostly noise. Check the pick count before reading anything into a record. We do not take bets. 21+ only, where legal. Problem gambling help: 1-800-GAMBLER.
