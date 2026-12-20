#!/usr/bin/env python3
"""Longshot Desk ledger: an append-only, hash-chained log of NFL longshot picks and their results.

    python3 ledger.py verify     check every hash link and every rule below; exit 1 on any failure
    python3 ledger.py record     the record recomputed from the events alone

Each line of events.jsonl is one event:
    {"seq": n, "type": "pick"|"price"|"grade"|"void", "ts": UTC ISO time, "data": {...}, "prev": hash of line n-1, "hash": ...}
hash = sha256 of the event without its "hash" key, as JSON with sorted keys and no spaces. The first event's prev is
64 zeros. Changing, removing or reordering any past line breaks every hash after it, and the git history (and
GitHub's push times) shows when each line first appeared.

Rules checked:
  * a pick and any price for it are logged before the game's kickoff;
  * price, grade and void events name an earlier pick by its hash; a pick is graded or voided at most once;
  * a graded pick has a price; profit = stake * (decimal odds - 1) on a win, -stake on a loss, 0 on a push or void.
Standard library only, so anyone can run it.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVENTS = HERE / "events.jsonl"
GENESIS = "0" * 64


def digest(event: dict) -> str:
    body = {k: v for k, v in event.items() if k != "hash"}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def load(path: Path = EVENTS) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def payout(american: float, stake: float, status: str) -> float:
    if status == "win":
        return stake * (american / 100.0 if american > 0 else 100.0 / -american)
    return -stake if status == "loss" else 0.0


def check(events: list[dict]) -> list[str]:
    errors, prev, picks, closed, priced = [], GENESIS, {}, set(), set()
    for i, e in enumerate(events):
        where = f"line {i + 1}"
        if e.get("seq") != i:
            errors.append(f"{where}: seq {e.get('seq')} should be {i}")
        if e.get("prev") != prev:
            errors.append(f"{where}: prev does not match the hash of the line before")
        if digest(e) != e.get("hash"):
            errors.append(f"{where}: hash does not match its contents")
        prev = e.get("hash")
        d, kind = e.get("data", {}), e.get("type")
        if kind == "pick":
            if ts(e["ts"]) >= ts(d["kickoff_utc"]):
                errors.append(f"{where}: pick logged at or after kickoff")
            picks[e["hash"]] = e
            if d.get("american") not in (None, ""):
                priced.add(e["hash"])
            continue
        pick = picks.get(d.get("pick"))
        if pick is None:
            errors.append(f"{where}: {kind} names no earlier pick")
            continue
        if kind == "price":
            if ts(e["ts"]) >= ts(pick["data"]["kickoff_utc"]):
                errors.append(f"{where}: price set at or after kickoff")
            if d["pick"] in closed:
                errors.append(f"{where}: price on a closed pick")
            priced.add(d["pick"])
        elif kind in ("grade", "void"):
            if d["pick"] in closed:
                errors.append(f"{where}: pick already graded or voided")
            closed.add(d["pick"])
            if kind == "grade" and d["pick"] not in priced:
                errors.append(f"{where}: graded pick has no price")
        else:
            errors.append(f"{where}: unknown type {kind!r}")
    return errors


def state(events: list[dict]) -> list[dict]:
    """One dict per pick: its data, latest price, and grade or void."""
    out: dict[str, dict] = {}
    for e in events:
        d = e["data"]
        if e["type"] == "pick":
            out[e["hash"]] = {**d, "hash": e["hash"], "logged_at": e["ts"], "status": "open" if d.get("american") not in (None, "") else "needs_price"}
        elif e["type"] == "price":
            out[d["pick"]].update(american=d["american"], book=d["book"], status="open")
        elif e["type"] == "grade":
            p = out[d["pick"]]
            p.update(status=d["status"], actual=d.get("actual"), graded_at=e["ts"],
                     profit=payout(float(p["american"]), float(p.get("stake_units", 1)), d["status"]))
        elif e["type"] == "void":
            out[d["pick"]].update(status="void", void_reason=d.get("reason"))
    return list(out.values())


def record(events: list[dict]) -> dict:
    picks = state(events)
    done = [p for p in picks if p["status"] in ("win", "loss", "push")]
    risked = sum(float(p.get("stake_units", 1)) for p in done)
    units = sum(p["profit"] for p in done)
    return {"graded": len(done), "wins": sum(p["status"] == "win" for p in done), "losses": sum(p["status"] == "loss" for p in done),
            "pushes": sum(p["status"] == "push" for p in done), "units": round(units, 3), "roi": round(units / risked, 4) if risked else 0.0,
            "model_expected_wins": round(sum(float(p["model_p"]) for p in done if p.get("model_p") not in (None, "")), 2),
            "open": sum(p["status"] in ("open", "needs_price") for p in picks), "void": sum(p["status"] == "void" for p in picks)}


def append(kind: str, data: dict, path: Path = EVENTS, when: datetime | None = None) -> dict:
    events = load(path)
    errors = check(events)
    if errors:
        raise SystemExit("ledger fails verification; nothing appended:\n" + "\n".join(errors))
    event = {"seq": len(events), "type": kind, "ts": (when or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
             "data": data, "prev": events[-1]["hash"] if events else GENESIS}
    event["hash"] = digest(event)
    problems = check(events + [event])
    if problems:
        raise SystemExit("refused: " + "; ".join(problems))
    with path.open("a") as f:
        f.write(json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n")
    return event


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    evs = load()
    if cmd == "verify":
        errs = check(evs)
        print("\n".join(errs) if errs else f"OK: {len(evs)} events, chain intact, head {evs[-1]['hash'][:16] if evs else GENESIS[:16]}")
        sys.exit(1 if errs else 0)
    print(json.dumps(record(evs), indent=2))
