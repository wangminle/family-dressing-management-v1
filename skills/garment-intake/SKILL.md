---
name: garment-intake
description: 家庭服装入库技能。当用户发送衣服照片、购物链接、或说「买了这件/入库/登记衣服」时使用。调用 wardrobe CLI 完成识别与落库。
---

# 服装入库（garment-intake）

## 适用场景

- 发送服装照片
- 发送淘宝/京东/优衣库等购物链接
- 「帮我把这件冲锋衣登记一下，爸爸的」
- 「新买的白 T，夏天穿」

## 前置检查

```bash
wardrobe health
```

## 信息收集

| 字段 | 必填 | 说明 |
|---|---|---|
| 照片 / 链接 | 二选一 | 至少一种 |
| member / member-id | 推荐 | 归属谁 |
| hint-season / category | 可选 | 提高识别准确率 |

## 执行步骤

### 1. 照片入库

```bash
wardrobe add --image /path/to/photo.jpg --member 爸爸 --hint-season summer --sub-category T恤
```

### 2. 链接入库

```bash
wardrobe add --url "https://item.taobao.com/..." --member 妈妈
```

### 3. 识别后需确认

若返回 `needs_confirmation: true`：

> 已登记「{name}」，识别为 {category}/{sub_category}、{color}。请确认是否正确？

用户确认后：

```bash
wardrobe confirm --id {garment_id}
```

用户要改标签 → 转 **tag-manager** 技能。

## 回复规范

成功：

> 已登记「{name}」（{category}/{sub_category}，{primary_color}），衣橱 ID {id}。{需确认则提示 confirm}

链接失败：

> 无法抓取链接主图，请直接发一张实物照片。

## 禁止事项

- 不要跳过 CLI 直接写数据库
- 识别存疑时先 confirm 再批量入库
