# 小红书调研

搜索小红书上产品相关笔记，分析内容趋势和消费者洞察。

## 参数

- `$ARGUMENTS`: 搜索关键词或产品名称

## 执行流程

1. **增强功能检测**
   - 检测小红书Skills是否可用
   - 显示当前数据模式（增强模式/模拟模式）

2. **执行搜索**
   - 按关键词搜索相关笔记
   - 获取热门笔记列表
   - 分析点赞、收藏、评论数据

3. **消费者洞察**
   - 分析评论情感分布
   - 提取用户痛点
   - 识别热门内容趋势

4. **输出结果**
   - 热门笔记摘要
   - 情感分析结果
   - 改进建议

## 输出格式

```
## 小红书调研报告

**关键词**: {keyword}
**数据模式**: {mode}
**搜索时间**: {time}

### 搜索概况
- 相关笔记数: {total_notes}
- 数据来源: {data_source}

### 热门笔记 TOP 5
{hot_notes_list}

### 消费者情感分析
- 正面评价: {positive_ratio}%
- 负面评价: {negative_ratio}%
- 中性评价: {neutral_ratio}%

**正面关键词**: {positive_keywords}
**负面关键词**: {negative_keywords}

### 用户痛点
{pain_points}

### 内容趋势
- 热门选题: {hot_topics}
- 热门标签: {hot_tags}
- 内容形式偏好: {formats}

### 调研洞察
{insights}
```

## 使用示例

```
/xhs-research 莲藕粉
/xhs-research 有机农产品
/xhs-research 广西特产
```

## 注意事项

- 增强模式需安装 xiaohongshu-skills
- 未安装时使用模拟分析模式
- 结果仅供参考，需结合实际情况判断