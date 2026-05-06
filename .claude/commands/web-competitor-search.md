# 互联网竞品搜索

搜索电商平台上的竞品信息，分析价格分布和市场趋势。

## 参数

- `$ARGUMENTS`: 搜索关键词，可指定平台 (如: `莲藕粉 taobao` 或 `莲藕粉 all`)

## 执行流程

1. **平台选择**
   - 支持平台: 淘宝、京东、拼多多
   - 默认搜索所有平台
   - 可指定单个平台

2. **执行搜索**
   - 搜索产品价格和销量
   - 收集评价信息
   - 分析竞品店铺

3. **价格分析**
   - 价格区间统计
   - 平均价格计算
   - 价格分布分析

4. **竞品洞察**
   - 竞争程度评估
   - 定价建议
   - 差异化机会

## 输出格式

```
## 互联网竞品情报

**关键词**: {keyword}
**搜索平台**: {platforms}
**搜索时间**: {time}

### 竞品列表 TOP 5
{products_list}

### 价格分析
- 最低价: ¥{min_price}
- 最高价: ¥{max_price}
- 平均价: ¥{avg_price}

**价格分布**:
{price_distribution}

### 评价分析
**好评关键词**: {positive_keywords}
**差评痛点**: {negative_keywords}

### 市场趋势
- 热门产品类型: {hot_products}
- 新兴趋势: {new_trends}
- 季节性特征: {seasonal}

### 竞争情报
- 竞争程度: {competition_level}
- 定价建议: {pricing_suggestion}
- 差异化机会: {opportunities}
```

## 使用示例

```
/web-competitor-search 莲藕粉
/web-competitor-search 有机食品 taobao
/web-competitor-search 农产品 jd
/web-competitor-search 特产 all
```

## 注意事项

- 数据为模拟分析，实际应用需接入真实API
- 价格信息仅供参考，以实际平台为准
- 定期更新以获取最新市场动态