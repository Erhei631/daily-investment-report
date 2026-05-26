from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from urllib.request import Request, urlopen

UTC8 = timezone(timedelta(hours=8))


@dataclass
class AssetConfig:
    key: str
    name: str
    ticker: str
    market: str
    quote_sources: list[str]
    news_sources: list[str]
    drivers: list[str]


ASSETS = [
    AssetConfig("btc", "比特币", "bitcoin", "crypto", ["CoinGecko", "Binance"], ["CoinDesk", "The Block", "新浪财经"], ["美元指数", "美债收益率", "纳指"]),
    AssetConfig("gold", "黄金", "XAU", "metal", ["LBMA", "ICE", "上海黄金交易所"], ["World Gold Council", "Reuters", "新浪财经"], ["USD/CNY", "实际利率", "央行购金"]),
    AssetConfig("chip_cn", "国产芯片", "159995", "cn_etf", ["AKShare", "东方财富"], ["东方财富", "财联社", "公司公告"], ["中证半导 931865", "申万行业", "国家统计局"]),
]


def safe_get(url: str, params: dict[str, Any] | None = None) -> Any:
    try:
        query = f"?{urlencode(params)}" if params else ""
        req = Request(f"{url}{query}", headers={"User-Agent": "daily-investment-report/1.0"})
        with urlopen(req, timeout=12) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def fetch_btc() -> dict[str, Any]:
    data = safe_get("https://api.coingecko.com/api/v3/coins/markets", {"vs_currency": "usd", "ids": "bitcoin", "price_change_percentage": "7d,30d"})
    if not data:
        return {"error": "CoinGecko 获取失败"}
    d = data[0]
    return {"price": d.get("current_price"), "day_change": f"{d.get('price_change_percentage_24h', 0):.2f}%", "week_change": f"{d.get('price_change_percentage_7d_in_currency', 0):.2f}%", "month_change": f"{d.get('price_change_percentage_30d_in_currency', 0):.2f}%", "asof": datetime.now(UTC8).strftime("%Y-%m-%d %H:%M (UTC+8)")}


def fetch_gold() -> dict[str, Any]:
    data = safe_get("https://api.metals.live/v1/spot")
    if not data:
        return {"error": "metals.live 获取失败"}
    gold_point = next((x for x in data if "gold" in x), None)
    if not gold_point:
        return {"error": "黄金现货解析失败"}
    return {"price": float(gold_point["gold"]), "day_change": "N/A", "week_change": "N/A", "month_change": "N/A", "asof": datetime.now(UTC8).strftime("%Y-%m-%d %H:%M (UTC+8)")}


def fetch_chip_cn() -> dict[str, Any]:
    data = safe_get("https://push2.eastmoney.com/api/qt/stock/get", {"secid": "0.159995", "fields": "f43,f170,f169,f58"})
    if not data or "data" not in data or not data["data"]:
        return {"error": "东方财富行情获取失败"}
    d = data["data"]
    return {"price": (d.get("f43") or 0) / 1000, "day_change": f"{(d.get('f170') or 0) / 100:.2f}%", "week_change": "N/A", "month_change": "N/A", "asof": datetime.now(UTC8).strftime("%Y-%m-%d %H:%M (UTC+8)")}


def fetch_snapshot(asset: AssetConfig) -> dict[str, Any]:
    payload = fetch_btc() if asset.key == "btc" else fetch_gold() if asset.key == "gold" else fetch_chip_cn()
    payload.update({"name": asset.name, "ticker": asset.ticker, "quote_sources": asset.quote_sources, "news_sources": asset.news_sources, "drivers": asset.drivers})
    return payload


def build_report(rows: list[dict[str, Any]]) -> str:
    now = datetime.now(UTC8).strftime("%Y-%m-%d %H:%M (UTC+8)")
    lines = ["# 每日投资跟踪日报", "", f"生成时间：{now}", "", "## 1) 今日总览", ""]
    for row in rows:
        dc = str(row.get("day_change", "N/A"))
        status = "🔴" if dc.startswith("-") else "🟢"
        lines.append(f"- {status} **{row['name']}**：现价 {row.get('price', 'N/A')}，日涨跌 {dc}")

    lines.extend(["", "## 2) 价格卡片", ""])
    for row in rows:
        lines.extend([f"### {row['name']}（{row['ticker']}）", f"- 当前价：{row.get('price', 'N/A')}", f"- 日涨跌：{row.get('day_change', 'N/A')}", f"- 7日涨跌：{row.get('week_change', 'N/A')}", f"- 30日涨跌：{row.get('month_change', 'N/A')}", f"- 数据时间：{row.get('asof', 'N/A')}", f"- 行情源：{', '.join(row['quote_sources'])}", f"- 新闻源：{', '.join(row['news_sources'])}", ""])

    lines.extend(["## 3) 驱动因素", ""])
    for row in rows:
        lines.append(f"- **{row['name']}**：{', '.join(row['drivers'])}")
    lines.extend(["", "## 4) 今日事件", "", "- 政策 / 财报 / ETF 资金流 / 出口管制 / 央行讲话（需人工补充）", "", "## 5) AI 摘要（规则模板）", "", "今天为什么涨/跌：结合上面的日涨跌与驱动因素判断。", "我需要关注什么：若波动大于阈值（BTC ±5%，其余 ±2%）则重点跟踪。"])
    return "\n".join(lines)


def main() -> None:
    rows = [fetch_snapshot(asset) for asset in ASSETS]
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    out = report_dir / f"report-{datetime.now(UTC8).strftime('%Y-%m-%d')}.md"
    out.write_text(build_report(rows), encoding="utf-8")
    print(f"日报已生成：{out}")


if __name__ == "__main__":
    main()
