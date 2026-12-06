
import feedparser, time, calendar, json, sys
from datetime import datetime, timezone, timedelta
feeds = {
 "CNBC-top":"https://www.cnbc.com/id/100003114/device/rss/rss.html",
 "CNBC-tech":"https://www.cnbc.com/id/19854910/device/rss/rss.html",
 "CNBC-markets":"https://www.cnbc.com/id/15839069/device/rss/rss.html",
 "FT-tech":"https://www.ft.com/technology?format=rss",
 "FT-markets":"https://www.ft.com/markets?format=rss",
 "Reuters-GN":"https://news.google.com/rss/search?q=site:reuters.com+(chip+OR+Nvidia+OR+AI+OR+power+OR+grid+OR+nuclear+OR+defense+OR+semiconductor+OR+optical)+when:1d&hl=en-US&gl=US&ceid=US:en",
 "Yonhap-econ":"https://www.yna.co.kr/rss/economy.xml",
 "Yonhap-ind":"https://www.yna.co.kr/rss/industry.xml",
 "Infomax":"https://news.einfomax.co.kr/rss/allArticle.xml",
 "Politico":"https://rss.politico.com/politics-news.xml",
 "WaPo":"https://feeds.washingtonpost.com/rss/politics",
 "NYT-pol":"https://rss.nytimes.com/services/xml/rss/nyt/Politics.xml",
 "TheHill":"https://thehill.com/homenews/feed/",
 "Axios":"https://api.axios.com/feed/",
 "CNBC-pol":"https://www.cnbc.com/id/10000113/device/rss/rss.html",
}
cut = time.time()-26*3600
out = {}
for k,u in feeds.items():
    try:
        f = feedparser.parse(u, agent="Mozilla/5.0")
        items=[]
        for e in f.entries:
            t = e.get("published_parsed") or e.get("updated_parsed")
            ts = calendar.timegm(t) if t else None
            if ts and ts<cut: continue
            items.append({"t": datetime.fromtimestamp(ts, timezone(timedelta(hours=9))).strftime("%m/%d %H:%M") if ts else "?", "title": e.get("title",""), "link": e.get("link",""), "desc": (e.get("summary","") or "")[:300]})
        out[k]=items
    except Exception as ex:
        out[k]=[{"err":str(ex)}]
json.dump(out, open("rss.json","w"), ensure_ascii=False, indent=1)
for k,v in out.items():
    print("##",k,len(v))
    for i in v[:40]:
        print(" -", i.get("t"), "|", i.get("title","")[:150], "|", i.get("link","")[:110] if "google" not in i.get("link","") else "")

