"""No credentials or network needed."""
from datetime import timedelta
from unittest.mock import Mock, patch
import pandas as pd
import rs15_alert as bot

assert bot.subject("BBCA",1000)=="[Trading Bot] Sinyal Beli BBCA di harga Rp. 1.000,-"
assert bot.subject("BBCA",1000,"Stop Loss")=="[Trading Bot] Sinyal Jual BBCA di harga Rp. 1.000,- (Stop Loss)"
ts = bot.now-timedelta(minutes=10)
bars = [(ts,980,940,985),(bot.now,985,980,990)]
assert bot.hit(bars,ts,950)==(ts,950)
assert bot.hit(bars,bot.now,950) is None
assert bot.hit(bars,ts,990)==(ts,980)
assert not bot.entry_ok(dict(limit=1000,stop=950,close=1000),bars,bars,980)
assert bot.entry_ok(dict(limit=1000,stop=900,close=1000),bars,bars,980)
q = pd.DataFrame(dict(l=[1250]*25,h=[1350]*25,c=[1300]*25),
                 index=pd.date_range(end=bot.today-timedelta(days=1),periods=25))
assert bot.trail(q,q.index[0].date(),1000,900,0)==1230
assert bot.trail(q,q.index[0].date(),1000,900,1240)==1240
ws = Mock()
row = ["BBCA",1000,1,"",950,"","","",str(bot.today-timedelta(days=1)),"","","OPEN","","","",""]
with patch.object(bot,"send") as send, patch.object(bot,"daily",return_value=q), patch.object(bot,"quotes",return_value=bars):
    bot.scan_position(ws,2,row,{})
    row[13:16] = ws.update.call_args.args[0][0]
    bot.scan_position(ws,2,row,{})
    row[14]="SENT"
    bot.scan_position(ws,2,row,{})
    send.assert_called_once()
    assert send.call_args.args[0].endswith("(Trailing Stop)")
x = [100]*18
y = x.copy()
y[3]+=40
from weekly_signals import risk_off, risk_exit
idx = pd.Series([100.]*200+[98.,97.],index=pd.date_range("2025-01-01",periods=202))
assert risk_off(idx)
assert not risk_off(pd.Series([100.]*201+[99.5],index=idx.index))
stock = pd.DataFrame({"c":[100.]*200+[99.,98.]},index=idx.index)
assert risk_exit(stock,idx)
stock.iloc[-1,0]=105
assert not risk_exit(stock,idx)
fall=[100]*18
rows=[]
for m in range(1,5):
    v=fall.copy()
    v[3]-=m*10
    v[0]+=m*10
    rows.append((f"2026-{m:02d}-28",v))
assert bot.flow({"BBCA":rows},"BBCA","2026-06-01")[0]>0
assert bot.flow({"BBCA":rows},"BBCA","2026-05-31") is None
assert bot.flow({"BBCA":rows},"BBCA","2026-06-01","consistent6") is None
from rs15_joint import joint_summary
assert "3M KETAT (3/3" in joint_summary({"BBCA":rows},"BBCA","2026-06-01")
assert "6M: data tidak lengkap" in joint_summary({"BBCA":rows},"BBCA","2026-06-01")
assert "3M BELUM LOLOS (0/3" in joint_summary({"BBCA":[(d,[100]*18) for d,v in rows]},"BBCA","2026-06-01")
print("RS15 offline checks passed")
