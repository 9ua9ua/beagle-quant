# A 股数据 - 快速上手指南

> 🐾 5 分钟开始使用

## 🚀 快速开始

### 1️⃣ 安装依赖 (1 分钟)

```bash
pip install akshare pandas sqlalchemy -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 2️⃣ 获取数据 (测试模式 1 分钟)

```bash
cd /root/.openclaw/workspace/data
python fetch_akshare_data.py
# 选择 1 (测试 10 只股票)
```

### 3️⃣ 查看数据

```bash
# 查看股票列表
head data/akshare/stock_list.csv

# 或用 Python 查询
python -c "
import sqlite3, pandas as pd
conn = sqlite3.connect('data/akshare/daily_data.db')
df = pd.read_sql('SELECT * FROM daily_data LIMIT 10', conn)
print(df)
"
```

---

## 📊 常用查询代码

### 获取某只股票最近 30 天数据

```python
import sqlite3
import pandas as pd

conn = sqlite3.connect("/root/.openclaw/workspace/data/akshare/daily_data.db")

df = pd.read_sql("""
    SELECT trade_date, open, close, high, low, volume, pct_change
    FROM daily_data 
    WHERE stock_code = '000001'
    ORDER BY trade_date DESC
    LIMIT 30
""", conn)

print(df)
conn.close()
```

### 获取所有股票最新收盘价

```python
df = pd.read_sql("""
    SELECT t1.stock_code, t1.stock_name, t1.trade_date, t1.close, t1.pct_change
    FROM daily_data t1
    INNER JOIN (
        SELECT stock_code, MAX(trade_date) as max_date 
        FROM daily_data 
        GROUP BY stock_code
    ) t2 ON t1.stock_code = t2.stock_code AND t1.trade_date = t2.max_date
    ORDER BY t1.pct_change DESC
""", conn)

print(df.head(20))  # 涨幅前 20
```

### 计算移动平均线

```python
df = pd.read_sql("""
    SELECT trade_date, close
    FROM daily_data 
    WHERE stock_code = '000001'
    ORDER BY trade_date
""", conn)

df['MA5'] = df['close'].rolling(5).mean()
df['MA20'] = df['close'].rolling(20).mean()

print(df.tail(10))
```

---

## 🔄 日常更新

每个交易日收盘后 (15:30 后) 运行:

```bash
cd /root/.openclaw/workspace/data
python update_data.py --source akshare
```

---

## 📁 文件说明

| 文件 | 用途 |
|------|------|
| `fetch_akshare_data.py` | 首次获取数据 |
| `update_data.py` | 增量更新 |
| `akshare/stock_list.csv` | 股票列表 |
| `akshare/daily_data.db` | 日线数据库 |
| `README.md` | 详细文档 |

---

## 💡 提示

- **测试先行**: 首次运行先用测试模式 (10 只股票)
- **全量耗时**: 全部 A 股约 5000 只，需 2-4 小时
- **定期更新**: 建议每个交易日更新一次
- **数据备份**: 定期复制 `data/` 目录

---

## ❓ 遇到问题？

1. 查看详细文档：`cat README.md`
2. 检查 Python 版本：`python --version` (需要 3.8+)
3. 重新安装依赖：`pip install akshare --upgrade`

---

_🐾 数据爪整理 | 2026-03-01_
