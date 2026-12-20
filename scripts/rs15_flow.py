"""Monthly KSEI ownership changes, using conservative publication availability."""
import gzip
import json
from datetime import date


def load_flow():
    with gzip.open("data/details.json.gz", "rt") as f:
        return json.load(f)["balance"]


# Retail distribution > active local accumulation > passive local and foreign.
PROFILES = {
    "equal3": (3, (1,1,1,1), False),
    "retail3": (3, (4,3,1,1), False),
    "retail6": (6, (4,3,1,1), False),
    "consistent3": (3, (4,3,1,1), True),
    "consistent6": (6, (4,3,1,1), True),
    "active3": (3, (3,4,1,1), True),
}
DEFAULT = "consistent3"


def month(d):
    return d.year*12+d.month-1


def monthly_changes(history,ticker,day,horizon):
    # Month M is available from the first day of M+2; actual historic
    # publication timestamps are unavailable. This avoids look-ahead.
    cutoff = month(date.fromisoformat(str(day)[:10]))-2
    by_month={}
    for d,v in sorted(history.get(ticker,[]),key=lambda row:row[0]):
        if month(date.fromisoformat(d))<=cutoff and len(v)==18 and min(v)>=0 and sum(v)>0:
            by_month[month(date.fromisoformat(d))]=(d,v)
    if any(m not in by_month for m in range(cutoff-horizon,cutoff+1)):
        return None
    def shares(v):
        return [100 * sum(v[i] for i in group) / sum(v)
                for group in ((3,), (0,2,6), (1,4,8), range(9,18))]
    rows=[shares(by_month[m][1]) for m in range(cutoff-horizon,cutoff+1)]
    changes=[[(-1 if i==0 else 1)*(y-x) for i,(x,y) in enumerate(zip(a,b))]
             for a,b in zip(rows,rows[1:])]
    return by_month[cutoff][0],changes


def flow(history,ticker,day,profile=DEFAULT):
    horizon,weights,consistency=PROFILES[profile]
    result=monthly_changes(history,ticker,day,horizon)
    if result is None:
        return None
    end,changes=result
    sums=[sum(z) for z in zip(*changes)]
    direction=lambda x: int(x>=.05)-int(x<=-.05)
    signs=[[direction(z) for z in row] for row in changes]
    counts=[sum(row[i]>0 for row in signs) for i in range(4)]
    scores=[sum(row[i] for row in signs)/horizon for i in range(4)]
    if consistency:
        # Reward a consecutive positive run only when cumulative change agrees.
        for i in range(4):
            streak=0
            for row in reversed(signs):
                if row[i]!=1:
                    break
                streak+=1
            if sums[i]>0:
                scores[i]+=streak/horizon
            elif sums[i]<0:
                scores[i]-=sum(row[i]<0 for row in signs)/horizon
    total=round(sum(w*s for w,s in zip(weights,scores)),4)
    return total, (f"{end} | {profile} {total:+.2f} | {horizon} perubahan bulanan | "
        f"Δ pp kepemilikan ID {-sums[0]:+.2f} (bulan turun {counts[0]}/{horizon}) | "
        f"CP+IB+SC {sums[1]:+.2f} | MF+PF+IS {sums[2]:+.2f} | Foreign {sums[3]:+.2f}")
