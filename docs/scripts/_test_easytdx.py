# -*- coding: utf-8 -*-
"""easy_tdx 测试：柳钢股份 601003 日K(前复权) + 实时报价。"""
import sys

sys.stdout.reconfigure(encoding="utf-8")

from easy_tdx import MacClient, Market, Period, Adjust

SYM = "601003"


def main():
    with MacClient.from_best_host() as c:
        print("client host:", getattr(c, "_host", None))

        print("\n=== quotes ===")
        try:
            df = c.get_stock_quotes([(Market.SH, SYM)])
            print(df.T.to_string())
        except Exception as e:
            print("quotes FAIL:", type(e).__name__, e)

        print("\n=== daily kline qfq (last 30 of 140) ===")
        try:
            df = c.get_stock_kline(Market.SH, SYM, Period.DAILY, count=140, adjust=Adjust.QFQ)
            print("rows:", len(df))
            print(df.tail(30).to_string())
            df.to_csv("E:/股市/601003_kline_qfq.csv", index=False, encoding="utf-8-sig")
            print("saved -> E:/股市/601003_kline_qfq.csv")
        except Exception as e:
            print("kline FAIL:", type(e).__name__, e)


main()
