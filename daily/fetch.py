import requests, json
from bs4 import BeautifulSoup
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36","Accept-Language":"en-US,en;q=0.9"}
out={}
for u in open('urls.txt').read().split():
    try:
        r=requests.get(u,headers=H,timeout=20)
        s=BeautifulSoup(r.text,'html.parser')
        g=lambda p:(s.find('meta',property=p) or {}).get('content','') if s.find('meta',property=p) else ''
        ps=[p.get_text(' ',strip=True) for p in s.find_all('p')]
        ps=[p for p in ps if len(p)>60]
        out[u]={"status":r.status_code,"final":r.url,"title":g('og:title'),"desc":g('og:description'),"body":"\n".join(ps)}
    except Exception as e:
        out[u]={"status":"ERR "+str(e)[:80]}
json.dump(out,open('articles.json','w'),ensure_ascii=False,indent=1)
for u,v in out.items(): print(v.get('status'), len(v.get('body','')), u[:70], '->', v.get('final','')[:130])
