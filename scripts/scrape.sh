#!/usr/bin/env bash
# Usage: scrape.sh <url> [outfile]. Firecrawl first; falls back to keyless Jina Reader if Firecrawl fails (e.g. credits exhausted).
url="$1"; out="${2:-./.cache/scrape/$(echo "$url" | sed 's#https\?://##; s#[^A-Za-z0-9._-]#_#g' | cut -c1-80).md}"
mkdir -p "$(dirname "$out")"
if firecrawl scrape "$url" -o "$out" >/dev/null 2>&1 && [ -s "$out" ]; then echo "firecrawl $out"; exit 0; fi
code=$(curl -s -o "$out" -w "%{http_code}" "https://r.jina.ai/$url")
[ "$code" = 200 ] && [ -s "$out" ] && { echo "jina $out"; exit 0; }
echo "failed (jina $code)" >&2; exit 1
