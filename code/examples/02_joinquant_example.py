"""
02_joinquant_example.py - 聚宽平台使用示例

这个脚本展示如何在聚宽环境中使用本项目
需要在聚宽研究环境 (https://www.joinquant.com) 中运行
"""

import sys
sys.path.append('..')

from jqdata import *  # 聚宽 API
import pandas as pd

from data import DataLoader, DataProcessor
from features import FeatureEngineer
from models import ModelTrainer, ModelPredictor
from backtest import BacktestEngine


def load_stock_data(code, start_date, end_date):
    """
    从聚宽加载股票数据
    
    参数:
        code: 股票代码，如 '600519.XSHG'
        start_date: 开始日期 'YYYY-MM-DD'
        end_date: 结束日期 'YYYY-MM-DD'
    """
    print(f"[INFO] 从聚宽加载 {code} 数据...")
    
    # 获取日线数据
    df = get_price(
        code,
        start_date=start_date,
        end_date=end_date,
        frequency='daily',
        fields=['open', 'close', 'high', 'low', 'volume', 'money']
    )
    
    print(f"[INFO] 加载了 {len(df)} 条记录")
    return df


def run_backtest_strategy(code, start_date, end_date):
    """
    运行完整的回测流程
    
    参数:
        code: 股票代码
        start_date: 开始日期
        end_date: 结束日期
    """
    print("="*60)
    print(f"聚宽回测 - {code}")
    print("="*60)
    
    # 1. 加载数据
    df = load_stock_data(code, start_date, end_date)
    
    # 2. 数据预处理
    processor = DataProcessor()
    df = processor.clean(df)
    df = processor.add_basic_features(df)
    
    # 3. 特征工程
    fe = FeatureEngineer()
    df = fe.create_all_features(df)
    
    # 4. 准备训练数据
    feature_cols = fe.get_feature_columns(df)
    df = df.dropna()
    
    X = df[feature_cols].values
    y = df['next_direction'].values
    
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # 5. 训练模型
    print("\n[INFO] 训练模型...")
    trainer = ModelTrainer(model_type='random_forest')
    trainer.train(X_train, y_train)
    
    # 6. 评估
    print("\n[INFO] 评估模型...")
    metrics = trainer.evaluate(X_test, y_test)
    
    # 7. 生成信号并回测
    print("\n[INFO] 回测策略...")
    predictor = ModelPredictor(trainer.model)
    df_test = df.iloc[split_idx:].copy()
    df_signals = predictor.generate_signals(df_test, feature_cols)
    
    backtest = BacktestEngine(
        initial_capital=100000,
        commission_rate=0.00025,
        slippage=0.001
    )
    
    results = backtest.run(df_signals)
    backtest.print_summary()
    
    # 8. 可视化
    print("\n[INFO] 生成图表...")
    from visualization import Plotter
    plotter = Plotter()
    
    plotter.plot_price_with_ma(df, stock_code=code)
    plotter.plot_trading_signals(df_signals)
    
    return {
        'metrics': metrics,
        'backtest_results': results
    }


def multi_stock_analysis(stock_codes, start_date, end_date):
    """
    多股票分析
    
    参数:
        stock_codes: 股票代码列表
        start_date: 开始日期
        end_date: 结束日期
    """
    print("="*60)
    print("多股票分析")
    print("="*60)
    
    results = {}
    
    for code in stock_codes:
        print(f"\n[INFO] 分析 {code}...")
        try:
            result = run_backtest_strategy(code, start_date, end_date)
            results[code] = result
        except Exception as e:
            print(f"[ERROR] {code} 分析失败：{e}")
            results[code] = None
    
    # 汇总结果
    print("\n" + "="*60)
    print("结果汇总")
    print("="*60)
    
    for code, result in results.items():
        if result:
            print(f"\n{code}:")
            print(f"  准确率：{result['metrics']['accuracy']:.2%}")
            print(f"  总收益：{result['backtest_results']['total_return']:.2%}")
    
    return results


if __name__ == '__main__':
    # 单股票回测示例
    # run_backtest_strategy('600519.XSHG', '2022-01-01', '2024-12-31')
    
    # 多股票分析示例
    stocks = ['600519.XSHG', '300750.XSHE', '600036.XSHG']
    multi_stock_analysis(stocks, '2022-01-01', '2024-12-31')
