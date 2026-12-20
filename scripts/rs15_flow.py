"""KSEI Balancepos, schema from detail_data.balance. No trade gating."""
import gzip
import json
from datetime import date, timedelta


def load_flow():
    with gzip.open("data/details.json.gz", "rt") as f:
        return json.load(f)["balance"]


def flow(history, ticker, day, lag=20):
    cutoff = date.fromisoformat(str(day)[:10]) - timedelta(days=lag)
    rows = sorted((date.fromisoformat(d), v) for d, v in history.get(ticker, [])
                  if d <= cutoff.isoformat() and len(v) == 18 and min(v) >= 0 and sum(v))
    if len(rows) < 2:
        return None
    (a, x), (b, y) = rows[-2:]
    if not 25 <= (b-a).days <= 36 or (cutoff-b).days > 40:
        return None

    # CP PF IB ID MF OT SC FD IS, local then foreign.
    def shares(v):
        return [100 * sum(v[i] for i in group) / sum(v)
                for group in ((0, 2, 6), (1, 4, 8), (3,), range(9, 18))]

    active, passive, retail, foreign = [j-i for i, j in zip(shares(x), shares(y))]
    def sign(z):
        return int(z >= .05) - int(z <= -.05)
    score = sign(active) + sign(foreign) - sign(retail)
    return score, (f"{b} | {score:+d} | Δ pp aktif lokal {active:+.2f}, "
                   f"pasif lokal {passive:+.2f}, individu lokal {retail:+.2f}, asing {foreign:+.2f}")
