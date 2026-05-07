# 选品策略生成

基于分析结果生成选品决策建议和优化方案。

## 参数

- `$ARGUMENTS`: 产品数据文件路径（JSON格式）

## 执行流程

1. **加载数据**
   - 读取 `$ARGUMENTS` 指定的产品数据文件
   - 如未指定路径，提示用户提供

2. **前置分析检查**
   - 检查是否已有负面因素分析结果
   - 检查是否已有偏好分析结果
   - 如缺失，提示先执行相应分析

3. **策略生成**
   - 调用 `selection-strategy` 技能
   - 综合风险和偏好分析结果
   - 生成选品评级 (A/B/C/D)
   - 提炼差异化卖点
   - 制定行动计划

4. **输出报告**
   - 输出选品评级和评分
   - 输出核心优化建议
   - 输出营销渠道建议
   - 输出行动计划

## 输出格式

```
## 选品策略报告

**产品**: {product_name}

### 选品评级
- **评级**: {rating}级
- **评分**: {score}分
- **置信度**: {confidence}

### 核心评估
- **风险评分**: {risk_score}分 ({risk_level})
- **偏好匹配**: {preference_score}分 ({match_level})
- **综合评估**: {overall_assessment}

### 优化建议

#### 产品层面
{product_suggestions}

#### 价格层面
{price_suggestions}

#### 营销层面
{marketing_suggestions}

### 差异化卖点

#### 核心卖点
{core_selling_points}

#### 次要卖点
{secondary_selling_points}

### 营销渠道建议
{marketing_channels}

### 行动计划

#### 立即执行
{immediate_actions}

#### 短期计划 (1-3月)
{short_term_actions}

#### 长期规划 (3-12月)
{long_term_actions}

### 预期效果
- 销量预期提升: {sales_forecast}
- 风险降低预期: {risk_reduction}
```

## 输出报告

将策略结果保存为 JSON，然后使用 report-exporter 生成 Markdown 和 HTML 报告：
```
# 保存策略结果到 JSON 文件
# 然后用 report-exporter 生成两份报告
python .claude/skills/report-exporter/scripts/reporter.py -i <策略数据.json> -o <策略报告> -f markdown
python .claude/skills/report-exporter/scripts/reporter.py -i <策略数据.json> -o <策略报告> -f html
```

## 使用示例

```
/generate-strategy data/product.json
/generate-strategy output/analysis_result.json
```

## 注意事项

- 建议先执行 `/risk-check` 和 `/preference-match` 获取完整分析
- 策略建议仅供参考，需结合实际情况调整
- 定期重新评估，适应市场变化