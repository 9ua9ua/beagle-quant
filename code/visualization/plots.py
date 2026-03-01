"""
plots.py - 可视化模块

绘制各种分析图表
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Optional, List
import os


class Plotter:
    """
    绘图器类
    
    使用方法:
        plotter = Plotter()
        plotter.plot_price_with_ma(df)
        plotter.plot_feature_importance(importance_df)
    """
    
    def __init__(self, style: str = 'seaborn-v0_8'):
        """
        初始化绘图器
        
        参数:
            style: matplotlib 样式
        """
        plt.style.use(style)
        self.save_dir = './plots'
        os.makedirs(self.save_dir, exist_ok=True)
    
    def plot_price_with_ma(self, df: pd.DataFrame, 
                          stock_code: str = 'Stock',
                          ma_periods: List[int] = [5, 20, 60],
                          save_path: Optional[str] = None):
        """
        绘制价格与移动平均线
        
        参数:
            df: 包含价格和 MA 的数据
            stock_code: 股票名称
            ma_periods: 移动平均周期
            save_path: 保存路径
        """
        fig, ax = plt.subplots(figsize=(14, 7))
        
        # 绘制收盘价
        ax.plot(df.index, df['close'], label='Close', linewidth=2, alpha=0.8)
        
        # 绘制移动平均线
        colors = ['orange', 'green', 'red']
        for i, period in enumerate(ma_periods):
            ma_col = f'ma{period}'
            if ma_col in df.columns:
                color = colors[i % len(colors)]
                ax.plot(df.index, df[ma_col], label=f'MA{period}', 
                       linewidth=1.5, linestyle='--', color=color)
        
        ax.set_title(f'{stock_code} - 价格与移动平均线', fontsize=14)
        ax.set_xlabel('日期')
        ax.set_ylabel('价格')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        # 旋转 x 轴标签
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_returns_distribution(self, returns: pd.Series,
                                 title: str = '收益率分布',
                                 save_path: Optional[str] = None):
        """
        绘制收益率分布直方图
        
        参数:
            returns: 收益率序列
            title: 图表标题
            save_path: 保存路径
        """
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))
        
        # 直方图
        ax1 = axes[0]
        ax1.hist(returns, bins=50, edgecolor='black', alpha=0.7, density=True)
        ax1.axvline(returns.mean(), color='red', linestyle='--', 
                   label=f'均值：{returns.mean():.4f}')
        ax1.set_title(f'{title} - 分布')
        ax1.set_xlabel('收益率')
        ax1.set_ylabel('频率')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # QQ 图（正态性检验）
        ax2 = axes[1]
        from scipy import stats
        stats.probplot(returns, dist="norm", plot=ax2)
        ax2.set_title('Q-Q 图（正态性检验）')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_feature_importance(self, importance_df: pd.DataFrame,
                               top_n: int = 20,
                               save_path: Optional[str] = None):
        """
        绘制特征重要性
        
        参数:
            importance_df: 包含 'feature' 和 'importance' 列的 DataFrame
            top_n: 显示前 N 个特征
            save_path: 保存路径
        """
        # 取前 N 个特征
        top_features = importance_df.head(top_n)
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        # 水平条形图
        y_pos = np.arange(len(top_features))
        bars = ax.barh(y_pos, top_features['importance'], alpha=0.7, color='steelblue')
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(top_features['feature'])
        ax.invert_yaxis()  # 最重要的在上面
        ax.set_xlabel('重要性')
        ax.set_title(f'特征重要性 (Top {top_n})')
        
        # 添加数值标签
        for i, (idx, row) in enumerate(top_features.iterrows()):
            ax.text(row['importance'] * 1.01, i, f'{row["importance"]:.4f}', 
                   va='center', fontsize=9)
        
        ax.grid(True, alpha=0.3, axis='x')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_correlation_heatmap(self, df: pd.DataFrame,
                                columns: Optional[List[str]] = None,
                                save_path: Optional[str] = None):
        """
        绘制相关性热力图
        
        参数:
            df: 数据 DataFrame
            columns: 需要计算相关性的列（可选）
            save_path: 保存路径
        """
        # 选择数值列
        if columns:
            df_corr = df[columns]
        else:
            df_corr = df.select_dtypes(include=[np.number])
        
        # 计算相关性
        corr_matrix = df_corr.corr()
        
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # 绘制热力图
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
        sns.heatmap(corr_matrix, mask=mask, cmap='coolwarm', center=0,
                   square=True, linewidths=0.5, 
                   cbar_kws={"shrink": 0.8},
                   annot=False,  # 不显示数值（太多）
                   fmt='.2f')
        
        ax.set_title('特征相关性热力图', fontsize=14)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_prediction_results(self, df: pd.DataFrame,
                               prediction_col: str = 'prediction',
                               actual_col: str = 'next_direction',
                               save_path: Optional[str] = None):
        """
        绘制预测结果对比
        
        参数:
            df: 包含预测和实际值的数据
            prediction_col: 预测列名
            actual_col: 实际列名
            save_path: 保存路径
        """
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # 1. 预测 vs 实际对比（散点）
        ax1 = axes[0]
        ax1.scatter(range(len(df)), df[actual_col], 
                   alpha=0.3, label='实际', color='blue')
        ax1.scatter(range(len(df)), df[prediction_col], 
                   alpha=0.3, label='预测', color='red', marker='x')
        ax1.set_title('预测 vs 实际对比')
        ax1.set_xlabel('样本索引')
        ax1.set_ylabel('方向 (0=跌，1=涨)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 准确率滚动窗口
        ax2 = axes[1]
        correct = (df[prediction_col] == df[actual_col]).astype(int)
        rolling_acc = correct.rolling(window=60).mean()
        ax2.plot(rolling_acc.index, rolling_acc.values, 
                color='green', linewidth=2, label='滚动准确率 (60 日)')
        ax2.axhline(y=0.5, color='gray', linestyle='--', alpha=0.5, label='随机水平')
        ax2.set_title('滚动预测准确率')
        ax2.set_xlabel('日期')
        ax2.set_ylabel('准确率')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        ax2.set_ylim(0, 1)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_trading_signals(self, df: pd.DataFrame,
                            price_col: str = 'close',
                            signal_col: str = 'signal',
                            save_path: Optional[str] = None):
        """
        绘制交易信号
        
        参数:
            df: 包含价格和信号的数据
            price_col: 价格列名
            signal_col: 信号列名
            save_path: 保存路径
        """
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), 
                                       gridspec_kw={'height_ratios': [3, 1]})
        
        # 1. 价格与买卖信号
        ax1.plot(df.index, df[price_col], label='价格', linewidth=1.5, alpha=0.8)
        
        # 买入信号
        buy_mask = df[signal_col] == 1
        if buy_mask.sum() > 0:
            ax1.scatter(df.index[buy_mask], df.loc[buy_mask, price_col],
                       marker='^', color='red', s=100, label='买入', zorder=5)
        
        # 卖出信号
        sell_mask = df[signal_col] == -1
        if sell_mask.sum() > 0:
            ax1.scatter(df.index[sell_mask], df.loc[sell_mask, price_col],
                       marker='v', color='green', s=100, label='卖出', zorder=5)
        
        ax1.set_title('交易信号')
        ax1.set_ylabel('价格')
        ax1.legend(loc='upper left')
        ax1.grid(True, alpha=0.3)
        
        # 2. 信号强度
        ax2.bar(df.index, df[signal_col], 
               color=df[signal_col].apply(lambda x: 'red' if x > 0 else 'green' if x < 0 else 'gray'),
               alpha=0.5)
        ax2.set_title('交易信号强度')
        ax2.set_ylabel('信号')
        ax2.set_xlabel('日期')
        ax2.set_yticks([-1, 0, 1])
        ax2.set_yticklabels(['卖出', '观望', '买入'])
        ax2.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_backtest_comparison(self, strategy_returns: pd.Series,
                                benchmark_returns: pd.Series,
                                save_path: Optional[str] = None):
        """
        绘制策略与基准对比
        
        参数:
            strategy_returns: 策略收益率
            benchmark_returns: 基准收益率
            save_path: 保存路径
        """
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # 1. 累计收益对比
        ax1 = axes[0]
        cum_strategy = (1 + strategy_returns).cumprod()
        cum_benchmark = (1 + benchmark_returns).cumprod()
        
        ax1.plot(cum_strategy.index, cum_strategy.values, 
                label='策略', linewidth=2, color='blue')
        ax1.plot(cum_benchmark.index, cum_benchmark.values, 
                label='基准', linewidth=2, color='gray', linestyle='--')
        ax1.set_title('累计收益对比')
        ax1.set_ylabel('累计收益')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 滚动超额收益
        ax2 = axes[1]
        excess = cum_strategy - cum_benchmark
        ax2.fill_between(excess.index, 0, excess.values, 
                        color='green', alpha=0.5, label='超额收益')
        ax2.axhline(y=0, color='gray', linestyle='-', alpha=0.5)
        ax2.set_title('超额收益')
        ax2.set_ylabel('超额收益')
        ax2.set_xlabel('日期')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存：{save_path}")
        
        plt.show()
    
    def plot_all(self, df: pd.DataFrame, 
                importance_df: Optional[pd.DataFrame] = None,
                save_dir: Optional[str] = None):
        """
        批量绘制所有图表
        
        参数:
            df: 主数据
            importance_df: 特征重要性数据
            save_dir: 保存目录
        """
        if save_dir:
            self.save_dir = save_dir
        
        print("[INFO] 开始批量绘制图表...")
        
        # 1. 价格与 MA
        try:
            self.plot_price_with_ma(df, save_path=f'{self.save_dir}/01_price_ma.png')
        except Exception as e:
            print(f"[WARNING] 价格图绘制失败：{e}")
        
        # 2. 收益率分布
        try:
            if 'return' in df.columns:
                self.plot_returns_distribution(df['return'], 
                                              save_path=f'{self.save_dir}/02_returns_dist.png')
        except Exception as e:
            print(f"[WARNING] 收益率分布图绘制失败：{e}")
        
        # 3. 特征重要性
        if importance_df is not None:
            try:
                self.plot_feature_importance(importance_df, 
                                            save_path=f'{self.save_dir}/03_feature_importance.png')
            except Exception as e:
                print(f"[WARNING] 特征重要性图绘制失败：{e}")
        
        # 4. 相关性热力图
        try:
            self.plot_correlation_heatmap(df, save_path=f'{self.save_dir}/04_correlation.png')
        except Exception as e:
            print(f"[WARNING] 相关性图绘制失败：{e}")
        
        print(f"[INFO] 图表已保存到：{self.save_dir}/")
