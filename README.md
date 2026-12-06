# Equity Dashboard (한국어 finviz 스타일)

개인 열람용 한국어 주식 대시보드 프로토타입입니다. 리타 스키터 모닝 데일리를 이 화면으로 발전시키는 것이 목표입니다.

A personal-use, Korean-language finviz-style market dashboard prototype. The Rita Skeeter morning briefing is meant to evolve into this UI.

## 프로토타입 상태 / Prototype status

메인 페이지(`index.html`, GitHub Pages용)는 Google Gemini로 만든 단일 HTML 장전 브리핑 화면을 다듬어 넣을 예정입니다. **지금 이 저장소에는 아직 `index.html`이 없습니다.** (공유 링크·채팅본을 이 환경에서 안전하게 읽지 못해, 예시 티커로 정리한 뒤에 추가해야 합니다.)

The main page was prototyped with Gemini as a single-file HTML “MORNING MARKET BRIEFING” and is being cleaned up (real holdings replaced with clearly generic example tickers; prices marked as sample data). It is not in the tree yet.

## 스택 / Stack

- 프론트: 단일 HTML (예정, GitHub Pages)
- 데이터 수집: Python (`data-layer/`, `daily/`)
- 시세: yfinance, Finnhub, FMP, Alpha Vantage, FRED, ECOS, Tiingo 등 **무료/개인 이용 API**. 15분 지연 시세도 가능합니다.
- 뉴스: 키 없는 RSS(연합·인포맥스·CNBC 등). 헤드라인과 링크만 사용합니다.

## 데이터 이용 안내 / Data-source note

**개인 열람용입니다.** 시세는 15분 지연 또는 종가·무료 API를 전제로 합니다. 공개 웹에 실시간·지연 시세를 재배포하려면 거래소·벤더 라이선스가 따로 필요합니다. API 키는 환경 변수만 사용하세요 (`.env.example` 참고).

Personal use only. Quotes are expected to be 15-minute delayed, end-of-day, or other free-tier APIs. Redistributing quotes on a public site needs a separate exchange/vendor license. Keys are read from environment variables only.

예시 보유 종목은 `AAPL`, `MSFT`, `KO`, `JNJ`, `XOM` 등 샘플이며 실제 포트폴리오가 아닙니다.

## 실행 / How to run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill keys locally
python3 data-layer/collect.py
python3 daily/rss.py
python3 daily/idx.py
```

`scripts/scrape.sh <url> [out]` 는 Firecrawl을 쓰고, 안 되면 키 없는 Jina Reader로 넘어갑니다.

## 폴더

- `data-layer/` — 시세 수집·히트맵·공시 스캔 (예시 티커)
- `daily/` — 모닝 브리핑용 RSS·기사 본문·야구 섹션·지수 수집 스크립트 (코드만, 수집된 뉴스는 제외)
- `scripts/` — 페이지 스크레이퍼
- `docs/market-data.md` — 사용 가능한 API·RSS 목록

포함하지 않은 것: 실제 보유 종목·수량, 캐시된 시세/뉴스 JSON, 라이선스 데이터, 제3자 언론사 로고, 내부 브리핑 원문.

## 화면 (index.html)
`index.html`은 Gemini로 프로토타입한 모닝 브리핑 대시보드를 정리한 것입니다. 모든 수치·뉴스·종목은 **예시 데이터**입니다. GitHub Pages로 바로 열 수 있습니다.

The `index.html` front page was prototyped with Gemini and cleaned up; all figures, news and tickers are sample data.
