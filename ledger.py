#!/usr/bin/env python3
"""Longshot Desk ledger: an append-only, hash-chained record of sports picks and their results.

    python3 ledger.py verify [--online]   check every hash link and rule; --online also re-fetches each drand beacon
    python3 ledger.py record              the record, recomputed from the events alone (all picks, hidden ones included)
    python3 ledger.py read KEYFILE        subscribers: decrypt the hidden picks your key opens (needs `pip install cryptography`)

Each line of events.jsonl is one event:
    {"seq": n, "type": ..., "ts": UTC time, "data": {...}, "prev": hash of line n-1, "hash": ...}
hash = sha256 of the event without its "hash" key, as JSON with sorted keys and no spaces. The first prev is 64 zeros.
Changing, removing or reordering any past line breaks every hash after it. Git history and GitHub push times show when
each line first went public.

Event types
  pick    a public pick, in the clear (player, market, line, side, book, American odds).
  price   a price for a public pick that was logged without one.
  commit  a hidden pick. data.commitment = sha256 of the pick's canonical JSON, which includes a random salt, so the
          commitment reveals nothing but fixes the pick. data.ciphertext is the same JSON encrypted (AES-256-GCM, the
          commitment as associated data) under the tier's key for that month (data.key_id). Subscribers hold that key.
  beacon  a drand randomness round (https://drand.love, chain "default", one round every 30 s), copied in after it is
          published. It decides which hidden picks become public; nobody can know it when the picks are committed.
  reveal  the clear pick and salt of a commit. It must hash to the commitment.
  grade   win / loss / push for a pick or commit. Public picks: profit follows from their odds. Hidden picks: the grade
          states profit_units, and once revealed it must match the revealed odds.
  void    the bet is void (e.g. the player did not play), with a reason.

Rules checked
  * picks, prices and commits are logged before kickoff; every other event names an earlier pick or commit;
  * a pick or commit is graded or voided at most once, and a graded public pick has a price;
  * a reveal matches its commitment, and a revealed grade's profit matches the revealed odds;
  * public sampling: a commit is drawn for public release when
        int(sha256(commitment + randomness)[:8], 16) / 2**32 < reveal_fraction
    where randomness is the drand round at the commit's public_after_utc. Every drawn commit must be revealed within
    REVEAL_GRACE of public_after_utc (or once its beacon is in, if that is later); an undrawn commit may also be revealed.
Standard library only (except `read`), so anyone can run it.
"""
from __future__ import annotations

import base64
import hashlib
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVENTS = HERE / "events.jsonl"
GENESIS = "0" * 64
DRAND = "https://api.drand.sh/8990e7a9aaed2ffed73dbd7092123d6f289930540d7651336225dc172e51b2ce"
DRAND_GENESIS, DRAND_PERIOD = 1595431050, 30
REVEAL_GRACE = timedelta(hours=24)
PRE_KICKOFF = ("pick", "price", "commit")


def canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(event: dict) -> str:
    return hashlib.sha256(canon({k: v for k, v in event.items() if k != "hash"})).hexdigest()


def commitment(payload: dict) -> str:
    """The commitment of a hidden pick: sha256 of its canonical JSON (salt included)."""
    return hashlib.sha256(canon(payload)).hexdigest()


def load(path: Path = EVENTS) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def drand_round(at: datetime) -> int:
    """The first drand round published at or after `at`."""
    t = at.timestamp() - DRAND_GENESIS
    return max(1, int(-(-t // DRAND_PERIOD)) + 1)


def drand_fetch(rnd: int) -> str:
    with urllib.request.urlopen(f"{DRAND}/public/{rnd}", timeout=15) as r:
        return json.loads(r.read())["randomness"]


def drawn(commit_hex: str, randomness: str, fraction: float) -> bool:
    return int(hashlib.sha256((commit_hex + randomness).encode()).hexdigest()[:8], 16) / 2**32 < float(fraction)


def payout(american: float, stake: float, status: str) -> float:
    if status == "win":
        return stake * (american / 100.0 if american > 0 else 100.0 / -american)
    return -stake if status == "loss" else 0.0


def check(events: list[dict], now: datetime | None = None, online: bool = False) -> list[str]:
    now = now or datetime.now(timezone.utc)
    errors, prev = [], GENESIS
    picks: dict[str, dict] = {}     # hash -> pick or commit event
    priced, closed, revealed, grades, beacons = set(), set(), {}, {}, {}
    for i, e in enumerate(events):
        where = f"line {i + 1}"
        if e.get("seq") != i:
            errors.append(f"{where}: seq {e.get('seq')} should be {i}")
        if e.get("prev") != prev:
            errors.append(f"{where}: prev does not match the hash of the line before")
        if digest(e) != e.get("hash"):
            errors.append(f"{where}: hash does not match its contents")
        prev = e.get("hash")
        d, kind, at = e.get("data", {}), e.get("type"), ts(e["ts"])
        if kind in ("pick", "commit"):
            if at >= ts(d["kickoff_utc"]):
                errors.append(f"{where}: {kind} logged at or after kickoff")
            picks[e["hash"]] = e
            if kind == "pick" and d.get("american") not in (None, ""):
                priced.add(e["hash"])
            if kind == "commit" and (len(d.get("commitment", "")) != 64 or not 0 <= float(d.get("reveal_fraction", -1)) <= 1):
                errors.append(f"{where}: commit needs a 64-hex commitment and a reveal_fraction in [0, 1]")
            continue
        if kind == "beacon":
            rnd, rv = int(d["round"]), d["randomness"]
            if rnd in beacons and beacons[rnd] != rv:
                errors.append(f"{where}: drand round {rnd} recorded twice with different randomness")
            beacons[rnd] = rv
            if online and drand_fetch(rnd) != rv:
                errors.append(f"{where}: drand round {rnd} randomness does not match drand")
            continue
        target = picks.get(d.get("pick") or d.get("commit"))
        if target is None:
            errors.append(f"{where}: {kind} names no earlier pick or commit")
            continue
        h, td = target["hash"], target["data"]
        if kind == "price":
            if target["type"] != "pick":
                errors.append(f"{where}: price is for public picks only")
            if at >= ts(td["kickoff_utc"]):
                errors.append(f"{where}: price set at or after kickoff")
            if h in closed:
                errors.append(f"{where}: price on a closed pick")
            priced.add(h)
        elif kind == "reveal":
            if target["type"] != "commit":
                errors.append(f"{where}: reveal names a public pick")
            elif h in revealed:
                errors.append(f"{where}: commit already revealed")
            elif commitment(d["payload"]) != td["commitment"]:
                errors.append(f"{where}: revealed pick does not match its commitment")
            else:
                revealed[h] = d["payload"]
        elif kind in ("grade", "void"):
            if h in closed:
                errors.append(f"{where}: already graded or voided")
            closed.add(h)
            if kind == "grade":
                grades[h] = d
                if target["type"] == "pick" and h not in priced:
                    errors.append(f"{where}: graded pick has no price")
                if target["type"] == "commit" and "profit_units" not in d:
                    errors.append(f"{where}: hidden grade needs profit_units")
        else:
            errors.append(f"{where}: unknown type {kind!r}")
    # revealed hidden grades must match the revealed odds
    for h, p in revealed.items():
        g = grades.get(h)
        if g and abs(payout(float(p["american"]), float(p.get("stake_units", 1)), g["status"]) - float(g["profit_units"])) > 1e-6:
            errors.append(f"commit {h[:12]}: graded profit does not match the revealed odds")
    # public sampling: every drawn commit is revealed in time
    for h, c in picks.items():
        if c["type"] != "commit":
            continue
        after = ts(c["data"]["public_after_utc"])
        rv = beacons.get(drand_round(after))
        if rv is None:
            if now > after + REVEAL_GRACE:
                errors.append(f"commit {h[:12]}: drand beacon for its public draw was never recorded")
            continue
        if drawn(c["data"]["commitment"], rv, c["data"]["reveal_fraction"]) and h not in revealed and now > after + REVEAL_GRACE:
            errors.append(f"commit {h[:12]}: drawn for public release but not revealed")
    return errors


def state(events: list[dict]) -> list[dict]:
    """One dict per pick or commit: what is public about it, and its result."""
    out: dict[str, dict] = {}
    beacons = {int(e["data"]["round"]): e["data"]["randomness"] for e in events if e["type"] == "beacon"}
    for e in events:
        d = e["data"]
        if e["type"] == "pick":
            out[e["hash"]] = {**d, "hash": e["hash"], "kind": "public", "tier": "public", "logged_at": e["ts"],
                              "status": "open" if d.get("american") not in (None, "") else "needs_price"}
        elif e["type"] == "commit":
            out[e["hash"]] = {"hash": e["hash"], "kind": "hidden", "tier": d.get("tier"), "sport": d.get("sport"),
                              "game_id": d["game_id"], "kickoff_utc": d["kickoff_utc"], "logged_at": e["ts"],
                              "public_after_utc": d["public_after_utc"], "reveal_fraction": d["reveal_fraction"], "status": "open"}
        elif e["type"] == "price":
            out[d["pick"]].update(american=d["american"], book=d["book"], status="open")
        elif e["type"] == "reveal":
            out[d["commit"]].update({k: v for k, v in d["payload"].items() if k != "salt"}, kind="revealed", revealed_at=e["ts"])
        elif e["type"] == "grade":
            p = out[d.get("pick") or d.get("commit")]
            profit = (float(d["profit_units"]) if "profit_units" in d
                      else payout(float(p["american"]), float(p.get("stake_units", 1)), d["status"]))
            p.update(status=d["status"], actual=d.get("actual"), graded_at=e["ts"], profit=profit)
        elif e["type"] == "void":
            out[d.get("pick") or d.get("commit")].update(status="void", void_reason=d.get("reason"))
    for p in out.values():
        if p["kind"] != "public":
            rv = beacons.get(drand_round(ts(p["public_after_utc"])))
            p["drawn_public"] = None if rv is None else drawn(next(e["data"]["commitment"] for e in events if e["hash"] == p["hash"]), rv,
                                                               p["reveal_fraction"])
    return list(out.values())


def record(events: list[dict], tier: str | None = None) -> dict:
    picks = [p for p in state(events) if tier in (None, p.get("tier"))]
    done = [p for p in picks if p["status"] in ("win", "loss", "push")]
    risked = sum(float(p.get("stake_units", 1)) for p in done)
    units = sum(p["profit"] for p in done)
    with_p = [p for p in done if p.get("model_p") not in (None, "")]
    return {"graded": len(done), "wins": sum(p["status"] == "win" for p in done), "losses": sum(p["status"] == "loss" for p in done),
            "pushes": sum(p["status"] == "push" for p in done), "units": round(units, 3), "roi": round(units / risked, 4) if risked else 0.0,
            "model_expected_wins": round(sum(float(p["model_p"]) for p in with_p), 2), "picks_with_model_p": len(with_p),
            "hidden_graded": sum(p["kind"] == "hidden" for p in done), "revealed_graded": sum(p["kind"] == "revealed" for p in done),
            "open": sum(p["status"] in ("open", "needs_price") for p in picks), "void": sum(p["status"] == "void" for p in picks)}


def append(kind: str, data: dict, path: Path = EVENTS, when: datetime | None = None) -> dict:
    events = load(path)
    errors = [x for x in check(events) if "not revealed" not in x and "never recorded" not in x]
    if errors:
        raise SystemExit("ledger fails verification; nothing appended:\n" + "\n".join(errors))
    event = {"seq": len(events), "type": kind, "ts": (when or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
             "data": data, "prev": events[-1]["hash"] if events else GENESIS}
    event["hash"] = digest(event)
    problems = [x for x in check(events + [event]) if "not revealed" not in x and "never recorded" not in x]
    if problems:
        raise SystemExit("refused: " + "; ".join(problems))
    with path.open("a") as f:
        f.write(json.dumps(event, sort_keys=True, ensure_ascii=False) + "\n")
    return event


# ---- encryption (publisher and subscribers; needs the `cryptography` package) ----
def seal(payload: dict, key: bytes) -> tuple[str, str]:
    """(commitment, ciphertext) for a hidden pick."""
    import os
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    c = commitment(payload)
    nonce = os.urandom(12)
    return c, base64.b64encode(nonce + AESGCM(key).encrypt(nonce, canon(payload), c.encode())).decode()


def unseal(data: dict, key: bytes) -> dict:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    raw = base64.b64decode(data["ciphertext"])
    payload = json.loads(AESGCM(key).decrypt(raw[:12], raw[12:], data["commitment"].encode()))
    if commitment(payload) != data["commitment"]:
        raise ValueError("decrypted pick does not match its commitment")
    return payload


def read_keys(path: str) -> dict[str, bytes]:
    """A key file has one line per key: key_id:base64key"""
    keys = {}
    for line in Path(path).read_text().splitlines():
        if ":" in line and not line.startswith("#"):
            kid, b64 = line.strip().split(":", 1)
            keys[kid] = base64.b64decode(b64)
    return keys


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "verify"
    evs = load()
    if cmd == "verify":
        errs = check(evs, online="--online" in sys.argv)
        print("\n".join(errs) if errs else f"OK: {len(evs)} events, chain intact, head {evs[-1]['hash'][:16] if evs else GENESIS[:16]}")
        sys.exit(1 if errs else 0)
    if cmd == "read":
        keys = read_keys(sys.argv[2])
        for e in evs:
            if e["type"] == "commit" and e["data"].get("key_id") in keys:
                p = unseal(e["data"], keys[e["data"]["key_id"]])
                print(json.dumps({"commit": e["hash"][:12], "logged_at": e["ts"], **{k: v for k, v in p.items() if k != "salt"}}))
        sys.exit(0)
    print(json.dumps(record(evs, sys.argv[2] if len(sys.argv) > 2 else None), indent=2))
