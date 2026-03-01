"""
engineering.py - 特征工程模块

构建用于机器学习模型的技术指标和统计特征
"""

import pandas as pd
import numpy as np
from typing import List, Optional


class FeatureEngineer:
    """
    特征工程师类
    
    使用方法:
        fe = FeatureEngineer()
        df_with_features = fe.create_all_features(df)
    """
    
    def __init__(self):
        """初始化特征工程师"""
        pass
    
    def create_all_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        创建所有特征
        
        参数:
            df: 基础数据（包含 OHLCV）
        
        返回:
            包含所有特征的 DataFrame
        """
        df_feat = df.copy()
        
        # 1. 移动平均线
        df_feat = self.add_moving_averages(df_feat)
        
        # 2. RSI 指标
        df_feat = self.add_rsi(df_feat)
        
        # 3. MACD 指标
        df_feat = self.add_macd(df_feat)
        
        # 4. 布林带
        df_feat = self.add_bollinger_bands(df_feat)
        
        # 5. 成交量特征
        df_feat = self.add_volume_features(df_feat)
        
        # 6. 价格形态特征
        df_feat = self.add_price_patterns(df_feat)
        
        # 7. 波动率特征
        df_feat = self.add_volatility_features(df_feat)
        
        # 删除因计算产生的 NaN 值
        df_feat = df_feat.dropna()
        
        print(f"[INFO] 特征工程完成，共 {len(df_feat.columns)} 列")
        return df_feat
    
    def add_moving_averages(self, df: pd.DataFrame, 
                           periods: List[int] = [5, 10, 20, 60]) -> pd.DataFrame:
        """
        添加移动平均线特征
        
        参数:
            df: 输入 DataFrame
            periods: 移动平均周期列表
        
        返回:
            添加 MA 特征的 DataFrame
        """
        df_ma = df.copy()
        
        for period in periods:
            # 简单移动平均
            df_ma[f'ma{period}'] = df_ma['close'].rolling(window=period).mean()
            
            # 价格与 MA 的偏离度
            df_ma[f'ma{period}_deviation'] = (df_ma['close'] - df_ma[f'ma{period}']) / df_ma[f'ma{period}']
            
            # MA 斜率（变化率）
            df_ma[f'ma{period}_slope'] = df_ma[f'ma{period}'].pct_change(periods=1)
        
        # MA 金叉死叉信号（短期 MA 上穿/下穿长期 MA）
        if 5 in periods and 20 in periods:
            df_ma['ma5_above_ma20'] = (df_ma['ma5'] > df_ma['ma20']).astype(int)
            df_ma['ma5_cross_ma20'] = (df_ma['ma5'] > df_ma['ma20']) & (df_ma['ma5'].shift(1) <= df_ma['ma20'].shift(1))
        
        print(f"[INFO] 添加移动平均线特征：{periods}")
        return df_ma
    
    def add_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """
        添加 RSI（相对强弱指标）
        
        RSI 衡量价格变动的速度和幅度，范围 0-100
        >70 超买，<30 超卖
        
        参数:
            df: 输入 DataFrame
            period: RSI 周期
        
        返回:
            添加 RSI 特征的 DataFrame
        """
        df_rsi = df.copy()
        
        # 计算价格变化
        delta = df_rsi['close'].diff()
        
        # 分离上涨和下跌
        gain = delta.where(delta > 0, 0)
        loss = (-delta).where(delta < 0, 0)
        
        # 计算平均涨幅和跌幅
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        # 计算 RS 和 RSI
        rs = avg_gain / avg_loss
        df_rsi['rsi'] = 100 - (100 / (1 + rs))
        
        # RSI 超买超卖信号
        df_rsi['rsi_overbought'] = (df_rsi['rsi'] > 70).astype(int)
        df_rsi['rsi_oversold'] = (df_rsi['rsi'] < 30).astype(int)
        
        print(f"[INFO] 添加 RSI 特征 (period={period})")
        return df_rsi
    
    def add_macd(self, df: pd.DataFrame, 
                 fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """
        添加 MACD（移动平均收敛发散指标）
        
        参数:
            df: 输入 DataFrame
            fast: 快线周期
            slow: 慢线周期
            signal: 信号线周期
        
        返回:
            添加 MACD 特征的 DataFrame
        """
        df_macd = df.copy()
        
        # 计算快慢 EMA
        ema_fast = df_macd['close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df_macd['close'].ewm(span=slow, adjust=False).mean()
        
        # MACD 线 = 快 EMA - 慢 EMA
        df_macd['macd'] = ema_fast - ema_slow
        
        # 信号线 = MACD 的 EMA
        df_macd['macd_signal'] = df_macd['macd'].ewm(span=signal, adjust=False).mean()
        
        # MACD 柱状图
        df_macd['macd_hist'] = df_macd['macd'] - df_macd['macd_signal']
        
        # MACD 金叉死叉信号
        df_macd['macd_golden_cross'] = (df_macd['macd'] > df_macd['macd_signal']) & \
                                       (df_macd['macd'].shift(1) <= df_macd['macd_signal'].shift(1))
        
        print(f"[INFO] 添加 MACD 特征 (fast={fast}, slow={slow}, signal={signal})")
        return df_macd
    
    def add_bollinger_bands(self, df: pd.DataFrame, 
                           period: int = 20, 
                           std_dev: float = 2.0) -> pd.DataFrame:
        """
        添加布林带特征
        
        参数:
            df: 输入 DataFrame
            period: 移动平均周期
            std_dev: 标准差倍数
        
        返回:
            添加布林带特征的 DataFrame
        """
        df_bb = df.copy()
        
        # 中轨 = 移动平均
        df_bb['bb_middle'] = df_bb['close'].rolling(window=period).mean()
        
        # 标准差
        rolling_std = df_bb['close'].rolling(window=period).std()
        
        # 上轨和下轨
        df_bb['bb_upper'] = df_bb['bb_middle'] + (std_dev * rolling_std)
        df_bb['bb_lower'] = df_bb['bb_middle'] - (std_dev * rolling_std)
        
        # 带宽
        df_bb['bb_width'] = (df_bb['bb_upper'] - df_bb['bb_lower']) / df_bb['bb_middle']
        
        # 价格位置 (%B)
        df_bb['bb_pct'] = (df_bb['close'] - df_bb['bb_lower']) / (df_bb['bb_upper'] - df_bb['bb_lower'])
        
        print(f"[INFO] 添加布林带特征 (period={period}, std={std_dev})")
        return df_bb
    
    def add_volume_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        添加成交量相关特征
        
        参数:
            df: 输入 DataFrame
        
        返回:
            添加成交量特征的 DataFrame
        """
        df_vol = df.copy()
        
        # 成交量移动平均
        df_vol['volume_ma5'] = df_vol['volume'].rolling(window=5).mean()
        df_vol['volume_ma20'] = df_vol['volume'].rolling(window=20).mean()
        
        # 成交量比率
        df_vol['volume_ratio'] = df_vol['volume'] / df_vol['volume_ma5']
        
        # 量价关系
        df_vol['volume_price_trend'] = df_vol['volume'] * df_vol['return']
        
        # 成交量是否放大
        df_vol['volume_spike'] = (df_vol['volume'] > 2 * df_vol['volume_ma5']).astype(int)
        
        print(f"[INFO] 添加成交量特征")
        return df_vol
    
    def add_price_patterns(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        添加价格形态特征
        
        参数:
            df: 输入 DataFrame
        
        返回:
            添加价格形态特征的 DataFrame
        """
        df_pattern = df.copy()
        
        # 蜡烛图实体大小
        df_pattern['body_size'] = abs(df_pattern['close'] - df_pattern['open'])
        
        # 上下影线长度
        df_pattern['upper_shadow'] = df_pattern['high'] - df_pattern[['open', 'close']].max(axis=1)
        df_pattern['lower_shadow'] = df_pattern[['open', 'close']].min(axis=1) - df_pattern['low']
        
        # 涨跌幅
        df_pattern['daily_range'] = (df_pattern['high'] - df_pattern['low']) / df_pattern['close']
        
        # 缺口
        df_pattern['gap'] = df_pattern['open'] - df_pattern['close'].shift(1)
        df_pattern['has_gap'] = (abs(df_pattern['gap']) > 0.02 * df_pattern['close'].shift(1)).astype(int)
        
        # 连续上涨/下跌天数
        df_pattern['consecutive_up'] = (df_pattern['return'] > 0).astype(int)
        df_pattern['consecutive_down'] = (df_pattern['return'] < 0).astype(int)
        
        print(f"[INFO] 添加价格形态特征")
        return df_pattern
    
    def add_volatility_features(self, df: pd.DataFrame, 
                               periods: List[int] = [5, 20]) -> pd.DataFrame:
        """
        添加波动率特征
        
        参数:
            df: 输入 DataFrame
            periods: 波动率计算周期
        
        返回:
            添加波动率特征的 DataFrame
        """
        df_volat = df.copy()
        
        for period in periods:
            # 滚动标准差（波动率）
            df_volat[f'volatility_{period}d'] = df_volat['return'].rolling(window=period).std()
            
            # 年化波动率
            df_volat[f'annualized_vol_{period}d'] = df_volat[f'volatility_{period}d'] * np.sqrt(252)
        
        # 波动率变化
        df_volat['volatility_change'] = df_volat['volatility_20d'].pct_change()
        
        # 波动率是否处于高位
        vol_mean = df_volat['volatility_20d'].rolling(window=60).mean()
        df_volat['high_volatility'] = (df_volat['volatility_20d'] > 1.5 * vol_mean).astype(int)
        
        print(f"[INFO] 添加波动率特征")
        return df_volat
    
    def get_feature_columns(self, df: pd.DataFrame) -> List[str]:
        """
        获取所有特征列名（排除非特征列）
        
        参数:
            df: 包含特征的 DataFrame
        
        返回:
            特征列名列表
        """
        # 需要排除的列
        exclude_cols = ['stock_code', 'open', 'high', 'low', 'close', 'volume',
                       'next_return', 'next_direction', 'return', 'log_return',
                       'price_change', 'direction']
        
        feature_cols = [col for col in df.columns if col not in exclude_cols]
        
        print(f"[INFO] 共 {len(feature_cols)} 个特征")
        return feature_cols
