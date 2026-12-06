import yfinance as yf, json
T={"S&P 500":"^GSPC","나스닥":"^IXIC","다우":"^DJI","필라델피아 반도체":"^SOX","VIX":"^VIX"}
out=[]
for n,t in T.items():
    h=yf.Ticker(t).history(period="7d")
    c=h["Close"].dropna()
    out.append({"name":n,"close":round(float(c.iloc[-1]),2),"changePct":round(float(c.iloc[-1]/c.iloc[-2]*100-100),2),"date":str(c.index[-1].date())})
json.dump(out,open("indices.txt","w"),ensure_ascii=False)
print(json.dumps(out,ensure_ascii=False))
