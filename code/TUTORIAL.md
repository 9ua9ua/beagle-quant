# 新手教程 - 从零开始学习股票预测

## 前提条件

- Python 3.8+
- 基础 Python 知识（变量、函数、列表、字典）

## 第一步：安装依赖

```bash
cd code
pip install -r requirements.txt
```

## 第二步：理解项目结构

```
code/
├── data/          # 数据处理
├── features/      # 特征工程
├── models/        # 机器学习模型
├── backtest/      # 回测
├── visualization/ # 图表
└── utils/         # 工具函数
```

## 第三步：运行示例

### 快速测试

```bash
python main.py --demo
```

这会使用模拟数据快速运行一遍流程。

### 完整流程

```bash
python main.py
```

## 核心概念解释

### 1. 什么是特征 (Features)?

特征是用来预测的输入数据。例如：
- 移动平均线（MA5, MA20）
- RSI 指标
- MACD 指标
- 成交量变化

**类比：** 就像医生看病人的各项指标（体温、血压）来预测健康状况。

### 2. 什么是模型 (Model)?

模型是一个数学函数，学习特征和目标之间的关系。

```python
# 简单理解
预测结果 = 模型 (特征 1, 特征 2, 特征 3, ...)
```

本项目使用**随机森林**，它由很多决策树组成，通过"投票"来决定预测结果。

### 3. 什么是回测 (Backtest)?

回测是用历史数据测试策略表现。

```
过去的数据 → 策略 → 模拟交易 → 收益曲线
```

**注意：** 过去表现好不代表未来一定好！

## 代码 walkthrough

### 加载数据

```python
from data import DataLoader

loader = DataLoader()
df = loader.generate_mock_data('600519.XSHG', '2023-01-01', '2024-12-31')
```

### 构建特征

```python
from features import FeatureEngineer

fe = FeatureEngineer()
df = fe.create_all_features(df)
# 自动添加 MA、RSI、MACD 等指标
```

### 训练模型

```python
from models import ModelTrainer

trainer = ModelTrainer(model_type='random_forest')
trainer.train(X_train, y_train)
```

### 评估

```python
metrics = trainer.evaluate(X_test, y_test)
print(f"准确率：{metrics['accuracy']:.2%}")
```

## 常见问题

### Q: 准确率多少算好？

A: 股票预测很难！55% 以上就是不错的结果。记住：
- 50% = 随机猜测
- 55% = 有一定预测能力
- 60%+ = 非常好（但要小心过拟合）

### Q: 为什么回测赚钱，实盘亏钱？

A: 常见原因：
1. **过拟合** - 模型记住了历史数据，不会泛化
2. **滑点和手续费** - 实盘成本更高
3. **市场变化** - 历史规律可能失效

### Q: 如何改进模型？

A: 可以尝试：
1. 添加更多特征（技术指标、基本面数据）
2. 调整模型参数
3. 使用不同模型（XGBoost、LSTM 等）
4. 集成多个模型

## 下一步学习

1. **阅读代码** - 从 `examples/01_quick_start.py` 开始
2. **修改参数** - 尝试改变 `config.py` 中的参数
3. **添加特征** - 在 `features/engineering.py` 中添加新指标
4. **学习理论** - 了解机器学习基础知识

## 推荐资源

- 机器学习：吴恩达 Coursera 课程
- Python 数据分析：《利用 Python 进行数据分析》
- 量化交易：《量化交易：如何建立自己的算法交易事业》

---

**提醒：** 本项目仅供学习，不构成投资建议。股市有风险，投资需谨慎！
