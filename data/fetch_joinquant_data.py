#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股数据获取脚本 - 使用聚宽 JQData
===================================
数据来源：聚宽 JQData (https://www.joinquant.com/)
需要聚宽账号：19923235899

安装依赖：
    pip install jqdatasdk pandas sqlalchemy --upgrade -i https://pypi.tuna.tsinghua.edu.cn/simple

使用方法：
    python fetch_joinquant_data.py

首次运行需要输入聚宽账号密码，之后会保存认证信息
"""

from jqdatasdk import auth, get_all_securities, get_price, query, valuation, finance
import pandas as pd
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
import os
import json

# 配置
DATA_DIR = Path("/root/.openclaw/workspace/data/joinquant")
DB_PATH = DATA_DIR / "daily_data.db"
STOCK_LIST_PATH = DATA_DIR / "stock_list.csv"
AUTH_FILE = DATA_DIR / ".auth.json"

# 聚宽账号 (从 USER.md 获取)
JQ_USERNAME = "19923235899"

# 确保目录存在
DATA_DIR.mkdir(parents=True, exist_ok=True)

print(f"📁 数据目录：{DATA_DIR}")
print(f"📊 数据库路径：{DB_PATH}")


def load_auth():
    """加载认证信息"""
    if AUTH_FILE.exists():
        with open(AUTH_FILE, 'r') as f:
            data = json.load(f)
            return data.get('password')
    return None


def save_auth(password):
    """保存认证信息"""
    with open(AUTH_FILE, 'w') as f:
        json.dump({'username': JQ_USERNAME, 'password': password}, f)
    # 设置文件权限 (仅所有者可读写)
    os.chmod(AUTH_FILE, 0o600)


def login():
    """登录聚宽"""
    password = load_auth()
    
    if password:
        try:
            auth(JQ_USERNAME, password)
            print("✅ 使用保存的凭证登录成功")
            return True
        except Exception as e:
            print(f"⚠️  保存的凭证失效：{e}")
    
    # 请求输入密码
    print("\n🔐 首次使用或凭证失效，请输入聚宽密码")
    print(f"   账号：{JQ_USERNAME}")
    password = input("   密码：").strip()
    
    try:
        auth(JQ_USERNAME, password)
        save_auth(password)
        print("✅ 登录成功，凭证已保存")
        return True
    except Exception as e:
        print(f"❌ 登录失败：{e}")
        return False


def fetch_stock_list():
    """获取股票列表及基本信息"""
    print("\n📋 获取 A 股股票列表...")
    
    try:
        # 获取所有 A 股
        securities = get_all_securities(['stock'], date=datetime.now().strftime('%Y-%m-%d'))
        
        # 获取估值数据 (市值等)
        q = query(
            valuation.code,
            valuation.market_cap,
            valuation.circulating_market_cap,
            valuation.pe_ratio,
            valuation.pb_ratio
        ).filter(
            valuation.code.in_(securities.index.tolist())
        )
        valuation_df = get_fundamentals(q, date=None)
        
        # 合并数据
        stock_info = securities.reset_index()
        stock_info.columns = ['code', 'name', 'start_date', 'end_date', 'type', 'parent', 'exchange']
        
        # 添加市场标识
        stock_info['market'] = stock_info['exchange'].map({
            'XSHG': 'SH',  # 上证
            'XSHE': 'SZ',  # 深证
            'XHKG': 'HK'   # 港股
        })
        
        # 合并估值数据
        if len(valuation_df) > 0:
            stock_info = stock_info.merge(
                valuation_df,
                left_on='code',
                right_on='code',
                how='left'
            )
        
        stock_info['update_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 保存
        stock_info.to_csv(STOCK_LIST_PATH, index=False, encoding='utf-8-sig')
        print(f"✅ 获取 {len(stock_info)} 只股票信息")
        print(f"💾 已保存至：{STOCK_LIST_PATH}")
        
        return stock_info
    except Exception as e:
        print(f"❌ 获取股票列表失败：{e}")
        return None


def fetch_stock_history(code, name, start_date="2023-01-01", end_date=None):
    """
    获取单只股票历史日线数据
    
    参数:
        code: 股票代码 (如：000001.XSHE)
        name: 股票名称
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
    
    返回:
        DataFrame 或 None
    """
    if end_date is None:
        end_date = datetime.now().strftime("%Y-%m-%d")
    
    try:
        # 格式化代码 (添加交易所后缀)
        if '.' not in code:
            if code.startswith('6'):
                code = f"{code}.XSHG"
            else:
                code = f"{code}.XSHE"
        
        # 获取历史行情
        df = get_price(
            code,
            start_date=start_date,
            end_date=end_date,
            frequency='daily',
            fields=['open', 'close', 'high', 'low', 'volume', 'money', 'factor'],
            skip_paused=True
        )
        
        if df is not None and len(df) > 0:
            df = df.reset_index()
            df['stock_code'] = code.split('.')[0]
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
            factor REAL,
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
            start_date TEXT,
            end_date TEXT,
            market_cap REAL,
            circulating_market_cap REAL,
            pe_ratio REAL,
            pb_ratio REAL,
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
            'time': 'trade_date',
            'money': 'turnover'
        }
        df = df.rename(columns=rename_map)
        
        # 转换日期格式
        if 'trade_date' in df.columns:
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')
    
    df.to_sql(table, conn, if_exists='append', index=False)
    conn.close()


def save_stock_info_to_db(stock_df):
    """保存股票信息到数据库"""
    conn = sqlite3.connect(DB_PATH)
    
    rename_map = {
        'code': 'stock_code',
        'name': 'stock_name',
        'exchange': 'market',
        'start_date': 'start_date',
        'end_date': 'end_date',
        'market_cap': 'market_cap',
        'circulating_market_cap': 'circulating_market_cap',
        'pe_ratio': 'pe_ratio',
        'pb_ratio': 'pb_ratio',
        'update_time': 'update_time'
    }
    df = stock_df.rename(columns=rename_map)
    
    df.to_sql('stock_info', conn, if_exists='replace', index=False)
    conn.close()


def fetch_all_stocks(stock_list, sample_size=None):
    """获取所有股票的历史数据"""
    if sample_size:
        stock_list = stock_list.head(sample_size)
        print(f"\n📊 采样模式：获取 {sample_size} 只股票")
    else:
        print(f"\n📊 全量模式：获取 {len(stock_list)} 只股票")
    
    start_date = "2023-01-01"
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
        
        # 聚宽有限流，需要适当延时
        if (idx + 1) % 5 == 0:
            time.sleep(1)
    
    print(f"\n📈 完成：成功 {success_count} 只，失败 {fail_count} 只")


def main():
    """主函数"""
    print("=" * 60)
    print("🐾 A 股数据获取脚本 - 聚宽 JQData")
    print("=" * 60)
    
    # 登录
    if not login():
        print("❌ 登录失败，退出")
        return
    
    # 初始化数据库
    init_database()
    
    # 获取股票列表
    stock_list = fetch_stock_list()
    if stock_list is None:
        print("❌ 无法获取股票列表，退出")
        return
    
    # 保存股票信息到数据库
    save_stock_info_to_db(stock_list)
    
    # 获取历史数据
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
    import time  # 需要延时
    main()
