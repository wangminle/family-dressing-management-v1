---
name: closet-report
description: 衣橱统计技能。当用户问「家里有多少衣服」「各品类分布」「待确认的有几件」时使用。调用 wardrobe stats。
---

# 衣橱统计（closet-report）

## 适用场景

- 「家里一共有多少件衣服？」
- 「各品类有多少？」
- 「还有多少件没确认？」
- 「谁的衣服最多？」

## 执行

```bash
wardrobe stats
```

返回：`total_garments`、`by_category`、`by_season`、`by_color`、`by_member`、`unconfirmed_count`

## 回复规范

用 2～4 句自然语言概括，不要 dump 整段 JSON。

示例：「目前衣橱共 42 件，外套 8 件、上装 15 件；待确认识别 3 件。爸爸 20 件、妈妈 15 件。」
