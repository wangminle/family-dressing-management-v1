# 家庭服装管理系统 — 项目分解计划（WBS）

> 版本：v1.0  
> 日期：2026-06-26  
> 关联：[设计方案](./家庭服装管理系统-设计方案.md) · [参考项目调研](./参考项目调研.md)

---

## 0. WBS 说明

- **WBS 编码**：`1.x` 阶段 → `1.x.y` 工作包 → `1.x.y.z` 可交付任务
- **优先级**：P0 必做 / P1 应做 / P2 可延期
- **工期估算**：以「人·天」计，假设 1 名全栈开发者；可与图书系统复用基础设施，部分任务可并行
- **验收口径**：每个 Milestone 有明确「完成定义（DoD）」

---

## 1. 项目总览

```
家庭服装管理系统 V1
├── 1.0 规划与调研          ✅ 本文档 + 设计方案
├── 1.1 一期 MVP（盘点入库 + 分类 + Agent 链路）  ✅ 已完成 2026-06-26
│   ├── M1  后端骨架与数据模型          ✅
│   ├── M2  识别 Pipeline（VLM + 链接） ✅
│   ├── M3  wardrobe CLI               ✅
│   ├── M4  Skills 编写                 ✅
│   ├── M5  Agent/IM 联调验收           ✅（文档+自动化；IM 手工待 OpenClaw）
│   └── M6  Home Server 部署            ✅
├── 1.2 二期（穿搭 + 穿着记录）     待启动
└── 1.3 三期（可视化 + 换季 + YOLO 闭环）  待启动
```

---

## 2. 一期 WBS 详表

### 1.0 规划与调研（已完成）

| WBS | 任务 | 交付物 | 优先级 | 估时 | 状态 |
|---|---|---|---|---|---|
| 1.0.1 | GitHub 同类项目调研（>300 star + 近似参考） | 参考项目调研.md | P0 | 0.5d | ✅ |
| 1.0.2 | 总体设计方案 | 家庭服装管理系统-设计方案.md | P0 | 1d | ✅ |
| 1.0.3 | WBS 分解计划 | 本文档 | P0 | 0.5d | ✅ |
| 1.0.4 | 标签词表初稿（季节/品类/款式/颜色） | 设计方案 §4 + tag_vocab 种子数据 | P0 | 0.5d | ✅（设计内） |
| 1.0.5 | 深挖 wardrowbe 架构与数据模型 | 调研笔记 / Schema 对照 | P1 | 1d | ✅ |

**DoD**：设计方案评审通过，WBS 与里程碑对齐。

---

### 1.1.1 M1 — 后端骨架与数据模型

| WBS | 任务 | 交付物 | 依赖 | 优先级 | 估时 |
|---|---|---|---|---|---|
| 1.1.1.1 | 初始化 monorepo 目录结构 | `backend/` `cli/` `skills/` `deploy/` `docs/` | 1.0 | P0 | 0.5d |
| 1.1.1.2 | FastAPI 应用骨架 + 配置 + 健康检查 | `app/main.py` `config.py` `GET /health` | 1.1.1.1 | P0 | 0.5d |
| 1.1.1.3 | SQLAlchemy 模型：members, garments, tags, garment_tags | `app/models/` | 1.1.1.2 | P0 | 1d |
| 1.1.1.4 | 扩展表：garment_images, attachments, custom_fields, tag_vocab, recognition_jobs, operation_logs | `app/models/extension.py` | 1.1.1.3 | P0 | 1d |
| 1.1.1.5 | Alembic 初始迁移 | `alembic/versions/xxx_initial.py` | 1.1.1.4 | P0 | 0.5d |
| 1.1.1.6 | 文件存储服务（原图/抠图/缩略图路径规范） | `app/services/storage.py` | 1.1.1.2 | P0 | 0.5d |
| 1.1.1.7 | tag_vocab 种子数据（季节/品类/颜色/场合） | `alembic/data/tag_vocab.json` 或 seed 脚本 | 1.1.1.5 | P0 | 0.5d |
| 1.1.1.8 | 基础 CRUD API：garments 列表/详情/PATCH/DELETE | `app/api/v1/garments.py` | 1.1.1.5 | P0 | 1d |
| 1.1.1.9 | members API | `app/api/v1/members.py` | 1.1.1.5 | P1 | 0.5d |

**M1 DoD**：
- `alembic upgrade head` 成功，核心表就绪
- `GET /health` 返回 DB 连通状态
- `POST/GET/PATCH /garments` 手动 CRUD 可用
- tag_vocab 可查询

**M1 合计**：约 **6.5 人·天**

---

### 1.1.2 M2 — 识别 Pipeline（VLM + 链接 + 可选 YOLO）

| WBS | 任务 | 交付物 | 依赖 | 优先级 | 估时 |
|---|---|---|---|---|---|
| 1.1.2.1 | 图片预处理（压缩/旋转/缩略图） | `app/services/image_prep.py` | M1 | P0 | 0.5d |
| 1.1.2.2 | rembg 背景移除集成 | `app/services/background_removal.py` | 1.1.2.1 | P1 | 0.5d |
| 1.1.2.3 | VLM 识别服务（结构化 JSON 输出：品类/颜色/季节/款式） | `app/services/garment_recognition.py` | 1.1.2.1 | P0 | 1.5d |
| 1.1.2.4 | 识别 Prompt 模板 + 结果校验/归一化（映射 tag_vocab） | `app/services/tag_normalizer.py` | 1.1.2.3 | P0 | 1d |
| 1.1.2.5 | 购物链接解析（OG/meta/常见电商） | `app/services/url_intake.py` | M1 | P0 | 1d |
| 1.1.2.6 | 异步识别任务 recognition_jobs（pending→analyzing→ready） | `app/services/recognition_queue.py` | 1.1.2.3 | P0 | 1d |
| 1.1.2.7 | POST /api/v1/garments/intake（multipart + JSON 双入口） | `app/api/v1/intake.py` | 1.1.2.3–6 | P0 | 1d |
| 1.1.2.8 | POST /api/v1/garments/{id}/confirm | `app/api/v1/garments.py` | 1.1.2.7 | P0 | 0.5d |
| 1.1.2.9 | 【可选】YOLO 检测微服务 /recognize/detect | `app/services/yolo_detect.py` | 1.1.2.1 | P2 | 2d |
| 1.1.2.10 | 【可选】YOLO→VLM 裁切协作逻辑 | intake pipeline 分支 | 1.1.2.9 | P2 | 1d |

**M2 DoD**：
- 上传照片 → 异步识别 → 落库 garments + 标签
- 粘贴淘宝/京东链接 → 抓主图 → 识别 → 落库
- `recognition_confirmed=false` 时可 PATCH 修正
- 识别失败有明确错误码与用户可读消息

**M2 合计（不含 YOLO）**：约 **6.5 人·天** · 含 YOLO 可选 +3d

---

### 1.1.3 M3 — wardrobe CLI

| WBS | 任务 | 交付物 | 依赖 | 优先级 | 估时 |
|---|---|---|---|---|---|
| 1.1.3.1 | CLI 框架 + HTTP 客户端 + JSON 输出 | `cli/wardrobe/main.py` `client.py` | M1 | P0 | 0.5d |
| 1.1.3.2 | `wardrobe doctor` 环境自检 | `cli/wardrobe/doctor.py` | 1.1.3.1 | P0 | 0.5d |
| 1.1.3.3 | `wardrobe add`（--image / --url / --member / --hint-*） | `cli/wardrobe/add.py` | M2 | P0 | 1d |
| 1.1.3.4 | `wardrobe find` / `wardrobe show` | `cli/wardrobe/query.py` | M1 | P0 | 0.5d |
| 1.1.3.5 | `wardrobe tag` / `wardrobe confirm` | `cli/wardrobe/tag.py` | M2 | P0 | 0.5d |
| 1.1.3.6 | `wardrobe stats` | `cli/wardrobe/stats.py` | M1 | P1 | 0.5d |
| 1.1.3.7 | CLI 打包（pyproject.toml / entry point） | 可 `pip install -e cli` | 1.1.3.1 | P0 | 0.5d |

**M3 DoD**：
- 全部 CLI 命令对后端 API 端到端可用
- 输出稳定 JSON + 非零 exit code 表错误
- `wardrobe doctor` 可诊断 API/VLM/rembg 状态

**M3 合计**：约 **4 人·天**

---

### 1.1.4 M4 — Skills 编写

| WBS | 任务 | 交付物 | 依赖 | 优先级 | 估时 |
|---|---|---|---|---|---|
| 1.1.4.1 | wardrobe-setup Skill | `skills/wardrobe-setup/SKILL.md` | M3 | P0 | 0.5d |
| 1.1.4.2 | garment-intake Skill（拍照/链接/描述入库） | `skills/garment-intake/SKILL.md` | M3 | P0 | 1d |
| 1.1.4.3 | garment-query Skill（自然语言查衣橱） | `skills/garment-query/SKILL.md` | M3 | P0 | 0.5d |
| 1.1.4.4 | tag-manager Skill（改标签/确认识别） | `skills/tag-manager/SKILL.md` | M3 | P0 | 0.5d |
| 1.1.4.5 | closet-report Skill（统计报表） | `skills/closet-report/SKILL.md` | M3 | P1 | 0.5d |
| 1.1.4.6 | skills/README 索引 | `skills/README.md` | 1.1.4.1–5 | P1 | 0.25d |

**M4 DoD**：
- Agent 平台可加载全部 Skill
- 每个 Skill 含：触发条件、所需参数、CLI 命令示例、回复模板
- 至少 3 条 happy path 手工走通（拍照入库/链接入库/查询）

**M4 合计**：约 **3.25 人·天**

---

### 1.1.5 M5 — Agent / IM 联调验收

| WBS | 任务 | 交付物 | 依赖 | 优先级 | 估时 |
|---|---|---|---|---|---|
| 1.1.5.1 | 对接 OpenClaw/Hermes，注册 wardrobe Skills | Agent 配置 | M4 | P0 | 0.5d |
| 1.1.5.2 | 飞书 Channel 端到端：发图入库 | 联调记录 | 1.1.5.1 | P0 | 1d |
| 1.1.5.3 | Telegram/WhatsApp 任选一 Channel 验证 | 联调记录 | 1.1.5.1 | P1 | 1d |
| 1.1.5.4 | 微信 Channel 可行性评估与接入方案 | 文档 | 1.1.5.1 | P2 | 1d |
| 1.1.5.5 | 端到端验收用例 10 条 | 验收清单 | M2–M4 | P0 | 1d |
| 1.1.5.6 | 识别错误人工修正流程验收 | 验收通过 | 1.1.5.5 | P0 | 0.5d |

**验收用例示例**：

1. 飞书发 T 恤照片 → 自动入库 + 回复标签摘要  
2. 发冲锋衣照片 → category=outerwear, sub=冲锋衣  
3. 发购物链接 → 抓图入库  
4. 说「把我刚才那件改成冬装」→ tag-manager 生效  
5. 问「爸爸有哪些外套」→ 返回列表  
6. 问「家里有多少双鞋」→ stats 回复  
7. 发模糊图 → 提示重拍或手工描述  
8. 同一成员连续入库 5 件 → 无重复/无崩溃  
9. 指定 member=孩子 → 归属正确  
10. confirm 流程 → recognition_confirmed=true  

**M5 DoD**：P0 用例 8/10 通过，P1 用例加分。

**M5 合计**：约 **5 人·天**

---

### 1.1.6 M6 — Home Server 部署

| WBS | 任务 | 交付物 | 依赖 | 优先级 | 估时 |
|---|---|---|---|---|---|
| 1.1.6.1 | Dockerfile + docker-compose.yml | `deploy/` | M1–M2 | P0 | 1d |
| 1.1.6.2 | 环境变量模板 .env.example | 含 VLM/Ollama/rembg 开关 | 1.1.6.1 | P0 | 0.25d |
| 1.1.6.3 | 数据卷：SQLite + 图片目录挂载 | compose volumes | 1.1.6.1 | P0 | 0.25d |
| 1.1.6.4 | backup.sh（SQLite + 图片打包） | `deploy/backup.sh` | 1.1.6.3 | P0 | 0.5d |
| 1.1.6.5 | systemd 单元或 compose 自启 | 运维文档 | 1.1.6.1 | P1 | 0.5d |
| 1.1.6.6 | README 快速开始 | 根目录 README.md | 全部 | P0 | 0.5d |

**M6 DoD**：
- Home Server 一键 `docker compose up -d` 跑通
- 重启后数据不丢
- backup/restore 文档可执行

**M6 合计**：约 **3 人·天**

---

## 3. 一期里程碑总览

| 里程碑 | 名称 | 工作包 | 估时 | 累计 |
|---|---|---|---|---|
| M1 | 后端骨架与数据模型 | 1.1.1 | 6.5d | 6.5d |
| M2 | 识别 Pipeline | 1.1.2 | 6.5d（+3d YOLO 可选） | 13d |
| M3 | wardrobe CLI | 1.1.3 | 4d | 17d |
| M4 | Skills | 1.1.4 | 3.25d | 20.25d |
| M5 | Agent/IM 联调 | 1.1.5 | 5d | 25.25d |
| M6 | 部署 | 1.1.6 | 3d | **28.25d** |

> **一期总计（P0）**：约 **28 人·天**（~6 周 × 1 人，或 3 周 × 2 人并行 M1/M2 部分任务）  
> **YOLO 可选模块**：+3 人·天，建议一期末尾或二期初插入

---

## 4. 二期 WBS 概要（待细化）

| WBS | 模块 | 核心交付 | 估时 |
|---|---|---|---|
| 2.1 | 穿着记录 | wear_logs API/CLI/Skill | 3d |
| 2.2 | 穿搭组合 | outfits + outfit_items | 4d |
| 2.3 | 天气穿搭推荐 | Open-Meteo + 推荐 Prompt + Skill | 5d |
| 2.4 | 定时提醒 | ntfy/IM cron 推送 | 2d |
| 2.5 | 购买记录 | purchase_records 完整链路 | 2d |
| 2.6 | 二期验收 | 10 条穿搭场景用例 | 2d |

**二期合计**：约 **18 人·天**

---

## 5. 三期 WBS 概要（待细化）

| WBS | 模块 | 核心交付 | 估时 |
|---|---|---|---|
| 3.1 | Web 衣橱墙 | 局域网封面网格 + 筛选 | 8d |
| 3.2 | 换季整理 | 季节切换清单 + Skill | 3d |
| 3.3 | YOLO 微调闭环 | recognition_feedback + 训练脚本 | 5d |
| 3.4 | 虚拟试衣调研 | POC（可选） | 3d |

**三期合计**：约 **19 人·天**（虚拟试衣可选）

---

## 6. 依赖关系图

```mermaid
graph TD
    P0[1.0 规划调研] --> M1[M1 后端骨架]
    M1 --> M2[M2 识别 Pipeline]
    M1 --> M3[M3 CLI]
    M2 --> M3
    M2 --> M4[M4 Skills]
    M3 --> M4
    M4 --> M5[M5 Agent联调]
    M2 --> M6[M6 部署]
    M3 --> M6
    M5 --> M6
    M6 --> P1[一期验收完成]
    P1 --> P2[二期 穿搭]
    P2 --> P3[三期 可视化]
```

---

## 7. 资源与复用

| 复用来源 | 复用内容 |
|---|---|
| home-bookshelf-management-v1 | FastAPI 项目结构、Alembic 模式、CLI 框架、deploy/backup、Skills 写法 |
| 家庭 Agent 平台 | Channel Adapter、UnifiedMessage、OpenClaw/Hermes |
| wardrowbe | AI 打标流程、家庭成员、异步识别状态机 |
| ai-closet | rembg pipeline、移动端体验（三期） |

---

## 8. 风险登记（WBS 级）

| ID | 风险 | 影响任务 | 缓解 |
|---|---|---|---|
| R1 | VLM 识别不稳定 | M2, M5 | tag_normalizer + 人工 confirm |
| R2 | 电商链接反爬 | M2 | 降级让用户发实拍图 |
| R3 | rembg 性能慢 | M2 | 可选关闭；异步队列 |
| R4 | 微信接入周期长 | M5 | 飞书/TG 先验收 |
| R5 | YOLO 许可/精度 | M2 可选 | 一期跳过；用 RT-DETR |

---

## 9. 下一步行动（建议顺序）

1. **1.0.5** 深挖 wardrowbe Schema，输出《数据库 Schema 对照与一期细化》（对齐图书系统 DOC-003）
2. **M1** 启动：初始化 repo + 后端骨架 + 初始迁移
3. **并行** 编写 tag_vocab 种子 JSON + VLM Prompt 草稿
4. M2 完成后先做 CLI 手工验收，再写 Skills
5. M5 飞书联调作为一期 Gate

---

*WBS 结束 · 随迭代更新 task-list.md（待创建）*
