# A 股数据文档

> 🐾 数据爪整理 | 最后更新：2026-03-01

## 📊 数据来源

### 1. AkShare (推荐)

**官网**: https://akshare.akfamily.xyz/

**特点**:
- ✅ 完全免费，无需注册
- ✅ 开源项目，数据源透明
- ✅ 安装简单：`pip install akshare`
- ⚠️ 数据来自公开网站抓取，稳定性依赖源站

**数据范围**:
- 沪深京 A 股
- 历史日线数据 (1990 年至今)
- 前复权/后复权/不复权可选

**主要接口**:
```python
import akshare as ak

# 获取股票列表
stock_list = ak.stock_info_a_code_name()

# 获取历史日线数据
df = ak.stock_zh_a_hist(
    symbol="000001",      # 股票代码
    period="daily",       # 周期：daily/weekly/monthly
    start_date="20230101", # 开始日期
    end_date="20260301",   # 结束日期
    adjust="qfq"          # 复权：qfq(前复权)/hfq(后复权)/''(不复权)
)
```

---

### 2. 聚宽 JQData

**官网**: https://www.joinquant.com/

**特点**:
- ✅ 专业量化数据，质量高
- ✅ 提供估值、财务等丰富数据
- ⚠️ 需要注册账号 (瓜瓜账号：19923235899)
- ⚠️ 免费版有限流 (每分钟 10 次请求)

**数据范围**:
- A 股、港股、美股
- 历史行情、财务数据、估值数据
- 基金、期货、期权等

**主要接口**:
```python
from jqdatasdk import auth, get_price, get_all_securities

# 登录
auth("19923235899", "password")

# 获取股票列表
securities = get_all_securities(['stock'])

# 获取历史行情
df = get_price(
    "000001.XSHE",        # 股票代码 (需带交易所后缀)
    start_date="2023-01-01",
    end_date="2026-03-01",
    frequency="daily",
    fields=["open", "close", "high", "low", "volume", "money"]
)
```

---

## 📁 数据存储结构

### 目录结构

```
/root/.openclaw/workspace/data/
├── akshare/                    # AkShare 数据
│   ├── stock_list.csv          # 股票列表
│   └── daily_data.db           # SQLite 数据库 (日线数据)
├── joinquant/                  # 聚宽数据
│   ├── stock_list.csv          # 股票列表
│   ├── .auth.json              # 认证信息 (权限 600)
│   └── daily_data.db           # SQLite 数据库
├── fetch_akshare_data.py       # AkShare 获取脚本
├── fetch_joinquant_data.py     # 聚宽获取脚本
└── update_data.py              # 增量更新脚本
```

---

## 📋 数据字段说明

### 股票列表 (stock_list.csv)

| 字段 | 说明 | 示例 |
|------|------|------|
| code | 股票代码 | 000001 |
| name | 股票名称 | 平安银行 |
| market | 市场 | SH(上证)/SZ(深证)/BJ(北证) |
| start_date | 上市日期 | 1991-04-03 |
| end_date | 退市日期 (未退市为空) | |
| market_cap | 总市值 (元) | 1.5e11 |
| circulating_market_cap | 流通市值 (元) | 1.2e11 |
| pe_ratio | 市盈率 (TTM) | 8.5 |
| pb_ratio | 市净率 | 0.9 |
| update_time | 更新时间 | 2026-03-01 12:00:00 |

---

### 日线数据 (daily_data)

| 字段 | 说明 | 示例 |
|------|------|------|
| stock_code | 股票代码 | 000001 |
| stock_name | 股票名称 | 平安银行 |
| trade_date | 交易日期 | 2026-02-28 |
| open | 开盘价 | 12.50 |
| close | 收盘价 | 12.80 |
| high | 最高价 | 13.00 |
| low | 最低价 | 12.40 |
| volume | 成交量 (股) | 15000000 |
| turnover | 成交额 (元) | 192000000 |
| amplitude | 振幅 (%) | 4.8 |
| pct_change | 涨跌幅 (%) | 2.4 |
| price_change | 涨跌额 (元) | 0.30 |
| turnover_rate | 换手率 (%) | 1.2 |
| fetch_time | 获取时间 | 2026-03-01 12:00:00 |

**聚宽特有字段**:
| 字段 | 说明 |
|------|------|
| factor | 复权因子 |

---

## 🔧 使用方法

### 首次安装

```bash
# 1. 安装依赖
pip install akshare pandas sqlalchemy --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple

# (可选) 使用聚宽
pip install jqdatasdk --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 获取数据

```bash
# 方式 1: AkShare (推荐，无需登录)
cd /root/.openclaw/workspace/data
python fetch_akshare_data.py

# 方式 2: 聚宽 (需要账号密码)
python fetch_joinquant_data.py
```

**运行提示**:
- 首次运行会询问获取模式：
  - `1` = 测试模式 (获取 10 只股票，约 1 分钟)
  - `2` = 全量模式 (获取全部股票，约 2-4 小时)

### 增量更新

```bash
# 更新 AkShare 数据 (获取最新交易日数据)
python update_data.py --source akshare

# 更新聚宽数据
python update_data.py --source joinquant
```

---

## 📅 建议更新频率

| 数据类型 | 建议频率 | 说明 |
|----------|----------|------|
| 日线数据 | 每个交易日 15:30 后 | A 股收盘后更新 |
| 股票列表 | 每周一次 | 新股上市较少 |
| 估值数据 | 每日一次 | 市值随价格变动 |

### Cron 定时任务示例

```bash
# 每个交易日 15:30 更新数据
30 15 * * 1-5 cd /root/.openclaw/workspace/data && python update_data.py --source akshare

# 每周日更新股票列表
0 10 * * 0 cd /root/.openclaw/workspace/data && python fetch_akshare_data.py
```

---

## 🔍 数据查询示例

### Python 查询

```python
import sqlite3
import pandas as pd

# 连接数据库
conn = sqlite3.connect("/root/.openclaw/workspace/data/akshare/daily_data.db")

# 查询单只股票最近数据
df = pd.read_sql_query("""
    SELECT * FROM daily_data 
    WHERE stock_code = '000001' 
    ORDER BY trade_date DESC 
    LIMIT 30
""", conn)

# 查询所有股票最新交易日数据
df = pd.read_sql_query("""
    SELECT t1.* FROM daily_data t1
    INNER JOIN (
        SELECT stock_code, MAX(trade_date) as max_date 
        FROM daily_data 
        GROUP BY stock_code
    ) t2 ON t1.stock_code = t2.stock_code AND t1.trade_date = t2.max_date
""", conn)

conn.close()
```

### SQL 查询

```bash
sqlite3 /root/.openclaw/workspace/data/akshare/daily_data.db

# 查看表
.tables

# 查看股票数量
SELECT COUNT(*) FROM stock_info;

# 查看数据日期范围
SELECT MIN(trade_date), MAX(trade_date) FROM daily_data;

# 查看某只股票数据
SELECT * FROM daily_data WHERE stock_code = '000001' LIMIT 10;
```

---

## ⚠️ 注意事项

### AkShare

1. **网络依赖**: 数据来自网站抓取，需要稳定网络
2. **反爬限制**: 频繁请求可能被限流，脚本已添加延时
3. **数据准确性**: 建议与官方数据交叉验证

### 聚宽

1. **账号安全**: `.auth.json` 文件权限已设为 600，勿泄露
2. **请求限制**: 免费版每分钟 10 次，脚本已做限流处理
3. **数据权限**: 部分高级数据需要付费

### 通用

1. **磁盘空间**: 全量 A 股数据约 2-5GB (3 年日线)
2. **数据备份**: 定期备份 `data/` 目录
3. **复权处理**: 默认使用前复权，适合回测；不复权适合分析实际价格

---

## 📞 问题排查

### 常见问题

**Q: 导入 akshare 失败**
```bash
pip install akshare --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**Q: 聚宽登录失败**
- 检查账号密码是否正确
- 删除 `.auth.json` 重新输入
- 确认账号已激活 (聚宽官网登录一次)

**Q: 数据获取超时**
- 检查网络连接
- 减少单次获取股票数量
- 避开网络高峰期

**Q: 数据库锁定**
- 关闭其他正在访问数据库的程序
- 重启 Python 进程

---

## 📝 更新日志

| 日期 | 版本 | 说明 |
|------|------|------|
| 2026-03-01 | v1.0 | 初始版本，支持 AkShare 和聚宽 |

---

## 🔗 相关链接

- [AKShare 文档](https://akshare.akfamily.xyz/)
- [聚宽文档](https://www.joinquant.com/help)
- [SQLite 文档](https://www.sqlite.org/docs.html)
- [Pandas 文档](https://pandas.pydata.org/docs/)

---

_🐾 数据爪整理 | 有问题随时联系瓜瓜_
