"""
helpers.py - 辅助工具函数
"""

import logging
import sys
from typing import Dict, Any


def setup_logging(level: str = 'INFO', 
                  log_file: str = None,
                  format_str: str = None) -> logging.Logger:
    """
    设置日志系统
    
    参数:
        level: 日志级别 ('DEBUG', 'INFO', 'WARNING', 'ERROR')
        log_file: 日志文件路径（可选）
        format_str: 日志格式（可选）
    
    返回:
        logger 对象
    """
    if format_str is None:
        format_str = '%(asctime)s - %(levelname)s - %(message)s'
    
    # 创建 logger
    logger = logging.getLogger('stock_ml')
    logger.setLevel(getattr(logging, level.upper()))
    
    # 清除已有 handlers
    logger.handlers = []
    
    # 创建 formatter
    formatter = logging.Formatter(format_str)
    
    # 控制台 handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件 handler（如果指定）
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def print_dict(data: Dict[str, Any], 
               title: str = None,
               indent: int = 2):
    """
    美观地打印字典
    
    参数:
        data: 字典数据
        title: 标题
        indent: 缩进空格数
    """
    if title:
        print(f"\n{'='*50}")
        print(f"{title}")
        print(f"{'='*50}")
    
    for key, value in data.items():
        if isinstance(value, float):
            print(f"  {key:<30}: {value:,.6f}")
        elif isinstance(value, int):
            print(f"  {key:<30}: {value:,}")
        else:
            print(f"  {key:<30}: {value}")
    
    if title:
        print(f"{'='*50}\n")


def format_number(num: float, 
                  style: str = 'percent',
                  decimals: int = 2) -> str:
    """
    格式化数字
    
    参数:
        num: 数字
        style: 格式类型
            - 'percent': 百分比 (0.1234 -> '12.34%')
            - 'comma': 千分位 (1234567 -> '1,234,567')
            - 'scientific': 科学计数法
        decimals: 小数位数
    
    返回:
        格式化后的字符串
    """
    if style == 'percent':
        return f"{num * 100:.{decimals}f}%"
    elif style == 'comma':
        return f"{num:,.{decimals}f}"
    elif style == 'scientific':
        return f"{num:.{decimals}e}"
    else:
        return f"{num:.{decimals}f}"


def validate_dataframe(df, required_columns: list) -> bool:
    """
    验证 DataFrame 是否包含所需列
    
    参数:
        df: DataFrame
        required_columns: 必需列名列表
    
    返回:
        是否有效
    """
    missing = [col for col in required_columns if col not in df.columns]
    
    if missing:
        print(f"[ERROR] 缺少列：{missing}")
        return False
    
    if len(df) == 0:
        print("[ERROR] DataFrame 为空")
        return False
    
    return True


def check_missing_values(df) -> Dict[str, int]:
    """
    检查 DataFrame 中的缺失值
    
    参数:
        df: DataFrame
    
    返回:
        每列缺失值数量的字典
    """
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    
    if len(missing) > 0:
        print("[WARNING] 发现缺失值:")
        for col, count in missing.items():
            print(f"  {col}: {count} ({count/len(df)*100:.2f}%)")
    else:
        print("[INFO] 无缺失值")
    
    return missing.to_dict()


def get_date_range(df, date_col: str = None) -> tuple:
    """
    获取 DataFrame 的日期范围
    
    参数:
        df: DataFrame
        date_col: 日期列名（如果索引是日期则为 None）
    
    返回:
        (start_date, end_date)
    """
    if date_col:
        start = df[date_col].min()
        end = df[date_col].max()
    else:
        start = df.index.min()
        end = df.index.max()
    
    return start, end


def calculate_drawdown(returns: pd.Series) -> pd.Series:
    """
    计算回撤序列
    
    参数:
        returns: 收益率序列
    
    返回:
        回撤序列
    """
    import pandas as pd
    import numpy as np
    
    cum_returns = (1 + returns).cumprod()
    running_max = cum_returns.cummax()
    drawdown = (cum_returns - running_max) / running_max
    
    return drawdown


def rolling_window(a, window):
    """
    创建滚动窗口视图（numpy）
    
    参数:
        a: 输入数组
        window: 窗口大小
    
    返回:
        滚动窗口数组
    """
    import numpy as np
    
    shape = a.shape[:-1] + (a.shape[-1] - window + 1, window)
    strides = a.strides + (a.strides[-1],)
    return np.lib.stride_tricks.as_strided(a, shape=shape, strides=strides)
