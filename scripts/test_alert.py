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
assert bot.flow({"BBCA":[("2026-01-30",x),("2026-02-27",y)]},"BBCA","2026-03-20")[0]<0
print("RS15 offline checks passed")
