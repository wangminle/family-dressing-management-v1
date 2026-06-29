---
name: tag-manager
description: 服装标签管理技能。当用户说「改成冬装」「颜色不对」「确认这件识别结果」「修正标签」时使用。调用 wardrobe tag / confirm。
---

# 标签管理（tag-manager）

## 适用场景

- 「把我刚才那件改成冬装」
- 「这不是 T 恤，是衬衫」
- 「颜色应该是藏青不是黑」
- 「确认，识别对了」

## 执行步骤

### 修正标签

```bash
wardrobe tag --id 12 --season winter
wardrobe tag --id 12 --category outerwear --sub-category 冲锋衣
wardrobe tag --id 12 --color 藏青 --name "藏青冲锋衣"
wardrobe tag --id 12 --member-id 2
```

多季节：`--season spring,autumn`

### 确认识别

```bash
wardrobe confirm --id 12
```

## 回复规范

修正后：

> 已更新 ID {id}：{name}，{category}/{sub_category}，{primary_color}，季节 {seasons}。

确认后：

> 已确认 ID {id} 的识别结果，标签已锁定。

## 与 garment-intake 协作

入库后 `needs_confirmation=true` → 用户说「对的」→ `confirm`；说「不对，是 XX」→ `tag` 再 `confirm`。
