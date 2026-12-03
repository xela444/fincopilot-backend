import os
from datetime import date, timedelta
import requests
from dotenv import load_dotenv

load_dotenv()

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "").strip()
BASE_URL = "https://finnhub.io/api/v1"


def _get_quote(symbol: str) -> dict:
    if not FINNHUB_API_KEY:
        return {"symbol": symbol, "price": None, "change_pct": None, "source": "fallback"}
    try:
        r = requests.get(
            f"{BASE_URL}/quote",
            params={"symbol": symbol, "token": FINNHUB_API_KEY},
            timeout=15,
        )
        r.raise_for_status()
        data = r.json()
        price = data.get("c")
        dp = data.get("dp")
        if price and price > 0:
            return {
                "symbol": symbol,
                "price": round(float(price), 2),
                "change_pct": round(float(dp), 2) if dp is not None else 0.0,
                "source": "finnhub",
            }
    except Exception as exc:
        print(f"[collector] Avviso quote {symbol}: {exc}")
    return {"symbol": symbol, "price": None, "change_pct": None, "source": "fallback"}


def _get_news(limit: int = 8) -> list[dict]:
    if not FINNHUB_API_KEY:
        return []
    today = date.today().isoformat()
    week_ago = (date.today() - timedelta(days=5)).isoformat()
    try:
        r = requests.get(
            f"{BASE_URL}/news",
            params={"category": "general", "from": week_ago, "to": today, "token": FINNHUB_API_KEY},
            timeout=15,
        )
        r.raise_for_status()
        items = r.json() if isinstance(r.json(), list) else []
        cleaned = []
        for item in items[:limit]:
            headline = (item.get("headline") or "").strip()
            if headline:
                cleaned.append({
                    "headline": headline,
                    "source": item.get("source") or "Finnhub",
                    "url": item.get("url") or "",
                })
        return cleaned
    except Exception as exc:
        print(f"[collector] Avviso news: {exc}")
        return []


def collect_market_snapshot() -> dict:
    tickers = {
        "sp500_proxy": "SPY",
        "nasdaq_proxy": "QQQ",
        "euro_stoxx_proxy": "FEZ",
        "gold_proxy": "GLD",
        "bonds_proxy": "IEF",
        "vix_proxy": "VIXY",
    }
    metrics = {name: _get_quote(sym) for name, sym in tickers.items()}
    news = _get_news(limit=8)

    return {
        "report_date": date.today().isoformat(),
        "market_metrics": metrics,
        "economic_calendar": [
            {"event": "Monitoraggio tassi BCE & Fed", "impact": "Medio-Alto"},
            {"event": "Dati inflazione e occupazione principali economie", "impact": "Alto"},
        ],
        "filtered_news": news,
    }