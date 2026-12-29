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
import sfs275 as sfs
from datetime import datetime
s=dict(ticker="BBCA",close=1000,stop=930,target=1250,fib=.6,divergence="hidden")
at=bot.now.replace(hour=9,minute=0,second=0)
assert bot.entry_ok(s,[(at,1000,980,990)])
assert not bot.entry_ok(s,[(at,1000,930,990)])
assert not sfs.valid_open(s,1031)
assert not sfs.valid_open(dict(s,target=1110),1000)
assert 1080<sfs.activation(1000,930)<1100
rows=[]
for m in range(1,5):
    v=[100]*18
    v[3]-=m*10
    v[9]+=m*10
    rows.append((f"2026-{m:02d}-28",v))
f=sfs.net3(rows,"2026-06-01")
assert f["passed"] and f["institution"]=="Foreign CP"
assert sfs.net3(rows,"2026-05-31") is None
assert sfs.net3(rows[1:],"2026-06-01") is None
assert not sfs.net3([(d,[100]*18) for d,v in rows],"2026-06-01")["passed"]
assert sfs.STRATEGY in bot.message(dict(s,flow=f),"test",bot.today,1000)
idx=pd.date_range(end=bot.today-timedelta(days=1),periods=300)
c=pd.Series(range(750,1050),index=idx)
q=pd.DataFrame(dict(o=c,l=c-1,h=c+1,c=c,v=2000000))
sfs.candidate("BBCA",q,f)
assert sfs.exit_state(q,idx[-3].date(),1000,930,0,bot.today)==(0,False)
assert sfs.exit_state(q,idx[-100].date(),950,900,0,bot.today)[0]>1000
assert sfs.exit_state(q,idx[-100].date(),950,900,1100,bot.today)[0]==1100
q.loc[idx[-1],["c","l"]]=[925,920]
assert sfs.exit_state(q,idx[-100].date(),950,900,0,bot.today)[1]
ws=Mock()
row=["BBCA",1000,1,"",950,"","","",str(idx[-3].date()),"","","OPEN","","","",""]
with patch.object(bot,"send") as send, patch.object(bot,"daily",return_value=q), patch.object(bot,"quotes",return_value=bars):
    bot.scan_position(ws,2,row,{})
    row[13:16]=ws.update.call_args.args[0][0]
    bot.scan_position(ws,2,row,{})
    send.assert_called_once()
    assert send.call_args.args[0].endswith("(Stop Loss)")
# A_scaled3: allocation, trade risk, remaining portfolio risk, cash and slots.
assert bot.a3_lots(1000,930,1e8,1e8,0,0)==248
assert bot.a3_lots(1000,880,1e8,1e8,0,0)==228
assert bot.a3_lots(1000,930,1e8,1e8,5e6,2)==122
assert bot.a3_lots(1000,930,1e8,1e8,6e6,2)==0
assert bot.a3_lots(1000,930,1e8,200000,0,0)==0
assert bot.a3_lots(1000,930,1e8,1e8,0,6)==0
ws.get.return_value=[["Equity IDR","Cash IDR"],[1e8,1e8]]
assert "248 lot" in bot.sizing(ws,[[],["BBCA",1000,800,"",930]+[""]*6+["CLOSED"]],1000,930)
assert "0 lot" in bot.sizing(ws,[[],["BBCA",1000,800,"",930]],1000,930)
ws.get.return_value=[]
assert bot.sizing(ws,[],1000,930)==""
assert "Setup A (3×)" in bot.message(dict(s,flow=f),"test",bot.today,1000)
# Year-end holidays, stale cache, partial candles and fallback history.
from idx_sessions import completed, previous, ZONE
from datetime import date
import trends
assert previous(date(2026,12,28)) == date(2026,12,23)
assert previous(date(2027,1,4)) == date(2026,12,30)
assert completed(datetime(2026,12,29,12)) == date(2026,12,28)
assert completed(datetime(2026,12,29,17)) == date(2026,12,29)
def candle(d):
    return [int(datetime(2026,12,d,9,tzinfo=ZONE).timestamp()),99,101,98,100,1000]
old = [candle(22), candle(23)]
new = old + [candle(28), candle(29)]
with patch.object(trends,"target",date(2026,12,29)):
    with patch.object(trends,"history",side_effect=[old,new[1:]]) as fetch:
        assert trends.refresh("IHSG",old) == (new,"updated")
        assert fetch.call_count == 2
        assert trends.refresh("IHSG",new) == (new,"unchanged")
    with patch.object(trends,"history",return_value=old):
        assert trends.refresh("IHSG",old) == (old,"stale")
    with patch.object(trends,"history",return_value=old+[candle(29)]):
        assert trends.refresh("IHSG",old) == (old,"stale")
print("SFS-275 v1.1 offline checks passed")
