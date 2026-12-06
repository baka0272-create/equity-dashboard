import feedparser, calendar, time, json, re, html
from datetime import datetime, timezone, timedelta
F={"MLB":"https://www.mlb.com/feeds/news/rss.xml","WSX":"https://www.mlb.com/whitesox/feeds/news/rss.xml","ESPN":"https://www.espn.com/espn/rss/mlb/news","MLBTR":"https://www.mlbtraderumors.com/feed","MLBTR-WSX":"https://www.mlbtraderumors.com/chicago-white-sox/feed","SSS":"https://www.southsidesox.com/rss/current.xml","YNA":"https://www.yna.co.kr/rss/sports.xml"}
cut=time.time()-26*3600; out={}
for k,u in F.items():
    f=feedparser.parse(u,agent="Mozilla/5.0"); it=[]
    for e in f.entries:
        t=e.get("published_parsed") or e.get("updated_parsed"); ts=calendar.timegm(t) if t else None
        if ts and ts<cut: continue
        it.append({"t":datetime.fromtimestamp(ts,timezone(timedelta(hours=9))).strftime("%m/%d %H:%M") if ts else "?","title":e.get("title",""),"link":e.get("link",""),"desc":re.sub("<[^>]+>","",html.unescape(e.get("summary","") or ""))[:200]})
    if k=="YNA": it=[x for x in it if re.search("KBO|삼성|프로야구|야구",x["title"])]
    out[k]=it
json.dump(out,open("baseball.json","w"),ensure_ascii=False,indent=1)
for k,v in out.items():
    print("##",k,len(v))
    for x in v[:12]: print(x["t"],x["title"][:90],"|",x["link"][:110],"|",x["desc"][:130])
