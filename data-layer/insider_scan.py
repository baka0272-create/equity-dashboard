import requests,json,datetime
H={"User-Agent":"ExampleDashboard research contact@example.com"}
t=requests.get("https://www.sec.gov/files/company_tickers.json",headers=H).json()
m={v['ticker']:str(v['cik_str']).zfill(10) for v in t.values()}
cut=(datetime.date.today()-datetime.timedelta(days=2)).isoformat()
seen=set(open('seen.txt').read().split()) if __import__('os').path.exists('seen.txt') else set()
for k in ["AAPL","MSFT","KO","JNJ","XOM"]:
    r=requests.get(f"https://data.sec.gov/submissions/CIK{m[k]}.json",headers=H).json()
    f=r['filings']['recent']
    for i,a in enumerate(f['accessionNumber']):
        if f['filingDate'][i]>=cut and a not in seen:
            print(k,f['form'][i],f['filingDate'][i],f['items'][i],a,f['primaryDocument'][i])
