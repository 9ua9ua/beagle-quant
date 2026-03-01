"""
config.py - 项目配置文件

这里存放所有可配置的参数，方便统一管理
"""

# ============ 数据配置 ============
# 股票代码列表（示例：贵州茅台、宁德时代、招商银行）
STOCK_CODES = ['600519.XSHG', '300750.XSHE', '600036.XSHG']

# 数据时间范围
START_DATE = '2020-01-01'
END_DATE = '2024-12-31'

# 数据频率：'daily' (日线), 'weekly' (周线), 'monthly' (月线)
DATA_FREQUENCY = 'daily'

# ============ 特征工程配置 ============
# 移动平均线周期
MA_PERIODS = [5, 10, 20, 60]

# RSI 周期
RSI_PERIOD = 14

# MACD 参数
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9

# ============ 模型配置 ============
# 预测目标：'next_day_return' (次日收益率), 'direction' (涨跌方向)
PREDICTION_TARGET = 'direction'

# 测试集比例
TEST_SIZE = 0.2

# 随机种子（保证结果可复现）
RANDOM_STATE = 42

# ============ 回测配置 ============
# 初始资金
INITIAL_CAPITAL = 100000

# 单次交易手续费率（万分之 2.5）
COMMISSION_RATE = 0.00025

# 滑点（默认 0.001 即 0.1%）
SLIPPAGE = 0.001

# ============ 可视化配置 ============
# 图表样式
PLOT_STYLE = 'seaborn-v0_8'

# 图片保存目录
PLOT_SAVE_DIR = './plots'
