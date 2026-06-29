# 数据库 Schema 对照与一期细化

> 日期：2026-06-26 · 对照参考：[wardrowbe](https://github.com/Anyesh/wardrowbe)

## 1. 表清单（11 张）

| 表 | 用途 | 一期 |
|---|---|:---:|
| members | 家庭成员 | ✅ |
| garments | 服装主表 | ✅ |
| tags / garment_tags | 自由标签 | ✅ |
| tag_vocab | 预置词表 | ✅ |
| garment_images | 多图 | ✅ 模型 |
| recognition_jobs | 识别任务 | ✅ |
| attachments | 通用附件 | ✅ 模型 |
| custom_fields | EAV 扩展 | ✅ 模型 |
| operation_logs | 操作审计 | ✅ 模型 |

## 2. garments 核心字段

| 字段 | 类型 | wardrowbe 近似 | 说明 |
|---|---|---|---|
| name | TEXT | item.name | 显示名 |
| category | TEXT | category | top/outerwear/... |
| sub_category | TEXT | subcategory | 冲锋衣/T恤 |
| primary_color | TEXT | color | 主色 |
| seasons | JSON | season[] | 多季节 |
| member_id | FK | user_id | 归属 |
| image_path | TEXT | image_url | 处理后图 |
| recognition_confirmed | BOOL | — | 人工确认 |
| source / source_url | TEXT | — | photo/url |

## 3. 与 wardrowbe 差异

| 项 | wardrowbe | 我们 |
|---|---|---|
| 入口 | Web UI | IM + Agent + CLI |
| 识别 | 多 Provider | YOLO26n + VLM + 启发式 |
| 穿搭推荐 | 有 | 二期 |
| 穿着记录 | 有 | 二期 wear_logs |

## 4. API 与表映射

| API | 主要表 |
|---|---|
| POST /garments/intake | garments + recognition_jobs |
| PATCH /garments/{id} | garments + garment_tags |
| POST /garments/{id}/confirm | garments |
| GET /stats | garments 聚合 |

## 5. 迁移

初始迁移：`alembic/versions/89acd7b8798c_initial_schema.py`
