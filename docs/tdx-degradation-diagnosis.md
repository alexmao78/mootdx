# 通达信协议降级诊断与修复（2026-12）

## 结论速览

2026-07 起，通达信行情服务器（7709 端口"标准协议"命令集）对**行情类命令**静默降级：
连接与应答正常，但数据体为空壳——`quotes` 应答仅 4 字节（`01 <market> 00 00`），
`bars` 应答头声称有记录（如 800 条）却无正文。

- **未受影响**：stocks / count / finance / xdxr / minute 等列表、财务类命令仍正常。
- **与服务器无关**：config.json 全部 38 台 HQ 服务器逐台实测全部 BAD；家宽与云主机表现一致。换服务器、重连、改端口均无效。
- **上游佐证**：mootdx/mootdx#157、simonlin1212/a-stock-data#43/#48/#52、HKUDS/Vibe-Trading#1729、simonlin1212/TradingAgents-astock#98。
- **恢复路径**：同端口 7709 的服务器同时讲 **MAC 新协议**。`easy_tdx`（clong365/easy_tdx，MIT，v1.1.0）的 `MacClient` 可正常取报价与 K 线。

## 实测对照

| 命令 | 旧标准协议（mootdx/pytdx） | MAC 协议（easy_tdx MacClient） |
| --- | --- | --- |
| quotes 实时报价 | 空壳（4 字节应答） | ✅ 完整（价格/量比/换手/PE/主力净额…） |
| bars 日K | 空壳（头声称 800 条，无正文） | ✅ 完整（140 根前复权日K） |
| transaction 分笔 | 空壳 | 同源协议，随行情类一并降级 |
| stocks/count/finance/xdxr/minute | ✅ 正常 | —（无需切换） |

字节级探针（`docs/scripts/_raw_probe.py`，6 台服务器 × count/quotes/bars/idx_bars/minute）：
`count` 返回正常（`b1cb` 头 + 长度），`quotes`/`bars`/`idx_bars`/`minute` 均为空壳或短应答。
全服扫描（`docs/scripts/_scan_servers.py`）：38/38 BAD，GOOD = []。

## 修复：fetch_quote.py（本仓库根目录）

```bash
pip install easy_tdx pandas   # 无 PyPI 环境可从 zipball 源码安装
python fetch_quote.py 601003             # 报价 + 140 根日K(前复权) → CSV + 技术面摘要
python fetch_quote.py 600519 --no-kline  # 只拉报价
```

核心用法（`MacClient.from_best_host()` 自动择host，实测连 121.36.248.138）：

```python
from easy_tdx import Adjust, MacClient, Market, Period

with MacClient.from_best_host() as c:
    quotes = c.get_stock_quotes([(Market.SH, "601003")])
    kline = c.get_stock_kline(Market.SH, "601003", Period.DAILY, count=140, adjust=Adjust.QFQ)
```

验证（2026-12-18 收盘，柳钢股份 601003）：报价与腾讯行情一致；K 线 140 根
（2026-05-28 ~ 2026-12-18，前复权），落盘 `601003_kline_qfq.csv`。
市场判定：代码 6/9/5 开头 → SH，其余 → SZ。

## 附：诊断脚本索引（docs/scripts/）

| 脚本 | 用途 |
| --- | --- |
| `_scan_servers.py` | 遍历 config.json 全部 HQ 服务器，逐台实测 count/quotes/bars，找可用节点（结果：全 BAD） |
| `_raw_probe.py` | 裸字节探针：直接看服务器对 count/quotes/bars/idx_bars/minute 的真实返回字节 |
| `_test_easytdx.py` | easy_tdx MacClient 验证脚本（quotes + K线，修复证明） |
