# 偏好匹配分析

执行消费者偏好适配分析，基于4C理论评估产品与目标消费者的匹配度。

## 参数

- `$ARGUMENTS`: 产品数据文件路径（JSON格式）

## 执行流程

1. **加载数据**
   - 读取 `$ARGUMENTS` 指定的产品数据文件
   - 如未指定路径，提示用户提供

2. **执行偏好分析**
   - 调用 `preference-alignment` 技能
   - 执行4C维度分析：
     - Consumer (消费者): 目标人群、购买动机
     - Cost (成本): 价格敏感度、性价比感知
     - Convenience (便利性): 渠道便捷性、物流体验
     - Communication (沟通): 品牌认知、口碑传播

3. **输出结果**
   - 显示偏好匹配度分数 (0-100)
   - 显示匹配等级
   - 显示消费者画像
   - 输出优化建议

## 输出格式

```
## 消费者偏好匹配分析

**产品**: {product_name}

### 匹配度评估
- **总匹配分**: {score}分
- **匹配等级**: {match_level}

### 4C分析结果

#### Consumer (消费者)
- 目标人群: {target_audience}
- 购买动机: {purchase_motivations}
- 评分: {consumer_score}分

#### Cost (成本)
- 价格敏感度: {price_sensitivity}
- 性价比感知: {value_perception}
- 评分: {cost_score}分

#### Convenience (便利性)
- 渠道可达性: {channel_accessibility}
- 物流体验: {logistics_experience}
- 评分: {convenience_score}分

#### Communication (沟通)
- 品牌认知度: {brand_awareness}
- 口碑状态: {word_of_mouth}
- 评分: {communication_score}分

### 消费者画像
- **人口统计**: {demographics}
- **消费行为**: {behaviors}
- **心理特征**: {psychographics}
- **媒介习惯**: {media_habits}

### 偏好差距
- 功能差距: {function_gap}
- 情感差距: {emotion_gap}
- 价格差距: {price_gap}

### 优化建议
{optimization_suggestions}
```

## 使用示例

```
/preference-match data/product.json
/preference-match output/processed_data.json
```

## 注意事项

- 确保产品数据包含评论和价格信息
- 评论越多，分析越准确
- 如有竞品数据，可进行更深入的对比分析