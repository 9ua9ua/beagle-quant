#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A 股数据更新脚本
================
用于定期更新股票数据，只获取最新交易日的数据

使用方法：
    python update_data.py --source akshare    # 使用 AkShare 更新
    python update_data.py --source joinquant  # 使用聚宽更新
    python update_data.py --help              # 查看帮助
"""

import argparse
import sqlite3
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta
import sys

# 数据目录
DATA_DIR = Path("/root/.openclaw/workspace/data")
AKSHARE_DB = DATA_DIR / "akshare" / "daily_data.db"
JQ_DB = DATA_DIR / "joinquant" / "daily_data.db"


def get_last_trade_date(db_path):
    """获取数据库中最新的交易日期"""
    if not db_path.exists():
        return None
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT MAX(trade_date) FROM daily_data")
    result = cursor.fetchone()[0]
    
    conn.close()
    return result


def get_stock_list_from_db(db_path):
    """从数据库获取股票列表"""
    if not db_path.exists():
        return None
    
    conn = sqlite3.connect(db_path)
    df = pd.read_sql_query("SELECT stock_code, stock_name FROM stock_info", conn)
    conn.close()
    
    return df


def update_akshare_data():
    """使用 AkShare 更新数据"""
    print("\n🔄 使用 AkShare 更新数据...")
    
    try:
        import akshare as ak
    except ImportError:
        print("❌ 未安装 akshare，请先运行：pip install akshare")
        return False
    
    # 获取最后交易日期
    last_date = get_last_trade_date(AKSHARE_DB)
    if last_date:
        # 从最后日期后一天开始
        start_date = datetime.strptime(last_date, '%Y-%m-%d') + timedelta(days=1)
        start_date = start_date.strftime('%Y%m%d')
    else:
        # 默认从 3 年前开始
        start_date = "20230101"
    
    end_date = datetime.now().strftime("%Y%m%d")
    
    print(f"   数据范围：{start_date} 至 {end_date}")
    
    # 获取股票列表
    stock_list = get_stock_list_from_db(AKSHARE_DB)
    if stock_list is None:
        print("❌ 数据库不存在，请先运行 fetch_akshare_data.py")
        return False
    
    # 只更新最近有交易的股票 (简化处理，更新前 100 只)
    stock_list = stock_list.head(100)
    
    success = 0
    for idx, row in stock_list.iterrows():
        code = row['stock_code']
        name = row['stock_name']
        
        try:
            df = ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                start_date=start_date,
                end_date=end_date,
                adjust="qfq"
            )
            
            if df is not None and len(df) > 0:
                # 保存数据
                conn = sqlite3.connect(AKSHARE_DB)
                df['stock_code'] = code
                df['stock_name'] = name
                df['fetch_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                # 重命名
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
                
                df.to_sql('daily_data', conn, if_exists='append', index=False)
                conn.close()
                
                success += 1
                print(f"   ✅ {code} ({name}): {len(df)} 条")
        except Exception as e:
            print(f"   ⚠️  {code}: {e}")
    
    print(f"\n✅ 更新完成：{success}/{len(stock_list)} 只股票")
    return True


def update_joinquant_data():
    """使用聚宽更新数据"""
    print("\n🔄 使用聚宽 JQData 更新数据...")
    
    try:
        from jqdatasdk import auth, get_price
    except ImportError:
        print("❌ 未安装 jqdatasdk，请先运行：pip install jqdatasdk")
        return False
    
    # 加载认证
    auth_file = DATA_DIR / "joinquant" / ".auth.json"
    if auth_file.exists():
        import json
        with open(auth_file, 'r') as f:
            auth_data = json.load(f)
        try:
            auth(auth_data['username'], auth_data['password'])
            print("   ✅ 登录成功")
        except Exception as e:
            print(f"   ❌ 登录失败：{e}")
            return False
    else:
        print("   ❌ 未找到认证文件，请先运行 fetch_joinquant_data.py")
        return False
    
    # 获取最后交易日期
    last_date = get_last_trade_date(JQ_DB)
    if last_date:
        start_date = datetime.strptime(last_date, '%Y-%m-%d') + timedelta(days=1)
        start_date = start_date.strftime('%Y-%m-%d')
    else:
        start_date = "2023-01-01"
    
    end_date = datetime.now().strftime("%Y-%m-%d")
    
    print(f"   数据范围：{start_date} 至 {end_date}")
    
    # 获取股票列表
    stock_list = get_stock_list_from_db(JQ_DB)
    if stock_list is None:
        print("❌ 数据库不存在，请先运行 fetch_joinquant_data.py")
        return False
    
    stock_list = stock_list.head(100)
    
    success = 0
    for idx, row in stock_list.iterrows():
        code = row['stock_code']
        name = row['stock_name']
        
        # 格式化代码
        if '.' not in code:
            if code.startswith('6'):
                code = f"{code}.XSHG"
            else:
                code = f"{code}.XSHE"
        
        try:
            df = get_price(
                code,
                start_date=start_date,
                end_date=end_date,
                frequency='daily',
                fields=['open', 'close', 'high', 'low', 'volume', 'money'],
                skip_paused=True
            )
            
            if df is not None and len(df) > 0:
                df = df.reset_index()
                df['stock_code'] = code.split('.')[0]
                df['stock_name'] = name
                df['fetch_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                
                conn = sqlite3.connect(JQ_DB)
                rename_map = {'time': 'trade_date', 'money': 'turnover'}
                df = df.rename(columns=rename_map)
                df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')
                
                df.to_sql('daily_data', conn, if_exists='append', index=False)
                conn.close()
                
                success += 1
                print(f"   ✅ {code}: {len(df)} 条")
        except Exception as e:
            print(f"   ⚠️  {code}: {e}")
    
    print(f"\n✅ 更新完成：{success}/{len(stock_list)} 只股票")
    return True


def main():
    parser = argparse.ArgumentParser(description='A 股数据更新脚本')
    parser.add_argument('--source', choices=['akshare', 'joinquant'], 
                       default='akshare', help='数据源')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("🐾 A 股数据更新")
    print("=" * 60)
    print(f"📅 当前时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    if args.source == 'akshare':
        update_akshare_data()
    else:
        update_joinquant_data()
    
    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
