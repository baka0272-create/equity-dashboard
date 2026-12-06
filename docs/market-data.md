# Market data sources

API keys must come from environment variables only. Never commit or print them. See `.env.example` for the variable names.

## Quotes, fundamentals, and macro

- **Finnhub** (`FINNHUB_API_KEY`) — quotes, earnings calendar, news
- **FRED** (`FRED_API_KEY`) — macro series (for example DGS10, CPIAUCSL, UNRATE)
- **Financial Modeling Prep** (`FMP_API_KEY`) — `/stable/` endpoints; free-plan coverage varies by ticker
- **Alpha Vantage** (`ALPHAVANTAGE_API_KEY`) — quotes, daily time series, and earnings-call transcripts
- **SEC EDGAR** — no key; send a descriptive User-Agent header
- **yfinance** — unofficial Python library, no key
- **ECOS** (Bank of Korea, `ECOS_API_KEY`) — Korean macro and FX series
- **Tiingo** (`TIINGO_API_KEY`) — end-of-day prices
- **Alpaca** (`ALPACA_API_KEY_ID`, `ALPACA_API_SECRET`) — market data only; this project does not place orders
- **Marketaux** (`MARKETAUX_API_KEY`) — ticker news and sentiment

## News RSS (no API key)

Use headline and link only. Fetch with a descriptive User-Agent.

- Yonhap: https://www.yna.co.kr/rss/economy.xml , https://www.yna.co.kr/rss/news.xml , https://en.yna.co.kr/RSS/economy-finance.xml
- Yonhap Infomax: https://news.einfomax.co.kr/rss/allArticle.xml , https://news.einfomax.co.kr/rss/clickTop.xml
- PR Newswire: https://www.prnewswire.com/rss/news-releases-list.rss , https://www.prnewswire.com/rss/financial-services-latest-news/financial-services-latest-news-list.rss
- CNBC: https://www.cnbc.com/id/100003114/device/rss/rss.html , https://www.cnbc.com/id/10000664/device/rss/rss.html
- Federal Reserve press: https://www.federalreserve.gov/feeds/press_all.xml
- SEC press releases: https://www.sec.gov/news/pressreleases.rss
- Google News RSS (search or topic feeds, unofficial): https://news.google.com/rss
- POLITICO: https://rss.politico.com/politics-news.xml , https://rss.politico.com/congress.xml , https://rss.politico.com/defense.xml , https://rss.politico.com/energy.xml , https://www.politico.eu/feed/

## Page fetch fallback

`scripts/scrape.sh <url> [out]` tries Firecrawl (`FIRECRAWL_API_KEY`) and, if that is unavailable, the keyless Jina Reader (`https://r.jina.ai/<url>`). Use this only when RSS or a market API cannot cover a page.
