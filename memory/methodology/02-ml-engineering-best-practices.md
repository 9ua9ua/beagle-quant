# ML 工程最佳实践方法论

> 机器学习工程化实践指南，涵盖特征工程、模型选择、防止过拟合的核心方法论。

---

## 一、ML 项目流程框架

```
问题定义 → 数据收集 → 特征工程 → 模型选择 → 训练调优 → 评估验证 → 部署监控
    ↓           ↓           ↓           ↓           ↓           ↓           ↓
明确目标    质量保证    核心环节    匹配场景    防止过拟合   泛化能力    持续迭代
```

---

## 二、特征工程（Feature Engineering）

### 2.1 特征工程的重要性

> "Coming up with features is difficult, time-consuming, requires expert knowledge. 'Applied machine learning' is basically feature engineering." — Pedro Domingos

**核心原则**：
- 特征质量 > 模型复杂度
- 领域知识 > 纯数据驱动
- 可解释性 > 黑箱性能（在金融场景）

### 2.2 特征类型与处理

| 特征类型 | 处理方法 | 注意事项 |
|----------|----------|----------|
| 数值型 | 标准化、归一化、分箱 | 注意异常值处理 |
| 类别型 | One-Hot、Target Encoding | 避免高维稀疏 |
| 时序型 | 滞后特征、滚动统计 | 防止前视偏差 |
| 文本型 | TF-IDF、Embedding | 维度控制 |

### 2.3 特征构造方法

#### 2.3.1 基础变换
```python
# 对数变换（处理右偏分布）
feature_log = np.log1p(feature)

# Box-Cox 变换
feature_boxcox, _ = stats.boxcox(feature + 1)

# 分箱离散化
feature_binned = pd.qcut(feature, q=10, labels=False)
```

#### 2.3.2 交互特征
```python
# 特征交叉
df['feature_interaction'] = df['feat1'] * df['feat2']
df['feature_ratio'] = df['feat1'] / (df['feat2'] + 1e-6)

# 多项式特征（谨慎使用，易过拟合）
from sklearn.preprocessing import PolynomialFeatures
poly = PolynomialFeatures(degree=2, include_bias=False)
```

#### 2.3.3 时序特征（量化场景）
```python
# 滞后特征
for lag in [1, 3, 5, 10]:
    df[f'return_lag{lag}'] = df['return'].shift(lag)

# 滚动统计
df['return_mean_5d'] = df['return'].rolling(5).mean()
df['return_std_5d'] = df['return'].rolling(5).std()
df['return_momentum_5d'] = df['close'] / df['close'].shift(5) - 1

# 技术指标
df['rsi'] = compute_rsi(df['close'], period=14)
df['macd'] = compute_macd(df['close'])
```

#### 2.3.4 目标编码（Target Encoding）
```python
# 类别特征的目标均值编码（需防止泄露）
# 正确做法：使用 K 折交叉编码
from category_encoders import TargetEncoder
encoder = TargetEncoder(cols=['category_col'], cv=5)
X_encoded = encoder.fit_transform(X, y)
```

### 2.4 特征选择方法

| 方法 | 原理 | 适用场景 |
|------|------|----------|
| 过滤法 | 统计指标筛选 | 快速初筛 |
| 包裹法 | 模型性能迭代 | 小规模特征 |
| 嵌入法 | 模型内置选择 | L1 正则、树模型 |
| 降维法 | PCA/LDA | 高维压缩 |

#### 过滤法示例
```python
# 方差阈值（去除低方差特征）
from sklearn.feature_selection import VarianceThreshold
selector = VarianceThreshold(threshold=0.01)

# 相关性过滤（去除高相关特征）
corr_matrix = df.corr().abs()
upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
to_drop = [column for column in upper.columns if any(upper[column] > 0.95)]

# 互信息
from sklearn.feature_selection import mutual_info_classif
mi_scores = mutual_info_classif(X, y)
```

#### 嵌入法示例
```python
# L1 正则（Lasso）
from sklearn.linear_model import Lasso
lasso = Lasso(alpha=0.01)
lasso.fit(X, y)
selected_features = X.columns[lasso.coef_ != 0]

# 树模型特征重要性
from sklearn.ensemble import RandomForestClassifier
rf = RandomForestClassifier(n_estimators=100)
rf.fit(X, y)
importances = rf.feature_importances_
```

### 2.5 特征工程检查清单

- [ ] 处理缺失值（删除/填充/标记）
- [ ] 处理异常值（截断/变换/删除）
- [ ] 特征标准化（树模型除外）
- [ ] 检查特征泄露（前视偏差）
- [ ] 检查多重共线性
- [ ] 验证特征稳定性（PSI 检验）
- [ ] 记录特征构造逻辑（可复现）

---

## 三、模型选择方法论

### 3.1 模型选择框架

```
                    数据量
                      ↓
        小 (<10K)     中 (10K-1M)     大 (>1M)
           ↓              ↓              ↓
       简单模型       中等复杂度       复杂模型
    (线性/SVM)    (RF/GBDT/XGBoost)  (Deep Learning)
```

### 3.2 常用模型对比

| 模型 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| 线性回归 | 可解释、快速 | 线性假设 | 基线、因子收益预测 |
| Logistic | 概率输出、稳定 | 线性边界 | 涨跌分类 |
| 随机森林 | 鲁棒、无需标准化 | 外推能力弱 | 特征重要性、基线 |
| XGBoost/LightGBM | SOTA 性能、高效 | 参数多 | 表格数据首选 |
| SVM | 高维有效 | 大规模慢 | 小样本分类 |
| 神经网络 | 表达能力强 | 数据需求大 | 序列/图像/文本 |

### 3.3 量化场景模型推荐

#### 收益率预测（回归）
```python
# 推荐：LightGBM / XGBoost
import lightgbm as lgb

params = {
    'objective': 'regression',
    'metric': 'rmse',
    'boosting_type': 'gbdt',
    'num_leaves': 31,
    'learning_rate': 0.05,
    'feature_fraction': 0.8,
    'bagging_fraction': 0.8,
    'bagging_freq': 5,
    'verbose': -1,
    'seed': 42,
}

# 早期停止防止过拟合
model = lgb.train(
    params,
    train_set=lgb.Dataset(X_train, y_train),
    num_boost_round=1000,
    valid_sets=[lgb.Dataset(X_val, y_val)],
    early_stopping_rounds=50,
    verbose_eval=100,
)
```

#### 涨跌分类（二分类）
```python
# 推荐：XGBoost / LightGBM / Logistic（基线）
import xgboost as xgb

params = {
    'objective': 'binary:logistic',
    'eval_metric': 'auc',
    'max_depth': 6,
    'learning_rate': 0.05,
    'subsample': 0.8,
    'colsample_bytree': 0.8,
    'scale_pos_weight': 1,  # 处理类别不平衡
}
```

#### 时序预测
```python
# 推荐：LSTM/GRU（数据量大）或 Prophet（快速基线）
# 或使用树模型 + 时序特征
```

### 3.4 模型选择原则

1. **从简单开始**
   - 先建立简单基线（线性模型）
   - 逐步增加复杂度
   - 每次改进需有统计显著性

2. **考虑可解释性**
   - 金融场景需理解模型决策
   - 使用 SHAP/LIME 解释黑箱模型
   ```python
   import shap
   explainer = shap.TreeExplainer(model)
   shap_values = explainer.shap_values(X_test)
   shap.summary_plot(shap_values, X_test)
   ```

3. **匹配数据规模**
   - 小数据：简单模型 + 强正则
   - 大数据：可尝试深度学习

4. **考虑推理成本**
   - 实盘需要快速预测
   - 避免过大的模型延迟

---

## 四、防止过拟合（Overfitting）

### 4.1 过拟合的识别

| 信号 | 描述 |
|------|------|
| 训练集>>验证集 | 性能差距过大 |
| 样本外失效 | 回测好，实盘差 |
| 参数敏感 | 微调参数性能剧变 |
| 特征过多 | 特征数接近样本数 |

### 4.2 防止过拟合策略

#### 4.2.1 数据层面
```python
# 1. 增加数据量
# - 延长回测周期
# - 扩展股票池
# - 数据增强（时序数据的谨慎增强）

# 2. 减少噪声
# - 去除低质量特征
# - 平滑标签（Label Smoothing）
# - 异常值处理
```

#### 4.2.2 模型层面
```python
# 1. 正则化
# L1/L2 正则
from sklearn.linear_model import Ridge, Lasso
ridge = Ridge(alpha=1.0)  # L2
lasso = Lasso(alpha=0.01)  # L1

# ElasticNet（L1+L2）
from sklearn.linear_model import ElasticNet
enet = ElasticNet(alpha=0.1, l1_ratio=0.5)

# 2. Dropout（神经网络）
# model.add(Dropout(0.5))

# 3. 树模型正则
params = {
    'max_depth': 6,           # 限制深度
    'min_child_weight': 10,   # 最小样本权重
    'gamma': 0.1,             # 分裂最小增益
    'reg_alpha': 0.1,         # L1 正则
    'reg_lambda': 1.0,        # L2 正则
}
```

#### 4.2.3 训练策略
```python
# 1. 交叉验证（必须！）
from sklearn.model_selection import cross_val_score, TimeSeriesSplit

# 时序数据的交叉验证
tscv = TimeSeriesSplit(n_splits=5)
scores = cross_val_score(model, X, y, cv=tscv, scoring='neg_mean_squared_error')
print(f"CV Score: {-scores.mean():.4f} (+/- {scores.std():.4f})")

# 2. 早期停止（Early Stopping）
# 见 3.3 节 LightGBM 示例

# 3. 集成方法（Ensemble）
from sklearn.ensemble import VotingRegressor
ensemble = VotingRegressor([
    ('rf', RandomForestRegressor(n_estimators=50)),
    ('gbdt', GradientBoostingRegressor(n_estimators=100)),
    ('ridge', Ridge(alpha=1.0)),
])
```

#### 4.2.4 特征层面
```python
# 1. 特征选择（见 2.5 节）
# 2. 降维
from sklearn.decomposition import PCA
pca = PCA(n_components=0.95)  # 保留 95% 方差
X_pca = pca.fit_transform(X)

# 3. 限制特征数量
# 经验法则：特征数 < 样本数/10
```

### 4.3 过拟合检查清单

- [ ] 训练集/验证集性能差距 < 10%
- [ ] 样本外验证通过
- [ ] 交叉验证结果稳定
- [ ] 特征数量合理（无维度灾难）
- [ ] 模型复杂度匹配数据量
- [ ] 使用正则化
- [ ] 早期停止生效
- [ ] 参数敏感性测试通过

---

## 五、超参数调优

### 5.1 调优方法对比

| 方法 | 效率 | 效果 | 适用场景 |
|------|------|------|----------|
| 网格搜索 | 低 | 全面 | 参数少、范围小 |
| 随机搜索 | 中 | 较好 | 通用推荐 |
| 贝叶斯优化 | 高 | 最优 | 参数多、评估贵 |
| 自动化（AutoML） | 高 | 好 | 快速基线 |

### 5.2 随机搜索示例
```python
from sklearn.model_selection import RandomizedSearchCV
from scipy.stats import uniform, randint

param_dist = {
    'n_estimators': randint(100, 500),
    'max_depth': randint(3, 10),
    'learning_rate': uniform(0.01, 0.2),
    'subsample': uniform(0.7, 0.3),
    'colsample_bytree': uniform(0.7, 0.3),
}

random_search = RandomizedSearchCV(
    estimator=lgb.LGBMRegressor(),
    param_distributions=param_dist,
    n_iter=50,
    cv=5,
    scoring='neg_mean_squared_error',
    random_state=42,
    n_jobs=-1,
)
random_search.fit(X_train, y_train)
print(f"Best params: {random_search.best_params_}")
```

### 5.3 调优原则

1. **先粗后细**：大范围搜索 → 小范围精调
2. **优先关键参数**：学习率、树深度、正则项
3. **使用交叉验证**：避免单次划分的偶然性
4. **记录实验**：使用 MLflow/W&B 追踪

---

## 六、模型评估与验证

### 6.1 评估指标选择

#### 回归问题
| 指标 | 公式 | 特点 |
|------|------|------|
| MSE | 均方误差 | 惩罚大误差 |
| RMSE | 均方根误差 | 与目标同量纲 |
| MAE | 平均绝对误差 | 鲁棒于异常值 |
| R² | 决定系数 | 相对基线改进 |

#### 分类问题
| 指标 | 适用场景 |
|------|----------|
| Accuracy | 类别平衡 |
| Precision/Recall/F1 | 类别不平衡 |
| AUC-ROC | 综合性能 |
| AUC-PR | 正样本少时 |

### 6.2 量化场景特殊指标

```python
#  IC（信息系数）
from scipy.stats import rankdata
def calc_ic(pred, actual):
    return np.corrcoef(rankdata(pred), rankdata(actual))[0, 1]

#  RankIC
def calc_rank_ic(pred, actual):
    from scipy.stats import spearmanr
    return spearmanr(pred, actual)[0]

#  分层回测
def quantile_backtest(pred, actual, n_quantiles=5):
    quantiles = pd.qcut(pred, n_quantiles, labels=False)
    returns_by_q = actual.groupby(quantiles).mean()
    return returns_by_q

#  多空收益（Long-Short Return）
def long_short_return(pred, actual, n_top=10, n_bottom=10):
    top = actual[pred.nlargest(n_top).index].mean()
    bottom = actual[pred.nsmallest(n_bottom).index].mean()
    return top - bottom
```

### 6.3 验证策略

```
训练集 (60%) → 模型拟合
    ↓
验证集 (20%) → 超参数调优、模型选择
    ↓
测试集 (20%) → 最终评估（只用一次！）
```

**关键原则**：
- 测试集必须完全隔离
- 验证集用于迭代，测试集用于最终报告
- 时间序列数据保持时间顺序划分

---

## 七、ML 工程实践

### 7.1 代码组织
```
project/
├── data/
│   ├── raw/           # 原始数据
│   ├── processed/     # 处理后数据
│   └── features/      # 特征存储
├── models/
│   ├── trained/       # 训练好的模型
│   └── registry/      # 模型版本管理
├── src/
│   ├── features.py    # 特征工程
│   ├── models.py      # 模型定义
│   ├── train.py       # 训练脚本
│   └── evaluate.py    # 评估脚本
├── configs/
│   └── config.yaml    # 配置文件
├── notebooks/         # 探索性分析
├── tests/             # 单元测试
└── requirements.txt   # 依赖
```

### 7.2 实验追踪
```python
# 使用 MLflow 追踪实验
import mlflow

with mlflow.start_run():
    mlflow.log_param("learning_rate", 0.05)
    mlflow.log_param("n_estimators", 200)
    mlflow.log_metric("rmse", rmse)
    mlflow.log_metric("ic", ic_score)
    mlflow.sklearn.log_model(model, "model")
```

### 7.3 可复现性
- 固定随机种子
- 版本控制数据和代码
- 记录完整实验配置
- 容器化部署（Docker）

---

## 八、常见陷阱与教训

### ❌ 错误做法
1. 在测试集上调参
2. 忽略特征泄露
3. 时序数据随机打乱
4. 只看准确率不看业务指标
5. 模型上线无监控

### ✅ 正确做法
1. 严格数据隔离
2. 仔细审查特征构造时序
3. 时序 CV 保持顺序
4. 使用业务相关指标（IC、收益）
5. 建立监控告警机制

---

## 九、推荐资源

### 书籍
- 《机器学习》- 周志华（西瓜书）
- 《深度学习》- Goodfellow
- 《Hands-On Machine Learning》- Aurélien Géron

### 课程
- 吴恩达 ML/Course
- Fast.ai 实战课程

### 工具
- scikit-learn：经典 ML
- XGBoost/LightGBM：梯度提升
- MLflow：实验管理
- SHAP：模型解释

---

*最后更新：2026-03-01*
*维护者：老师爪*
