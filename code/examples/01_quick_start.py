"""
01_quick_start.py - 快速入门示例

这个脚本展示了如何使用本项目进行简单的股票预测
适合 Python 初学者学习
"""

import sys
sys.path.append('..')  # 添加父目录到路径

import pandas as pd
import numpy as np

# 导入我们的模块
from data import DataLoader, DataProcessor
from features import FeatureEngineer
from models import ModelTrainer, ModelPredictor


def main():
    print("="*50)
    print("股票预测 - 快速入门")
    print("="*50)
    
    # ========== 步骤 1: 加载数据 ==========
    print("\n[1] 加载数据...")
    
    loader = DataLoader()
    
    # 使用模拟数据（真实使用时可切换到聚宽 API）
    df = loader.generate_mock_data(
        stock_code='600519.XSHG',  # 贵州茅台
        start_date='2023-01-01',
        end_date='2024-12-31',
        initial_price=1800
    )
    
    print(f"加载了 {len(df)} 条数据")
    print(df.head())
    
    # ========== 步骤 2: 数据预处理 ==========
    print("\n[2] 数据预处理...")
    
    processor = DataProcessor()
    df = processor.clean(df)
    df = processor.add_basic_features(df)
    
    print(f"添加了基础特征")
    print(df[['close', 'return', 'direction', 'next_direction']].head())
    
    # ========== 步骤 3: 特征工程 ==========
    print("\n[3] 构建特征...")
    
    fe = FeatureEngineer()
    df = fe.create_all_features(df)
    
    # 获取所有特征列名
    feature_cols = fe.get_feature_columns(df)
    print(f"共构建 {len(feature_cols)} 个特征")
    print(f"特征列表：{feature_cols[:10]}...")  # 显示前 10 个
    
    # ========== 步骤 4: 准备训练数据 ==========
    print("\n[4] 准备训练数据...")
    
    # 删除 NaN 值
    df = df.dropna()
    
    # 特征矩阵 X 和目标向量 y
    X = df[feature_cols].values
    y = df['next_direction'].values  # 预测涨跌方向
    
    # 划分训练集和测试集
    split_idx = int(len(X) * 0.8)  # 80% 训练，20% 测试
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]
    
    print(f"训练集：{len(X_train)} 样本")
    print(f"测试集：{len(X_test)} 样本")
    
    # ========== 步骤 5: 训练模型 ==========
    print("\n[5] 训练模型...")
    
    # 创建训练器（使用随机森林）
    trainer = ModelTrainer(model_type='random_forest')
    
    # 训练
    trainer.train(X_train, y_train)
    
    # ========== 步骤 6: 评估模型 ==========
    print("\n[6] 评估模型...")
    
    metrics = trainer.evaluate(X_test, y_test)
    
    print(f"\n模型表现:")
    print(f"  准确率：{metrics['accuracy']:.2%}")
    print(f"  F1 分数：{metrics['f1']:.4f}")
    
    # ========== 步骤 7: 查看特征重要性 ==========
    print("\n[7] 特征重要性...")
    
    importance_df = trainer.get_feature_importance(feature_cols)
    
    print("Top 5 重要特征:")
    for idx, row in importance_df.head(5).iterrows():
        print(f"  {row['feature']}: {row['importance']:.4f}")
    
    # ========== 步骤 8: 生成预测信号 ==========
    print("\n[8] 生成交易信号...")
    
    predictor = ModelPredictor(trainer.model)
    df_signals = predictor.generate_signals(
        df, 
        feature_cols,
        confidence_threshold=0.55
    )
    
    # 显示最近的信号
    print("\n最近 5 个交易信号:")
    print(df_signals[['close', 'prediction', 'confidence', 'signal']].tail())
    
    # ========== 完成 ==========
    print("\n" + "="*50)
    print("完成！")
    print("="*50)
    
    return df_signals


if __name__ == '__main__':
    main()
