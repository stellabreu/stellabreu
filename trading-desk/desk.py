#!/usr/bin/env python3
"""MASTER DESK helper: creates review folders, enforces stage order, logs handoffs, sizes positions.
Never connects to a broker and never places orders. Standard library only."""
import argparse, datetime, hashlib, math, pathlib, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent
TPL, REV = ROOT / "templates", ROOT / "reviews"
STAGES = [("MARKET SCOUT", "MARKET.md"), ("RESEARCH BOT", "RESEARCH.md"), ("CHART BOT", "LEVELS.md"),
          ("RISK BOT", "RISKS.md"), ("TRADE PLANNER", "TRADE.md"), ("MASTER DESK", "DECISION.md")]
FIELDS = ["INSTRUMENT / VENUE", "DIRECTION", "CHART TIMEFRAME / HOLDING WINDOW",
          "CHART / PRICE SOURCE / DATA TIMESTAMP", "ENTRY CONDITION", "INVALIDATION / STOP",
          "EXIT CONDITIONS", "PLANNED LOSS LIMIT / POSITION CAP / ACCOUNT CURRENCY", "ESTIMATED COSTS",
          "CLAIM SOURCES / EVENT CALENDAR", "SOURCE FRESHNESS RULES / HARD EXCLUSIONS"]

now = lambda: datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
sha8 = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()[:8]
slug = lambda s: "".join(c if c.isalnum() else "-" for c in s.split("/")[0].strip()).strip("-")[:20] or "x"


def parse_form(text):
    vals = {}
    for line in text.splitlines():
        for f in FIELDS:
            if line.strip().upper().startswith(f + ":"):
                vals[f] = line.split(":", 1)[1].strip()
    return vals


def cmd_new(a):
    text = pathlib.Path(a.file).read_text() if a.file else sys.stdin.read()
    vals = parse_form(text)
    missing = [f for f in FIELDS if not vals.get(f)]
    if missing:
        print("BLOCKED: missing fields, review not started:\n  - " + "\n  - ".join(missing))
        return 2
    folder = REV / f"{datetime.datetime.now(datetime.timezone.utc):%Y%m%d-%H%M}-{slug(vals[FIELDS[0]])}-{slug(vals['DIRECTION'])}"
    folder.mkdir(parents=True, exist_ok=False)
    for t in TPL.glob("*.md"):
        shutil.copy(t, folder / t.name)
    (folder / "RULES.md").write_text(f"# RULES.md (operator input, received {now()})\n\n" +
                                     "\n".join(f"- **{f}:** {vals[f]}" for f in FIELDS) + "\n")
    with open(ROOT / "INDEX.md", "a") as fh:
        fh.write(f"| {folder.name} | {now()} | {vals[FIELDS[0]]} | {vals['DIRECTION']} | IN REVIEW | — |\n")
    print(f"Review created: {folder}\nNext stage: {STAGES[0][0]} -> {STAGES[0][1]}")


def done(folder, fname):
    p = folder / fname
    return p.exists() and p.read_bytes() != (TPL / fname).read_bytes()


def cmd_status(a):
    rules = (ROOT / "RULES.md").read_text()
    print(f"Standing rules: {rules.count('UNSET')} field(s) UNSET")
    for n in ["market-scout", "research-bot", "chart-bot", "risk-bot", "trade-planner"]:
        p = ROOT / "roster" / f"{n}.ack.md"
        print(f"  {n:14} {'VERIFIED ' + sha8(p) if p.exists() else 'NEEDS SETUP'}")
    reviews = sorted(d for d in REV.iterdir() if d.is_dir()) if REV.exists() else []
    if not reviews:
        print("No reviews yet: waiting for a trade idea (python desk.py new --file idea.txt)")
    for d in reviews:
        nxt = next(((o, f) for o, f in STAGES if not done(d, f)), None)
        print(f"  {d.name}: " + (f"next = {nxt[0]} ({nxt[1]})" if nxt else "complete"))


def cmd_handoff(a):
    folder = REV / a.review
    names = [f for _, f in STAGES]
    if a.file not in names:
        sys.exit(f"Unknown stage file. Use one of: {', '.join(names)}")
    i = names.index(a.file)
    for _, earlier in STAGES[:i]:
        if not done(folder, earlier):
            sys.exit(f"REFUSED: {earlier} not completed. No stage may be skipped.")
    if not done(folder, a.file):
        sys.exit(f"REFUSED: {a.file} is missing or still the blank template.")
    p = folder / a.file
    nxt = STAGES[i + 1][0] if i + 1 < len(STAGES) else "OPERATOR"
    with open(folder / "HANDOFF_LOG.md", "a") as fh:
        fh.write(f"| {now()} | {STAGES[i][0]} | {nxt} | {a.file}, {p.stat().st_size} B, {sha8(p)} | verified |\n")
    print(f"Verified {a.file} ({p.stat().st_size} B, {sha8(p)}). Hand to: {nxt}")


def cmd_size(a):
    risk_per_unit = abs(a.entry - a.stop) * a.mult * a.fx
    budget = a.loss - a.costs
    if risk_per_unit <= 0 or budget <= 0:
        sys.exit("BLOCKED: entry equals stop, or costs use up the whole loss limit.")
    raw = budget / risk_per_unit
    qty = min(math.floor(raw / a.step) * a.step, a.cap)
    print(f"qty = floor(({a.loss} - {a.costs}) / (|{a.entry} - {a.stop}| x {a.mult} x {a.fx}) / {a.step}) x {a.step}")
    print(f"    = floor({raw:.4f} / {a.step}) x {a.step}, capped at {a.cap} -> {qty:g}")
    print(f"Estimated planned loss: {qty * risk_per_unit + a.costs:.2f}  (DRAFT ONLY, nothing submitted)")


p = argparse.ArgumentParser(description=__doc__)
s = p.add_subparsers(dest="cmd", required=True)
n = s.add_parser("new", help="start a review from the operator form"); n.add_argument("--file"); n.set_defaults(f=cmd_new)
s.add_parser("status", help="desk and review status").set_defaults(f=cmd_status)
h = s.add_parser("handoff", help="verify a stage file and log the handoff")
h.add_argument("review"); h.add_argument("file"); h.set_defaults(f=cmd_handoff)
z = s.add_parser("size", help="position size from loss limit")
for k in ["loss", "entry", "stop", "cap"]:
    z.add_argument(f"--{k}", type=float, required=True)
for k, d in [("costs", 0.0), ("mult", 1.0), ("fx", 1.0), ("step", 1.0)]:
    z.add_argument(f"--{k}", type=float, default=d)
z.set_defaults(f=cmd_size)

if __name__ == "__main__":
    a = p.parse_args()
    sys.exit(a.f(a) or 0)
