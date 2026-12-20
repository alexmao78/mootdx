# MooTDX 库使用说明

> **⚠️ 行情取数修复（2026-12）**：2026-07 起通达信 7709"标准协议"的行情类命令（bars / quotes / transaction）静默返回空壳（列表、财务类不受影响），本库 `Quotes.quotes()` / `Quotes.bars()` 因此失效，换服务器无效。完整诊断见 [docs/tdx-degradation-diagnosis.md](docs/tdx-degradation-diagnosis.md)；根目录新增 `fetch_quote.py`（基于 easy_tdx 的 MAC 协议取数）：`python fetch_quote.py 601003`。

## 1. 库简介

MooTDX 是一个用于获取通达信行情数据的 Python 库，支持实时行情、历史数据、财务信息等多种数据类型的获取和分析。

### 主要功能
- **实时行情**：获取沪深两市股票实时行情数据
- **历史数据**：支持K线、分时、分笔成交等历史数据
- **财务数据**：获取公司财务信息
- **本地数据**：读取本地通达信数据文件
- **多市场支持**：支持标准市场和扩展市场

## 2. 安装方法

### 直接使用工作目录中的库
1. 确保 Python 3.7+ 环境
2. 安装依赖包：
   ```bash
   pip install pandas httpx tenacity tqdm
   ```
3. 将 mootdx 目录复制到项目中即可使用

### 依赖包说明
- `pandas`：数据处理
- `httpx`：网络请求
- `tenacity`：重试机制
- `tqdm`：进度条

## 3. 配置说明

### 配置文件
- 配置文件路径：`mootdx/config.json`
- 主要配置项：
  - `SERVER`：服务器列表（沪深行情、扩展市场、股转市场）
  - `BESTIP`：最佳服务器IP
  - `TDXDIR`：本地通达信安装目录

### 配置示例
```json
{
  "SERVER": {
    "HQ": [
      ["北京", "114.80.149.19", 7709],
      ["上海", "180.153.18.170", 7709],
      ...
    ],
    "EX": [
      ["扩展市场", "112.74.214.43", 7727],
      ...
    ],
    "GP": [
      ["股转市场", "117.131.99.171", 7760]
    ]
  },
  "BESTIP": {
    "HQ": ["114.80.149.19", 7709],
    "EX": ["112.74.214.43", 7727],
    "GP": ["117.131.99.171", 7760]
  },
  "TDXDIR": "D:/Programs/TDX"
}
```

## 4. 使用示例

### 4.1 获取实时行情

```python
from mootdx import Quotes

# 创建Quotes实例
q = Quotes.factory()

# 获取单只股票实时行情
data = q.quotes(symbol='000001')
print(data)

# 获取多只股票实时行情
stocks = ['000001', '600219', '601212']
data = q.quotes(symbol=stocks)
print(data)

# 关闭连接
q.close()
```

### 4.2 获取K线数据

```python
from mootdx import Quotes

q = Quotes.factory()

# 获取日K线数据（frequency=9表示日K）
data = q.bars(symbol='000001', frequency=9, start=0, offset=100)
print(data)

# 获取分钟K线数据（frequency=8表示1分钟K）
data = q.bars(symbol='000001', frequency=8, start=0, offset=100)
print(data)

q.close()
```

### 4.3 获取分时数据

```python
from mootdx import Quotes

q = Quotes.factory()

# 获取当天分时数据
data = q.minute(symbol='000001')
print(data)

# 获取历史分时数据
data = q.minutes(symbol='000001', date='20260306')
print(data)

q.close()
```

### 4.4 获取财务信息

```python
from mootdx import Quotes

q = Quotes.factory()

# 获取财务信息
data = q.finance(symbol='000001')
print(data)

q.close()
```

### 4.5 读取本地通达信数据

```python
from mootdx import Reader

# 创建Reader实例，指定通达信安装目录
reader = Reader.factory(market='std', tdxdir='D:/Programs/TDX')

# 读取日线数据
data = reader.daily(symbol='000001')
print(data)

# 读取5分钟线数据
data = reader.minute(symbol='000001', suffix=5)
print(data)
```

## 5. 高级功能

### 5.1 服务器检测

```python
from mootdx.server import bestip

# 检测最佳服务器
bestip(console=True, limit=5, sync=True)
```

### 5.2 数据转换和调整

```python
from mootdx import Quotes

q = Quotes.factory()

# 获取前复权数据
data = q.bars(symbol='000001', frequency=9, start=0, offset=100, adjust='qfq')
print(data)

# 获取后复权数据
data = q.bars(symbol='000001', frequency=9, start=0, offset=100, adjust='hfq')
print(data)

q.close()
```

## 6. 常见问题

### 6.1 连接失败
- 检查网络连接
- 检查服务器列表是否正确
- 尝试运行服务器检测功能

### 6.2 数据获取失败
- 检查股票代码是否正确
- 检查市场是否开盘
- 尝试更换服务器

### 6.3 本地数据读取失败
- 检查通达信安装目录是否正确
- 检查本地数据文件是否存在
- 确保通达信已下载相关数据

## 7. 注意事项

1. **API限制**：通达信服务器有访问频率限制，请勿过于频繁请求
2. **数据延迟**：实时行情可能有一定延迟
3. **权限问题**：某些数据可能需要特定权限才能访问
4. **稳定性**：网络波动可能导致连接不稳定，建议实现重试机制

## 8. 版本信息

- 版本：0.11.7
- 作者：bopo.wang <ibopo@126.com>
- 许可证：MIT

## 9. 联系方式

如有问题或建议，请通过以下方式联系：
- GitHub：https://github.com/mootdx/mootdx
- Email：ibopo@126.com
