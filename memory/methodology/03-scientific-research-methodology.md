# 科研方法论

> 假设驱动的科学研究方法，适用于量化研究、机器学习实验及一般性科研工作。

---

## 一、科学方法核心框架

```
观察现象 → 提出问题 → 形成假设 → 设计实验 → 收集数据 → 分析结果 → 得出结论
    ↓           ↓           ↓           ↓           ↓           ↓           ↓
  发现异常   明确问题   可证伪预测   对照设计   质量保证   统计检验   接受/拒绝
```

---

## 二、假设驱动研究（Hypothesis-Driven Research）

### 2.1 什么是好假设？

**好假设的特征**：
1. **可证伪性**（Falsifiability）- 可以被实验证伪
2. **可检验性**（Testability）- 可设计实验验证
3. **具体性**（Specificity）- 明确、不含糊
4. **基于理论**（Theory-Grounded）- 有逻辑/理论支撑

### 2.2 假设的构建格式

```
标准格式：
"如果 [自变量变化]，那么 [因变量变化]，因为 [理论机制]"

示例（量化场景）：
"如果股票的换手率在过去 5 日显著上升（>2 倍标准差），
那么该股票未来 5 日收益率将显著为正，
因为高换手率反映了新信息流入和机构建仓行为。"
```

### 2.3 假设的类型

| 类型 | 定义 | 示例 |
|------|------|------|
| 研究假设 (H1) | 预期存在的效应 | "因子 A 能预测收益" |
| 零假设 (H0) | 无效应/无差异 | "因子 A 与收益无关" |
| 方向性假设 | 预测效应方向 | "因子 A 与收益正相关" |
| 非方向性假设 | 只预测有效应 | "因子 A 与收益相关" |

### 2.4 假设构建流程

```
1. 文献回顾
   ↓
   了解已有研究和理论
   
2. 观察现象
   ↓
   发现异常/规律/问题
   
3. 形成初步想法
   ↓
   基于理论/直觉/经验
   
4. 精炼为可检验假设
   ↓
   明确变量、关系、方向
   
5. 设计验证实验
   ↓
   确定数据、方法、指标
```

### 2.5 量化研究中的假设示例

#### 因子有效性假设
```
H1: "低市盈率（PE）股票组合在未来 6 个月的收益显著高于高 PE 股票组合"
H0: "PE 与未来收益无显著关系"

检验方法：
- 构建 PE 分组（十分位）
- 计算多空组合收益（Top - Bottom）
- t 检验收益是否显著不为 0
```

#### 市场异象假设
```
H1: "财报公布后存在漂移现象（PEAD），超预期股票在公布后 30 日持续跑赢"
H0: "市场即时消化财报信息，无漂移"

检验方法：
- 定义超预期（实际 EPS vs 一致预期）
- 事件研究法计算 CAR（累计异常收益）
- 检验 CAR 是否显著
```

#### 模型改进假设
```
H1: "在 XGBoost 模型中加入情绪因子，IC 将提升>0.01"
H0: "情绪因子无增量信息"

检验方法：
- 基准模型 vs 增强模型
- 样本外对比 IC
- 使用 Diebold-Mariano 检验显著性
```

---

## 三、对照实验设计（Controlled Experiments）

### 3.1 实验设计核心原则

| 原则 | 说明 | 实施方法 |
|------|------|----------|
| 对照（Control） | 有比较基准 | 设置对照组/基线模型 |
| 随机（Randomization） | 消除系统偏差 | 随机划分、随机采样 |
| 重复（Replication） | 确保可靠性 | 多次实验、交叉验证 |
| 盲法（Blinding） | 避免主观偏差 | 隐藏分组信息（如适用） |

### 3.2 实验组与对照组设计

```
实验设计基本结构：

对照组 (Control Group)      实验组 (Treatment Group)
      ↓                            ↓
  基线条件                    施加干预
      ↓                            ↓
  测量结果 Y0                测量结果 Y1
      ↓                            ↓
          效应 = Y1 - Y0
```

### 3.3 量化研究中的对照设计

#### 3.3.1 因子有效性检验
```python
# 对照组：不使用该因子
# 实验组：加入该因子

# 基准策略
benchmark_return = backtest(strategy_without_factor)

# 实验策略
treatment_return = backtest(strategy_with_factor)

# 效应量
alpha = treatment_return - benchmark_return

# 统计检验
from scipy import stats
t_stat, p_value = stats.ttest_ind(
    treatment_returns,
    benchmark_returns
)
print(f"p-value: {p_value:.4f}")
```

#### 3.3.2 模型对比实验
```python
# A/B 测试框架
from sklearn.model_selection import cross_val_score

# 模型 A（基线）
scores_a = cross_val_score(model_a, X, y, cv=5, scoring='neg_mse')

# 模型 B（实验）
scores_b = cross_val_score(model_b, X, y, cv=5, scoring='neg_mse')

# 配对 t 检验
from scipy import stats
t_stat, p_value = stats.ttest_rel(scores_a, scores_b)
print(f"模型 B 显著优于模型 A: {p_value < 0.05}")
```

#### 3.3.3 参数敏感性实验
```python
# 控制变量法：每次只改变一个参数
base_params = {'learning_rate': 0.05, 'max_depth': 6, 'n_estimators': 200}

# 实验 1：测试学习率
for lr in [0.01, 0.05, 0.1, 0.2]:
    params = {**base_params, 'learning_rate': lr}
    score = evaluate(params)
    record_result('learning_rate', lr, score)

# 实验 2：测试深度（保持学习率最优）
optimal_lr = 0.05  # 从实验 1 得到
for depth in [3, 5, 7, 10]:
    params = {**base_params, 'learning_rate': optimal_lr, 'max_depth': depth}
    score = evaluate(params)
    record_result('max_depth', depth, score)
```

### 3.4 时间序列实验设计要点

#### 3.4.1 训练/验证/测试集划分
```
时间顺序划分（严禁随机打乱！）：

|---- 训练集 (60%) ----|-- 验证集 (20%) --|-- 测试集 (20%) --|
2018-01-01          2021-12-31        2023-12-31        2024-12-31
     ↓                    ↓                    ↓
  模型拟合            调参选择            最终评估
```

#### 3.4.2 滚动窗口验证（Walk-Forward）
```python
# 滚动回测框架
def walk_forward_backtest(data, train_window=252, test_window=63, step=21):
    results = []
    
    for start in range(0, len(data) - train_window - test_window, step):
        train_end = start + train_window
        test_end = train_end + test_window
        
        train_data = data[start:train_end]
        test_data = data[train_end:test_end]
        
        # 训练
        model = train(train_data)
        
        # 测试
        pred = predict(model, test_data)
        actual = get_actual(test_data)
        
        results.append(evaluate(pred, actual))
    
    return aggregate_results(results)
```

#### 3.4.3 避免数据泄露
```python
# ❌ 错误：使用了未来信息
df['ma_5'] = df['close'].rolling(5).mean()  # 包含当日
df['return_tomorrow'] = df['close'].shift(-1) / df['close'] - 1

# ✅ 正确：只用历史信息
df['ma_5'] = df['close'].shift(1).rolling(5).mean()  # 昨日及之前
df['return_today'] = df['close'] / df['close'].shift(1) - 1
```

---

## 四、统计检验方法

### 4.1 常用统计检验

| 检验 | 用途 | 前提条件 |
|------|------|----------|
| t 检验 | 比较两组均值 | 正态分布、方差齐性 |
| 卡方检验 | 分类变量独立性 | 期望频数>5 |
| ANOVA | 多组均值比较 | 正态、方差齐性 |
| Mann-Whitney U | 非参数两样本 | 无分布假设 |
| Wilcoxon | 非参数配对 | 无分布假设 |

### 4.2 量化研究中的统计检验

#### 4.2.1 收益显著性检验
```python
from scipy import stats
import numpy as np

# 单样本 t 检验（收益是否显著不为 0）
returns = strategy_returns
t_stat, p_value = stats.ttest_1samp(returns, 0)
print(f"收益显著性：p={p_value:.4f}, 显著={p_value < 0.05}")

# 置信区间
mean = np.mean(returns)
std = np.std(returns, ddof=1)
n = len(returns)
ci_95 = (mean - 1.96 * std / np.sqrt(n), mean + 1.96 * std / np.sqrt(n))
print(f"95% 置信区间：{ci_95}")
```

#### 4.2.2 策略对比检验
```python
# 配对 t 检验（两个策略收益对比）
strategy_a_returns = ...
strategy_b_returns = ...

t_stat, p_value = stats.ttest_rel(strategy_a_returns, strategy_b_returns)
print(f"策略 A vs B: p={p_value:.4f}")

# Diebold-Mariano 检验（预测能力对比）
from arch.bootstrap import StationaryBootstrap
# 或使用 dm_test 包
```

#### 4.2.3 IC 显著性检验
```python
# IC 时间序列的 t 检验
ic_series = calculate_ic_series(predictions, actuals)
ic_mean = np.mean(ic_series)
ic_std = np.std(ic_series, ddof=1)
t_stat = ic_mean / (ic_std / np.sqrt(len(ic_series)))
p_value = 2 * (1 - stats.t.cdf(abs(t_stat), len(ic_series)-1))

print(f"IC 均值：{ic_mean:.4f}, t 统计量：{t_stat:.2f}, p 值：{p_value:.4f}")
print(f"IC 显著性：{'显著' if p_value < 0.05 else '不显著'}")
```

### 4.3 多重检验校正

当进行多次假设检验时，需校正 p 值以避免假阳性：

```python
from statsmodels.stats.multitest import multipletests

# 原始 p 值
p_values = [0.01, 0.03, 0.04, 0.05, 0.10]

# Bonferroni 校正（保守）
reject_bonf, pvals_bonf, _, _ = multipletests(p_values, method='bonferroni')

# Benjamini-Hochberg 校正（控制 FDR，推荐）
reject_bh, pvals_bh, _, _ = multipletests(p_values, method='fdr_bh')

print(f"Bonferroni 显著：{sum(reject_bonf)}")
print(f"BH-FDR 显著：{sum(reject_bh)}")
```

---

## 五、实验可复现性

### 5.1 可复现性要素

| 要素 | 要求 | 实施方法 |
|------|------|----------|
| 代码 | 版本控制 | Git + 标签 |
| 数据 | 可获取 | 数据版本管理 |
| 环境 | 可重建 | requirements.txt / Docker |
| 随机性 | 可重现 | 固定随机种子 |
| 配置 | 可追溯 | 配置文件 + 实验日志 |

### 5.2 实验记录模板

```markdown
## 实验记录 #001

**日期**: 2026-03-01
**研究者**: [姓名]
**假设**: [清晰陈述假设]

### 实验设计
- **自变量**: [ manipulated variable ]
- **因变量**: [ measured outcome ]
- **控制变量**: [ controlled variables ]
- **对照组**: [ control condition ]
- **实验组**: [ treatment condition ]

### 数据
- **数据来源**: [ source ]
- **时间范围**: [ start ] - [ end ]
- **样本量**: [ n ]
- **预处理**: [ preprocessing steps ]

### 方法
- **模型**: [ model specification ]
- **参数**: [ hyperparameters ]
- **验证方法**: [ cross-validation scheme ]

### 结果
- **主要指标**: [ metric values ]
- **统计检验**: [ test statistics, p-values ]
- **效应量**: [ effect size ]

### 结论
- [ ] 假设被支持
- [ ] 假设被拒绝
- [ ] 结果不确定

### 备注
[ observations, limitations, next steps ]
```

### 5.3 实验管理工具

```python
# 使用 MLflow 管理实验
import mlflow

mlflow.set_experiment("quant_factor_research")

with mlflow.start_run(run_name="momentum_factor_v1"):
    # 记录参数
    mlflow.log_param("lookback_period", 20)
    mlflow.log_param("holding_period", 5)
    
    # 记录指标
    mlflow.log_metric("ic_mean", 0.045)
    mlflow.log_metric("icir", 0.62)
    mlflow.log_metric("sharpe", 1.35)
    
    # 记录模型
    mlflow.sklearn.log_model(model, "model")
    
    # 记录 artifacts
    mlflow.log_artifact("results/backtest_report.pdf")
```

---

## 六、因果推断基础

### 6.1 相关 vs 因果

```
⚠️ 警示：相关性 ≠ 因果性

观察到的关系可能源于：
1. A → B（真因果）
2. B → A（反向因果）
3. C → A 且 C → B（混淆变量）
4. 偶然（假相关）
```

### 6.2 因果识别策略

| 方法 | 原理 | 适用场景 |
|------|------|----------|
| 随机实验 | 随机分配处理 | A/B 测试 |
| 自然实验 | 外生冲击 | 政策变化 |
| 工具变量 | 寻找外生变异 | 内生性问题 |
| 双重差分 | 处理组 vs 对照组前后对比 | 政策评估 |
| 断点回归 | 利用阈值 discontinuity | 评分/资格阈值 |
| 匹配方法 | 构造可比对照组 | 观察性研究 |

### 6.3 量化研究中的因果思考

```
示例：研究"高管增持"对"股价"的影响

❌ 错误解读：
"高管增持后股价上涨，所以增持导致上涨"

✅ 正确思考：
1. 是否存在反向因果？（预期上涨所以增持）
2. 是否有混淆变量？（公司基本面好同时导致增持和上涨）
3. 如何识别因果？
   - 使用工具变量（如：高管个人流动性需求）
   - 匹配方法（匹配相似公司）
   - 双重差分（增持 vs 未增持公司）
```

---

## 七、研究论文结构

### 7.1 标准结构

```
1. 引言 (Introduction)
   - 研究问题
   - 贡献与创新
   - 主要发现

2. 文献综述 (Literature Review)
   - 相关研究
   - 研究空白

3. 假设发展 (Hypothesis Development)
   - 理论基础
   - 研究假设

4. 数据与方法 (Data & Methodology)
   - 数据来源
   - 变量定义
   - 模型设定

5. 实证结果 (Empirical Results)
   - 描述性统计
   - 主回归结果
   - 稳健性检验

6. 结论 (Conclusion)
   - 主要发现
   - 实践意义
   - 研究局限
```

### 7.2 研究报告检查清单

- [ ] 研究问题清晰明确
- [ ] 假设有理论支撑
- [ ] 实验设计合理
- [ ] 数据质量可靠
- [ ] 方法适当
- [ ] 统计检验正确
- [ ] 稳健性检验充分
- [ ] 结论不过度推断
- [ ] 局限性诚实说明

---

## 八、常见误区

### ❌ 科研错误
1. **HARKing**（Hypothesizing After Results Known）- 先做实验再编假设
2. **p-hacking** - 反复尝试直到显著
3. **选择性报告** - 只报显著结果
4. **过度推断** - 超出数据支持范围
5. **忽略效应量** - 只看显著性不看实际意义

### ✅ 科研规范
1. 预先注册假设（如适用）
2. 报告所有检验结果
3. 报告效应量和置信区间
4. 进行稳健性检验
5. 诚实说明局限性

---

## 九、推荐资源

### 书籍
- 《研究是一门艺术》- Wayne C. Booth
- 《统计学图鉴》- 栗原伸一
- 《Mostly Harmless Econometrics》- Angrist & Pischke

### 在线资源
- Coursera: Research Methods
- 知乎：科研方法论话题
- 各大学术期刊的方法论论文

---

*最后更新：2026-03-01*
*维护者：老师爪*
