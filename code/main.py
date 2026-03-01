"""
main.py - 主程序入口

完整的 A 股预测机器学习流程：
1. 数据加载
2. 特征工程
3. 模型训练
4. 回测评估
5. 可视化

使用方法:
    python main.py
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# 导入项目模块
from config import (
    STOCK_CODES, START_DATE, END_DATE, DATA_FREQUENCY,
    MA_PERIODS, TEST_SIZE, RANDOM_STATE,
    INITIAL_CAPITAL, COMMISSION_RATE, SLIPPAGE,
    PREDICTION_TARGET
)

from data import DataLoader, DataProcessor
from features import FeatureEngineer
from models import ModelTrainer, ModelPredictor
from backtest import BacktestEngine
from visualization import Plotter
from utils.helpers import setup_logging, print_dict


def main():
    """主函数"""
    
    # ========== 1. 初始化 ==========
    print("\n" + "="*60)
    print("A 股预测机器学习系统")
    print("="*60)
    
    logger = setup_logging(level='INFO')
    
    # ========== 2. 数据加载 ==========
    print("\n[STEP 1] 数据加载")
    print("-" * 60)
    
    loader = DataLoader()
    
    # 加载数据（使用模拟数据，实际使用时可切换到聚宽 API）
    df = loader.load_from_joinquant(
        stock_code=STOCK_CODES[0],
        start_date=START_DATE,
        end_date=END_DATE,
        frequency=DATA_FREQUENCY
    )
    
    # ========== 3. 数据预处理 ==========
    print("\n[STEP 2] 数据预处理")
    print("-" * 60)
    
    processor = DataProcessor()
    
    # 数据清洗
    df_clean = processor.clean(df)
    
    # 添加基础特征
    df_clean = processor.add_basic_features(df_clean)
    
    print(f"数据形状：{df_clean.shape}")
    print(f"日期范围：{df_clean.index.min()} 至 {df_clean.index.max()}")
    
    # ========== 4. 特征工程 ==========
    print("\n[STEP 3] 特征工程")
    print("-" * 60)
    
    fe = FeatureEngineer()
    df_features = fe.create_all_features(df_clean)
    
    # 获取特征列
    feature_cols = fe.get_feature_columns(df_features)
    print(f"特征数量：{len(feature_cols)}")
    
    # ========== 5. 准备训练数据 ==========
    print("\n[STEP 4] 准备训练数据")
    print("-" * 60)
    
    # 删除 NaN 值
    df_features = df_features.dropna()
    
    # 准备特征和目标
    target_col = 'next_direction' if PREDICTION_TARGET == 'direction' else 'next_return'
    
    X = df_features[feature_cols].values
    y = df_features[target_col].values
    
    # 划分训练集和测试集（时间序列不打乱）
    split_idx = int(len(X) * (1 - TEST_SIZE))
    
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    df_train = df_features.iloc[:split_idx]
    df_test = df_features.iloc[split_idx:]
    
    print(f"训练集：{len(X_train)} 样本")
    print(f"测试集：{len(X_test)} 样本")
    
    # ========== 6. 模型训练 ==========
    print("\n[STEP 5] 模型训练")
    print("-" * 60)
    
    # 训练随机森林模型
    trainer = ModelTrainer(model_type='random_forest')
    trainer.train(X_train, y_train)
    
    # 评估模型
    metrics = trainer.evaluate(X_test, y_test)
    
    # 特征重要性
    importance_df = trainer.get_feature_importance(feature_cols)
    print("\nTop 10 重要特征:")
    print(importance_df.head(10))
    
    # ========== 7. 预测与回测 ==========
    print("\n[STEP 6] 预测与回测")
    print("-" * 60)
    
    # 使用测试集进行预测
    predictor = ModelPredictor(trainer.model)
    df_test_with_signals = predictor.generate_signals(
        df_test, 
        feature_cols,
        confidence_threshold=0.55
    )
    
    # 运行回测
    backtest = BacktestEngine(
        initial_capital=INITIAL_CAPITAL,
        commission_rate=COMMISSION_RATE,
        slippage=SLIPPAGE
    )
    
    results = backtest.run(
        df_test_with_signals,
        signal_col='signal',
        price_col='close',
        return_col='next_return'
    )
    
    # 打印回测摘要
    backtest.print_summary()
    
    # ========== 8. 可视化 ==========
    print("\n[STEP 7] 可视化")
    print("-" * 60)
    
    plotter = Plotter()
    
    # 绘制价格与 MA
    plotter.plot_price_with_ma(
        df_features, 
        stock_code=STOCK_CODES[0],
        ma_periods=MA_PERIODS[:3],
        save_path='./plots/01_price_with_ma.png'
    )
    
    # 绘制特征重要性
    plotter.plot_feature_importance(
        importance_df,
        top_n=15,
        save_path='./plots/02_feature_importance.png'
    )
    
    # 绘制交易信号
    plotter.plot_trading_signals(
        df_test_with_signals,
        save_path='./plots/03_trading_signals.png'
    )
    
    # 绘制预测结果
    plotter.plot_prediction_results(
        df_test_with_signals,
        save_path='./plots/04_prediction_results.png'
    )
    
    # ========== 9. 完成 ==========
    print("\n" + "="*60)
    print("流程完成!")
    print("="*60)
    print(f"\n图表已保存到：./plots/")
    print(f"\n关键指标:")
    print(f"  - 测试集准确率：{metrics['accuracy']:.2%}")
    print(f"  - 总收益率：{results['total_return']:.2%}")
    print(f"  - 夏普比率：{results['sharpe_ratio']:.4f}")
    print(f"  - 最大回撤：{results['max_drawdown']:.2%}")
    
    return {
        'model': trainer.model,
        'metrics': metrics,
        'backtest_results': results,
        'importance_df': importance_df
    }


def run_quick_demo():
    """
    快速演示模式
    使用更少的数据和简化的流程进行快速测试
    """
    print("\n" + "="*60)
    print("快速演示模式")
    print("="*60)
    
    # 加载数据
    loader = DataLoader()
    df = loader.generate_mock_data(
        stock_code='600519.XSHG',
        start_date='2023-01-01',
        end_date='2024-12-31'
    )
    
    # 预处理
    processor = DataProcessor()
    df = processor.clean(df)
    df = processor.add_basic_features(df)
    
    # 特征工程
    fe = FeatureEngineer()
    df = fe.create_all_features(df)
    
    # 准备数据
    feature_cols = fe.get_feature_columns(df)
    df = df.dropna()
    
    X = df[feature_cols].values
    y = df['next_direction'].values
    
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    # 训练
    trainer = ModelTrainer(model_type='random_forest')
    trainer.train(X_train, y_train)
    metrics = trainer.evaluate(X_test, y_test)
    
    print(f"\n演示完成！测试集准确率：{metrics['accuracy']:.2%}")
    
    return metrics


if __name__ == '__main__':
    import sys
    
    # 检查命令行参数
    if len(sys.argv) > 1 and sys.argv[1] == '--demo':
        # 快速演示模式
        run_quick_demo()
    else:
        # 完整流程
        main()
