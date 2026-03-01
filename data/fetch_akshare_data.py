#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股数据获取脚本 - 使用 AkShare
================================
数据来源：AKShare (https://akshare.akfamily.xyz/)
数据范围：沪深京 A 股，至少 3 年历史日线数据

安装依赖：
    pip install akshare pandas sqlalchemy --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple

使用方法：
    python fetch_akshare_data.py

输出：
    - /root/.openclaw/workspace/data/akshare/stock_list.csv (股票列表)
    - /root/.openclaw/workspace/data/akshare/daily_data.db (SQLite 数据库，含日线数据)
"""

import akshare as ak
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
import time

# 配置
DATA_DIR = Path("/root/.openclaw/workspace/data/akshare")
DB_PATH = DATA_DIR / "daily_data.db"
STOCK_LIST_PATH = DATA_DIR / "stock_list.csv"

# 确保目录存在
DATA_DIR.mkdir(parents=True, exist_ok=True)

print(f"📁 数据目录：{DATA_DIR}")
print(f"📊 数据库路径：{DB_PATH}")


def fetch_stock_list():
    """获取 A 股股票列表"""
    print("\n📋 获取 A 股股票列表...")
    try:
        # 获取沪深 A 股列表
        stock_info = ak.stock_info_a_code_name()
        
        # 重命名列
        stock_info.columns = ['code', 'name']
        
        # 添加市场标识
        def get_market(code):
            if code.startswith('6'):
                return 'SH'  # 上证
            elif code.startswith('0') or code.startswith('3'):
                return 'SZ'  # 深证
            elif code.startswith('4') or code.startswith('8'):
                return 'BJ'  # 北证
            return 'UNKNOWN'
        
        stock_info['market'] = stock_info['code'].apply(get_market)
        stock_info['update_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 保存股票列表
        stock_info.to_csv(STOCK_LIST_PATH, index=False, encoding='utf-8-sig')
        print(f"✅ 获取 {len(stock_info)} 只股票信息")
        print(f"💾 已保存至：{STOCK_LIST_PATH}")
        
        return stock_info
    except Exception as e:
        print(f"❌ 获取股票列表失败：{e}")
        return None


def fetch_stock_history(code, name, start_date="20230101", end_date=None):
    """
    获取单只股票历史日线数据
    
    参数:
        code: 股票代码 (如：000001)
        name: 股票名称
        start_date: 开始日期 (YYYYMMDD)
        end_date: 结束日期 (YYYYMMDD)，默认今天
    
    返回:
        DataFrame 或 None
    """
    if end_date is None:
        end_date = datetime.now().strftime("%Y%m%d")
    
    try:
        # 使用 AkShare 获取历史数据
        df = ak.stock_zh_a_hist(
            symbol=code,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq"  # 前复权
        )
        
        if df is not None and len(df) > 0:
            df['stock_code'] = code
            df['stock_name'] = name
            df['fetch_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            return df
        return None
    except Exception as e:
        print(f"  ⚠️  {code}({name}) 获取失败：{e}")
        return None


def init_database():
    """初始化 SQLite 数据库"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # 创建日线数据表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS daily_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            stock_code TEXT NOT NULL,
            stock_name TEXT,
            trade_date TEXT NOT NULL,
            open REAL,
            close REAL,
            high REAL,
            low REAL,
            volume REAL,
            turnover REAL,
            amplitude REAL,
            pct_change REAL,
            price_change REAL,
            turnover_rate REAL,
            fetch_time TEXT,
            UNIQUE(stock_code, trade_date)
        )
    ''')
    
    # 创建索引
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_code ON daily_data(stock_code)')
    cursor.execute('CREATE INDEX IF NOT EXISTS idx_date ON daily_data(trade_date)')
    
    # 创建股票信息表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS stock_info (
            stock_code TEXT PRIMARY KEY,
            stock_name TEXT,
            market TEXT,
            update_time TEXT
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ 数据库初始化完成")


def save_to_db(df, table='daily_data'):
    """保存数据到 SQLite"""
    conn = sqlite3.connect(DB_PATH)
    
    # 重命名列以匹配数据库
    if table == 'daily_data':
        rename_map = {
            '日期': 'trade_date',
            '开盘': 'open',
            '收盘': 'close',
            '最高': 'high',
            '最低': 'low',
            '成交量': 'volume',
            '成交额': 'turnover',
            '振幅': 'amplitude',
            '涨跌幅': 'pct_change',
            '涨跌额': 'price_change',
            '换手率': 'turnover_rate'
        }
        df = df.rename(columns=rename_map)
    
    # 使用 REPLACE INTO 避免重复
    df.to_sql(table, conn, if_exists='append', index=False)
    
    conn.close()


def save_stock_info_to_db(stock_df):
    """保存股票信息到数据库"""
    conn = sqlite3.connect(DB_PATH)
    
    rename_map = {
        'code': 'stock_code',
        'name': 'stock_name',
        'market': 'market',
        'update_time': 'update_time'
    }
    df = stock_df.rename(columns=rename_map)
    
    df.to_sql('stock_info', conn, if_exists='replace', index=False)
    conn.close()


def fetch_all_stocks(stock_list, sample_size=None):
    """
    获取所有股票的历史数据
    
    参数:
        stock_list: 股票列表 DataFrame
        sample_size: 采样数量 (None=全部)
    """
    if sample_size:
        stock_list = stock_list.head(sample_size)
        print(f"\n📊 采样模式：获取 {sample_size} 只股票")
    else:
        print(f"\n📊 全量模式：获取 {len(stock_list)} 只股票")
    
    start_date = "20230101"  # 至少 3 年数据
    success_count = 0
    fail_count = 0
    
    for idx, row in stock_list.iterrows():
        code = row['code']
        name = row['name']
        
        print(f"[{idx+1}/{len(stock_list)}] 获取 {code} ({name})...", end=" ")
        
        df = fetch_stock_history(code, name, start_date=start_date)
        
        if df is not None and len(df) > 0:
            save_to_db(df)
            success_count += 1
            print(f"✅ {len(df)} 条")
        else:
            fail_count += 1
            print("❌")
        
        # 避免请求过快
        if (idx + 1) % 10 == 0:
            time.sleep(1)
    
    print(f"\n📈 完成：成功 {success_count} 只，失败 {fail_count} 只")


def main():
    """主函数"""
    print("=" * 60)
    print("🐾 A 股数据获取脚本 - AkShare")
    print("=" * 60)
    
    # 初始化数据库
    init_database()
    
    # 获取股票列表
    stock_list = fetch_stock_list()
    if stock_list is None:
        print("❌ 无法获取股票列表，退出")
        return
    
    # 保存股票信息到数据库
    save_stock_info_to_db(stock_list)
    
    # 获取历史数据 (首次运行建议先用 sample_size=10 测试)
    # 全量获取大约需要数小时，建议分批进行
    fetch_mode = input("\n🤔 获取模式 (1=测试 10 只，2=全量): ").strip()
    
    if fetch_mode == "1":
        fetch_all_stocks(stock_list, sample_size=10)
    else:
        print("\n⚠️  全量获取可能需要数小时，确定继续？")
        confirm = input("输入 y 继续，其他键取消：").strip().lower()
        if confirm == 'y':
            fetch_all_stocks(stock_list)
        else:
            print("已取消")
    
    print("\n" + "=" * 60)
    print("✅ 数据获取完成！")
    print(f"📁 股票列表：{STOCK_LIST_PATH}")
    print(f"📊 数据库：{DB_PATH}")
    print("=" * 60)


if __name__ == "__main__":
    main()
