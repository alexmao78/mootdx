# -*- coding: utf-8 -*-
"""
fetch_quote.py — 用 easy_tdx(MAC 协议) 拉取 A 股实时报价 + 日K(前复权)。

背景（2026-12 诊断结论）：
  2026-07 起通达信服务器对旧"标准协议"(mootdx/pytdx 用的 7709 命令集)降级：
  行情类命令 bars/quotes/transaction 静默返回空壳，列表/财务类(stocks/xdxr/finance)
  仍正常。上游已确认：mootdx/mootdx#157、simonlin1212/a-stock-data#52、
  HKUDS/Vibe-Trading#1729。换服务器无效（10/10 全空，家宽与云一致）。
  easy_tdx 的 MacClient 实现 MAC 新协议，同端口同服务器可正常取数。

用法:
  python fetch_quote.py                # 默认柳钢股份 601003，140 日K
  python fetch_quote.py 600519         # 指定代码（6/9/5 开头→沪，其余→深）
  python fetch_quote.py 601003 --days 250 --csv my.csv --no-kline
"""
import argparse
import sys

import pandas as pd
from easy_tdx import Adjust, MacClient, Market, Period

sys.stdout.reconfigure(encoding="utf-8")


def detect_market(symbol: str) -> Market:
    s = symbol.strip().upper()
    if s.startswith(("6", "9", "5")):
        return Market.SH
    return Market.SZ


def print_quote(df: pd.DataFrame) -> None:
    row = df.iloc[0]
    keys = [
        ("name", "名称"), ("close", "现价"), ("pre_close", "昨收"),
        ("open", "今开"), ("high", "最高"), ("low", "最低"),
        ("vol", "成交量(手)"), ("amount", "成交额(元)"),
        ("vol_ratio", "量比"), ("turnover", "换手率%"),
        ("total_market_cap_ab", "总市值(元)"), ("net_assets", "每股净资产"),
        ("pe_static", "PE(静)"), ("pe_dynamic", "PE(动)"),
        ("buy_price_limit", "涨停价"), ("sell_price_limit", "跌停价"),
        ("main_net_amount", "主力净额(元)"),
    ]
    for k, label in keys:
        if k in df.columns:
            v = row[k]
            if isinstance(v, float):
                v = round(v, 4)
            print(f"  {label:<8}: {v}")


def print_technicals(df: pd.DataFrame) -> None:
    c = df["close"]
    last = c.iloc[-1]
    print(f"\n  --- 技术面（截至 {df['datetime'].iloc[-1]}，前复权）---")
    for n in (5, 20, 60):
        if len(c) >= n:
            ma = c.tail(n).mean()
            pos = "上方" if last >= ma else "下方"
            print(f"  MA{n:<3} = {ma:.3f}  现价在其{pos}")
    win = df.tail(20)
    print(f"  20日区间: {win['low'].min():.2f} ~ {win['high'].max():.2f}")
    v = df["vol"]
    print(f"  量能: 5日均量/20日均量 = {v.tail(5).mean() / v.tail(20).mean():.2f}")
    hi90, lo90 = df.tail(90)["high"].max(), df.tail(90)["low"].min()
    print(f"  90日高低: {hi90:.2f} / {lo90:.2f}")


def main() -> None:
    ap = argparse.ArgumentParser(description="easy_tdx 行情取数")
    ap.add_argument("symbol", nargs="?", default="601003", help="股票代码，默认 601003 柳钢股份")
    ap.add_argument("--days", type=int, default=140, help="日K根数，默认 140")
    ap.add_argument("--csv", default=None, help="K线保存路径，默认 E:/股市/<code>_kline_qfq.csv")
    ap.add_argument("--no-kline", action="store_true", help="只拉报价")
    args = ap.parse_args()

    market = detect_market(args.symbol)
    csv_path = args.csv or f"E:/股市/{args.symbol}_kline_qfq.csv"

    with MacClient.from_best_host() as c:
        print(f"=== {args.symbol}（{'沪' if market == Market.SH else '深'}）实时报价 ===")
        q = c.get_stock_quotes([(market, args.symbol)])
        if q is None or len(q) == 0:
            print("  quotes 为空 —— 服务器未返回数据")
        else:
            print_quote(q)

        if not args.no_kline:
            print(f"\n=== 日K 前复权（{args.days} 根）===")
            df = c.get_stock_kline(market, args.symbol, Period.DAILY, count=args.days, adjust=Adjust.QFQ)
            if df is None or len(df) == 0:
                print("  kline 为空")
                return
            print(f"  共 {len(df)} 根: {df['datetime'].iloc[0]} ~ {df['datetime'].iloc[-1]}")
            print(df.tail(15).to_string(index=False))
            df.to_csv(csv_path, index=False, encoding="utf-8-sig")
            print(f"  已保存 -> {csv_path}")
            print_technicals(df)


if __name__ == "__main__":
    main()
