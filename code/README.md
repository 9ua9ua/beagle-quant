# A 股预测机器学习项目

## 项目结构

```
code/
├── README.md              # 项目说明
├── requirements.txt       # 依赖包
├── config.py             # 配置文件
├── main.py               # 主入口
├── data/                 # 数据模块
│   ├── __init__.py
│   ├── loader.py         # 数据加载
│   └── processor.py      # 数据处理
├── features/             # 特征工程
│   ├── __init__.py
│   └── engineering.py    # 特征构建
├── models/               # 模型模块
│   ├── __init__.py
│   ├── trainer.py        # 模型训练
│   └── predictor.py      # 预测
├── backtest/             # 回测框架
│   ├── __init__.py
│   └── engine.py         # 回测引擎
├── visualization/        # 可视化
│   ├── __init__.py
│   └── plots.py          # 图表绘制
└── utils/                # 工具函数
    ├── __init__.py
    └── helpers.py        # 辅助函数
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行主程序
python main.py
```

## 模块说明

- **data/**: 负责从聚宽等平台加载股票数据，进行清洗和预处理
- **features/**: 构建技术指标、统计特征等
- **models/**: 训练机器学习模型（随机森林、XGBoost 等）
- **backtest/**: 策略回测框架
- **visualization/**: 绘制收益曲线、特征重要性等图表
