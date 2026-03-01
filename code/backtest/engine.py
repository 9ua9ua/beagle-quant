"""
engine.py - 回测引擎模块

模拟真实交易环境，评估策略表现
"""

import pandas as pd
import numpy as np
from typing import Optional, Dict, List
import matplotlib.pyplot as plt


class BacktestEngine:
    """
    回测引擎类
    
    使用方法:
        engine = BacktestEngine(initial_capital=100000)
        results = engine.run(df_with_signals)
        engine.plot_results()
    """
    
    def __init__(self, 
                 initial_capital: float = 100000,
                 commission_rate: float = 0.00025,
                 slippage: float = 0.001):
        """
        初始化回测引擎
        
        参数:
            initial_capital: 初始资金
            commission_rate: 手续费率（默认万分之 2.5）
            slippage: 滑点（默认 0.1%）
        """
        self.initial_capital = initial_capital
        self.commission_rate = commission_rate
        self.slippage = slippage
        
        # 回测结果
        self.results = None
        self.trades = []
        self.portfolio_values = []
    
    def run(self, df: pd.DataFrame,
            signal_col: str = 'signal',
            price_col: str = 'close',
            return_col: str = 'next_return') -> Dict:
        """
        运行回测
        
        参数:
            df: 包含交易信号的数据
            signal_col: 信号列名 (1=买入，-1=卖出，0=观望)
            price_col: 价格列名
            return_col: 收益率列名
        
        返回:
            回测结果字典
        """
        print("[INFO] 开始回测...")
        print(f"[INFO] 初始资金：{self.initial_capital:,.2f}")
        print(f"[INFO] 手续费率：{self.commission_rate:.4f}")
        print(f"[INFO] 滑点：{self.slippage:.4f}")
        
        # 初始化
        capital = self.initial_capital
        position = 0  # 持仓数量
        position_value = 0  # 持仓市值
        
        portfolio_values = []
        trades = []
        
        signals = df[signal_col].values
        prices = df[price_col].values
        returns = df[return_col].values if return_col in df.columns else None
        
        # 遍历每一天
        for i in range(len(df) - 1):  # 最后一天不交易
            current_price = prices[i]
            signal = signals[i]
            
            # 计算实际成交价（考虑滑点）
            if signal == 1:  # 买入
                exec_price = current_price * (1 + self.slippage)
            elif signal == -1:  # 卖出
                exec_price = current_price * (1 - self.slippage)
            else:
                exec_price = current_price
            
            # 执行交易
            if signal == 1 and capital > 0:  # 买入信号
                # 计算可买数量（全仓买入）
                buy_amount = capital / exec_price
                buy_quantity = int(buy_amount)  # 取整
                
                if buy_quantity > 0:
                    cost = buy_quantity * exec_price
                    commission = cost * self.commission_rate
                    
                    if cost + commission <= capital:
                        position = buy_quantity
                        position_value = cost
                        capital -= (cost + commission)
                        
                        trades.append({
                            'date': df.index[i],
                            'type': 'buy',
                            'price': exec_price,
                            'quantity': buy_quantity,
                            'commission': commission
                        })
            
            elif signal == -1 and position > 0:  # 卖出信号
                # 全部卖出
                sell_value = position * exec_price
                commission = sell_value * self.commission_rate
                
                capital += (sell_value - commission)
                
                trades.append({
                    'date': df.index[i],
                    'type': 'sell',
                    'price': exec_price,
                    'quantity': position,
                    'commission': commission
                })
                
                position = 0
                position_value = 0
            
            # 更新持仓市值
            if position > 0:
                position_value = position * prices[i]
            
            # 记录总资产
            total_value = capital + position_value
            portfolio_values.append({
                'date': df.index[i],
                'capital': capital,
                'position_value': position_value,
                'total_value': total_value
            })
        
        # 最后平仓
        if position > 0 and len(df) > 0:
            final_price = prices[-1]
            sell_value = position * final_price * (1 - self.slippage)
            commission = sell_value * self.commission_rate
            capital += (sell_value - commission)
            
            trades.append({
                'date': df.index[-1],
                'type': 'close',
                'price': final_price,
                'quantity': position,
                'commission': commission
            })
        
        # 转换为 DataFrame
        portfolio_df = pd.DataFrame(portfolio_values)
        portfolio_df.set_index('date', inplace=True)
        trades_df = pd.DataFrame(trades)
        
        # 计算回测指标
        self.results = self._calculate_metrics(portfolio_df, trades_df)
        self.trades = trades_df
        self.portfolio_values = portfolio_df
        
        print(f"[INFO] 回测完成")
        print(f"[INFO] 交易次数：{len(trades_df)}")
        print(f"[INFO] 最终资产：{self.results['final_value']:,.2f}")
        print(f"[INFO] 总收益率：{self.results['total_return']:.2%}")
        
        return self.results
    
    def _calculate_metrics(self, portfolio_df: pd.DataFrame, 
                          trades_df: pd.DataFrame) -> Dict:
        """
        计算回测指标
        
        参数:
            portfolio_df: 资产组合价值
            trades_df: 交易记录
        
        返回:
            指标字典
        """
        total_values = portfolio_df['total_value'].values
        
        # 基础指标
        initial_value = total_values[0]
        final_value = total_values[-1]
        total_return = (final_value - initial_value) / initial_value
        
        # 日收益率
        daily_returns = portfolio_df['total_value'].pct_change().dropna()
        
        # 年化收益率（假设 252 个交易日）
        if len(daily_returns) > 0:
            annual_return = (1 + total_return) ** (252 / len(daily_returns)) - 1
        else:
            annual_return = 0
        
        # 波动率
        volatility = daily_returns.std() * np.sqrt(252) if len(daily_returns) > 0 else 0
        
        # 夏普比率（假设无风险利率 3%）
        risk_free_rate = 0.03
        sharpe_ratio = (annual_return - risk_free_rate) / volatility if volatility > 0 else 0
        
        # 最大回撤
        cum_returns = (1 + daily_returns).cumprod()
        running_max = cum_returns.cummax()
        drawdown = (cum_returns - running_max) / running_max
        max_drawdown = drawdown.min() if len(drawdown) > 0 else 0
        
        # 交易统计
        total_trades = len(trades_df)
        buy_trades = len(trades_df[trades_df['type'] == 'buy']) if len(trades_df) > 0 else 0
        total_commission = trades_df['commission'].sum() if len(trades_df) > 0 else 0
        
        metrics = {
            'initial_value': initial_value,
            'final_value': final_value,
            'total_return': total_return,
            'annual_return': annual_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'total_trades': total_trades,
            'buy_trades': buy_trades,
            'total_commission': total_commission
        }
        
        return metrics
    
    def print_summary(self):
        """打印回测摘要"""
        if self.results is None:
            print("[WARNING] 请先运行回测")
            return
        
        print("\n" + "="*60)
        print("回测结果摘要")
        print("="*60)
        
        results = self.results
        print(f"初始资金：     {results['initial_value']:>15,.2f}")
        print(f"最终资产：     {results['final_value']:>15,.2f}")
        print(f"总收益率：     {results['total_return']:>15.2%}")
        print(f"年化收益率：   {results['annual_return']:>15.2%}")
        print(f"年化波动率：   {results['volatility']:>15.2%}")
        print(f"夏普比率：     {results['sharpe_ratio']:>15.4f}")
        print(f"最大回撤：     {results['max_drawdown']:>15.2%}")
        print(f"交易次数：     {results['total_trades']:>15d}")
        print(f"总手续费：     {results['total_commission']:>15,.2f}")
        print("="*60)
    
    def plot_results(self, save_path: Optional[str] = None):
        """
        绘制回测结果
        
        参数:
            save_path: 保存路径（可选）
        """
        if self.portfolio_values is None:
            print("[WARNING] 请先运行回测")
            return
        
        fig, axes = plt.subplots(3, 1, figsize=(14, 10))
        
        # 1. 资产组合价值
        ax1 = axes[0]
        ax1.plot(self.portfolio_values.index, self.portfolio_values['total_value'], 
                label='总资产', linewidth=2)
        ax1.fill_between(self.portfolio_values.index, 
                        self.initial_capital, 
                        self.portfolio_values['total_value'],
                        alpha=0.3, label='超额收益')
        ax1.axhline(y=self.initial_capital, color='gray', linestyle='--', alpha=0.5)
        ax1.set_title('资产组合价值变化')
        ax1.set_ylabel('金额')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. 累计收益率
        ax2 = axes[1]
        cum_return = (self.portfolio_values['total_value'] / self.initial_capital - 1) * 100
        ax2.plot(self.portfolio_values.index, cum_return, color='green', linewidth=2)
        ax2.set_title('累计收益率 (%)')
        ax2.set_ylabel('收益率 %')
        ax2.grid(True, alpha=0.3)
        ax2.axhline(y=0, color='gray', linestyle='-', alpha=0.5)
        
        # 3. 回撤
        ax3 = axes[2]
        cum_returns = (1 + self.portfolio_values['total_value'].pct_change().fillna(0)).cumprod()
        running_max = cum_returns.cummax()
        drawdown = (cum_returns - running_max) / running_max * 100
        ax3.fill_between(drawdown.index, 0, drawdown, color='red', alpha=0.5)
        ax3.set_title('回撤 (%)')
        ax3.set_ylabel('回撤 %')
        ax3.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"[INFO] 图表已保存到：{save_path}")
        
        plt.show()
    
    def compare_with_benchmark(self, benchmark_returns: pd.Series) -> Dict:
        """
        与基准比较
        
        参数:
            benchmark_returns: 基准收益率序列
        
        返回:
            比较结果
        """
        if self.portfolio_values is None:
            print("[WARNING] 请先运行回测")
            return {}
        
        # 策略收益率
        strategy_returns = self.portfolio_values['total_value'].pct_change().dropna()
        
        # 对齐时间
        common_index = strategy_returns.index.intersection(benchmark_returns.index)
        strategy_returns = strategy_returns.loc[common_index]
        benchmark_returns = benchmark_returns.loc[common_index]
        
        # 计算超额收益
        excess_returns = strategy_returns - benchmark_returns
        
        # 信息比率
        info_ratio = excess_returns.mean() / excess_returns.std() if excess_returns.std() > 0 else 0
        
        # 胜率
        win_rate = (excess_returns > 0).mean()
        
        comparison = {
            'strategy_total_return': (1 + strategy_returns).prod() - 1,
            'benchmark_total_return': (1 + benchmark_returns).prod() - 1,
            'excess_return': (1 + excess_returns).prod() - 1,
            'information_ratio': info_ratio,
            'win_rate': win_rate
        }
        
        print("\n" + "="*60)
        print("与基准比较")
        print("="*60)
        print(f"策略总收益：   {comparison['strategy_total_return']:>15.2%}")
        print(f"基准总收益：   {comparison['benchmark_total_return']:>15.2%}")
        print(f"超额收益：     {comparison['excess_return']:>15.2%}")
        print(f"信息比率：     {comparison['information_ratio']:>15.4f}")
        print(f"胜率：         {comparison['win_rate']:>15.2%}")
        print("="*60)
        
        return comparison
