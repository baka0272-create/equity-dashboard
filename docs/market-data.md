# Market data APIs (set up 2026-11-10 by 비전)
Keys must come from environment variables only. Never commit or print them.
- Finnhub: $FINNHUB_API_KEY — quotes, earnings calendar, news. https://finnhub.io/api/v1/quote?symbol=AAPL&token=$FINNHUB_API_KEY
- FRED: $FRED_API_KEY — macro series (DGS10, CPIAUCSL, UNRATE...). https://api.stlouisfed.org/fred/series/observations?series_id=DGS10&api_key=$FRED_API_KEY&file_type=json
- FMP: $FMP_API_KEY — /stable/ endpoints only; free plan covers large caps (AAPL ok); some small-caps may be missing on the free plan.
- Alpha Vantage: $ALPHAVANTAGE_API_KEY — GLOBAL_QUOTE, TIME_SERIES_DAILY; ~25 calls/day free.
- SEC EDGAR: no key; send a User-Agent header. Example: Apple CIK 0000320193. https://data.sec.gov/submissions/CIK##########.json
- yfinance: python lib, no key (unofficial, may break).
Prefer these over web search for numbers to save usage.
- ECOS (Bank of Korea): $ECOS_API_KEY — Korean macro/FX. USD/KRW daily: https://ecos.bok.or.kr/api/StatisticSearch/$ECOS_API_KEY/json/kr/1/10/731Y001/D/YYYYMMDD/YYYYMMDD/0000001
- Tiingo: $TIINGO_API_KEY (header "Authorization: Token ...") — EOD prices including smaller names. News endpoint is 403 on free plan.
- Alpaca (paper acct, free Basic data): headers APCA-API-KEY-ID: $ALPACA_API_KEY_ID, APCA-API-SECRET-KEY: $ALPACA_API_SECRET. Stocks: https://data.alpaca.markets/v2/stocks/AAPL/quotes/latest?feed=iex ; Options (indicative): https://data.alpaca.markets/v1beta1/options/snapshots/AAPL?feed=indicative . Data only; never place orders.
- Marketaux: $MARKETAUX_API_KEY — ticker news + sentiment. Free 100 req/day, 3 articles/req. https://api.marketaux.com/v1/news/all?symbols=AAPL,MSFT,KO&filter_entities=true&language=en&api_token=$MARKETAUX_API_KEY
- Alpaca news: https://data.alpaca.markets/v1beta1/news?symbols=AAPL,MSFT,KO,JNJ,XOM (same headers)

## News RSS (keyless, added 2026-11-10)
- Yonhap (personal/non-commercial use; headlines+links, don't republish bodies):
  - KR economy: https://www.yna.co.kr/rss/economy.xml
  - KR all latest: https://www.yna.co.kr/rss/news.xml
  - EN economy/finance: https://en.yna.co.kr/RSS/economy-finance.xml
- PR Newswire (company press releases):
  - All: https://www.prnewswire.com/rss/news-releases-list.rss
  - Financial services: https://www.prnewswire.com/rss/financial-services-latest-news/financial-services-latest-news-list.rss
- Fetch with a browser User-Agent; titles are in CDATA. Skipped: Naver API HUB (needs NCP card signup), Currents.
- Yonhap Infomax (연합인포맥스, markets/FX/bonds; headlines+links only):
  - All articles: https://news.einfomax.co.kr/rss/allArticle.xml
  - Most read: https://news.einfomax.co.kr/rss/clickTop.xml
  - (Terminal/data API is paid; not used.)
- Overseas (keyless, verified 2026-11-10):
  - CNBC Top News: https://www.cnbc.com/id/100003114/device/rss/rss.html
  - CNBC Economy: https://www.cnbc.com/id/10000664/device/rss/rss.html
  - Federal Reserve press: https://www.federalreserve.gov/feeds/press_all.xml
  - SEC press releases: https://www.sec.gov/news/pressreleases.rss (send a User-Agent with contact info)
- Google News RSS (keyless, unofficial; don't poll often, a few times/day is fine; links go via Google redirect):
  - Reuters markets: https://news.google.com/rss/search?q=site:reuters.com+markets&hl=en-US&gl=US&ceid=US:en
  - Reuters by ticker/company: https://news.google.com/rss/search?q=site:reuters.com+Tesla&hl=en-US&gl=US&ceid=US:en
  - Any topic EN: https://news.google.com/rss/search?q=<URL-encoded query>&hl=en-US&gl=US&ceid=US:en
  - Any topic KR: https://news.google.com/rss/search?q=<query>&hl=ko&gl=KR&ceid=KR:ko
  - Add when:1d to the query for last 24h only.
  - Google News full topic feeds (Robin approved all of Google News, not just Reuters):
    - Business EN: https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=en-US&gl=US&ceid=US:en
    - Business KR: https://news.google.com/rss/headlines/section/topic/BUSINESS?hl=ko&gl=KR&ceid=KR:ko
    - Technology EN: https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=en-US&gl=US&ceid=US:en
    - Top KR: https://news.google.com/rss?hl=ko&gl=KR&ceid=KR:ko
    - Plus the search pattern above for any ticker/topic (no site: filter needed).

## Firecrawl (web scrape, added 2026-11-11)
- CLI `firecrawl` (npm firecrawl-cli), key env FIRECRAWL_API_KEY. Free plan: 1,000 credits/month, 2 concurrent, ~10 req/min, no rollover.
- Cost: scrape 1/page, search 2/10 results, map 1, monitor 1/page/check, JSON format +4.
- Use only when RSS/API can't cover a page. Output to /workspace/.firecrawl/ with -o.
- Fallback crawler: keyless Jina Reader (`curl https://r.jina.ai/<url>`), rate-limited. Wrapper `scripts/scrape.sh <url> [out]` tries Firecrawl then Jina automatically.

## Earnings call transcripts (added 2026-11-12)
- Alpha Vantage free: `curl "https://www.alphavantage.co/query?function=EARNINGS_CALL_TRANSCRIPT&symbol=AAPL&quarter=2026Q3&apikey=$ALPHAVANTAGE_API_KEY"` (speaker JSON, 25 calls/day shared). FMP/Finnhub transcripts = paid only.

## POLITICO RSS (keyless, added 2026-11-14; no public API)
- Politics: https://rss.politico.com/politics-news.xml
- Congress: https://rss.politico.com/congress.xml
- Defense: https://rss.politico.com/defense.xml
- Energy: https://rss.politico.com/energy.xml
- POLITICO Europe: https://www.politico.eu/feed/
- (economy.xml is stale, last item 2026-10-22; skip.) Many articles are paywalled (Pro); use feed summary.
