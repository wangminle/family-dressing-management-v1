---
name: garment-query
description: 家庭衣橱查询技能。当用户问「我有哪些外套」「有没有冲锋衣」「这件衣服详情」时使用。调用 wardrobe find / show。
---

# 衣橱查询（garment-query）

## 适用场景

- 「爸爸有哪些外套？」
- 「家里有没有黑色 T 恤？」
- 「查一下 ID 5 那件是什么？」
- 「冬装有多少件？」

## 执行步骤

### 关键词 / 品类

```bash
wardrobe find --keyword "冲锋衣"
wardrobe find --category outerwear --member-id 1
wardrobe find --season winter --color 黑
wardrobe find --category shoes
```

### 详情

```bash
wardrobe show --id 5
```

### 多结果消歧

列出前 5 条让用户选 ID，再 `show --id`。

## 回复规范

找到 1 件：

> 有的！「{name}」（ID {id}），{category}/{sub_category}，{primary_color}，季节 {seasons}。

未找到：

> 衣橱里还没有符合条件的衣服。要我帮你登记一件吗？

## 品类映射（自然语言 → CLI）

| 用户说法 | --category / --keyword |
|---|---|
| 外套 / 冲锋衣 / 皮肤衣 | outerwear 或 keyword |
| T恤 / 短袖 / 衬衫 | top 或 sub_category |
| 鞋 / 运动鞋 | shoes |
| 内衣 / 秋衣秋裤 | underwear / keyword |
