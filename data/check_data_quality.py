#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股数据质量检查脚本
====================
检查数据完整性、缺失值、异常值等

使用方法：
    python check_data_quality.py
"""

import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime

DATA_DIR = Path("/root/.openclaw/workspace/data")
AKSHARE_DB = DATA_DIR / "akshare" / "daily_data.db"


def check_database_exists():
    """检查数据库是否存在"""
    if not AKSHARE_DB.exists():
        print("❌ 数据库不存在")
        print(f"   路径：{AKSHARE_DB}")
        print("   请先运行：python fetch_akshare_data.py")
        return False
    print(f"✅ 数据库存在：{AKSHARE_DB}")
    return True


def check_table_structure():
    """检查表结构"""
    conn = sqlite3.connect(AKSHARE_DB)
    cursor = conn.cursor()
    
    # 获取所有表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print(f"\n📊 数据库表:")
    for table in tables:
        table_name = table[0]
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        print(f"   - {table_name}: {len(columns)} 列")
        for col in columns:
            print(f"     • {col[1]} ({col[2]})")
    
    conn.close()


def check_data_volume():
    """检查数据量"""
    conn = sqlite3.connect(AKSHARE_DB)
    
    # 股票数量
    stock_count = pd.read_sql_query("SELECT COUNT(*) FROM stock_info", conn).iloc[0, 0]
    
    # 数据记录数
    data_count = pd.read_sql_query("SELECT COUNT(*) FROM daily_data", conn).iloc[0, 0]
    
    # 日期范围
    date_range = pd.read_sql_query("""
        SELECT MIN(trade_date) as min_date, MAX(trade_date) as max_date 
        FROM daily_data
    """, conn)
    
    print(f"\n📈 数据量统计:")
    print(f"   股票数量：{stock_count}")
    print(f"   记录总数：{data_count:,}")
    print(f"   日期范围：{date_range['min_date'][0]} 至 {date_range['max_date'][0]}")
    
    # 计算平均每只股票的数据天数
    if stock_count > 0:
        avg_days = data_count / stock_count
        print(f"   平均每只股票：{avg_days:.1f} 天")
    
    conn.close()


def check_missing_values():
    """检查缺失值"""
    conn = sqlite3.connect(AKSHARE_DB)
    
    df = pd.read_sql_query("SELECT * FROM daily_data LIMIT 1000", conn)
    
    print(f"\n🔍 缺失值检查 (抽样 1000 条):")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    
    for col, count in missing.items():
        if count > 0:
            print(f"   ⚠️  {col}: {count} ({missing_pct[col]}%)")
    
    if missing.sum() == 0:
        print("   ✅ 无缺失值")
    
    conn.close()


def check_data_distribution():
    """检查数据分布"""
    conn = sqlite3.connect(AKSHARE_DB)
    
    # 涨跌幅分布
    df = pd.read_sql_query("""
        SELECT pct_change FROM daily_data 
        WHERE pct_change IS NOT NULL
    """, conn)
    
    if len(df) > 0:
        print(f"\n📉 涨跌幅分布:")
        print(f"   最小值：{df['pct_change'].min():.2f}%")
        print(f"   最大值：{df['pct_change'].max():.2f}%")
        print(f"   平均值：{df['pct_change'].mean():.2f}%")
        print(f"   中位数：{df['pct_change'].median():.2f}%")
        
        # 涨跌停统计
        limit_up = (df['pct_change'] >= 9.8).sum()
        limit_down = (df['pct_change'] <= -9.8).sum()
        print(f"   涨停 (≥9.8%): {limit_up} 次")
        print(f"   跌停 (≤-9.8%): {limit_down} 次")
    
    conn.close()


def check_recent_data():
    """检查最近数据"""
    conn = sqlite3.connect(AKSHARE_DB)
    
    # 最近交易日
    recent = pd.read_sql_query("""
        SELECT DISTINCT trade_date FROM daily_data 
        ORDER BY trade_date DESC 
        LIMIT 5
    """, conn)
    
    print(f"\n📅 最近交易日:")
    for date in recent['trade_date']:
        count = pd.read_sql_query("""
            SELECT COUNT(*) FROM daily_data WHERE trade_date = ?
        """, conn, params=[date]).iloc[0, 0]
        print(f"   {date}: {count} 只股票")
    
    conn.close()


def check_stocks_coverage():
    """检查股票覆盖度"""
    conn = sqlite3.connect(AKSHARE_DB)
    
    # 每只股票的数据天数
    coverage = pd.read_sql_query("""
        SELECT stock_code, stock_name, COUNT(*) as days
        FROM daily_data
        GROUP BY stock_code
        ORDER BY days DESC
    """, conn)
    
    print(f"\n📋 股票覆盖度:")
    print(f"   数据最多的股票：{coverage.iloc[0]['stock_code']} ({coverage.iloc[0]['stock_name']}) - {coverage.iloc[0]['days']} 天")
    print(f"   数据最少的股票：{coverage.iloc[-1]['stock_code']} ({coverage.iloc[-1]['stock_name']}) - {coverage.iloc[-1]['days']} 天")
    
    # 数据少于 100 天的股票
    sparse = coverage[coverage['days'] < 100]
    if len(sparse) > 0:
        print(f"   ⚠️  数据少于 100 天的股票：{len(sparse)} 只")
    
    conn.close()


def main():
    print("=" * 60)
    print("🐾 A 股数据质量检查")
    print("=" * 60)
    print(f"📅 检查时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if not check_database_exists():
        return
    
    check_table_structure()
    check_data_volume()
    check_missing_values()
    check_data_distribution()
    check_recent_data()
    check_stocks_coverage()
    
    print("\n" + "=" * 60)
    print("✅ 检查完成")
    print("=" * 60)


if __name__ == "__main__":
    main()
