---
name: wardrobe-setup
description: 家庭衣橱初始化技能。当用户说「第一次使用」「初始化衣橱」「怎么配置」「连接不上」「setup」时使用。引导完成 API 连通、YOLO/VLM、Agent 对接与成员渠道绑定。
---

# 衣橱初始化（wardrobe-setup）

> **首次使用请先跑本技能**，完成后再使用 garment-intake / garment-query 等业务技能。

## 适用场景

- 「第一次用这个衣橱系统，怎么配置？」
- 「初始化 / setup / 连不上后端」
- 「YOLO 或识别怎么开？」
- 「飞书账号怎么绑定？」

## 流程

```
wardrobe doctor → 修 errors → 配 VLM(可选) → 配 Agent → bind 成员 → doctor 再验 → 完成
```

## 步骤 1：运行诊断

```bash
wardrobe doctor
```

| 字段 | 含义 |
|---|---|
| `checks.api_reachable` | API 是否可达 |
| `checks.db_ok` | 数据库是否正常 |
| `checks.yolo_available` | YOLO26n 是否可用 |
| `checks.vlm_configured` | 是否配置 VLM 精标 |
| `errors` | **必须先清零** |

### 常见 errors

| 现象 | 处理 |
|---|---|
| API 不可达 | `cd backend && uvicorn app.main:app --host 127.0.0.1 --port 8100` 或 `cd deploy && docker compose up -d` |
| DB 异常 | `alembic upgrade head` |
| 远程服务器 | `export WARDROBE_API_URL=http://<IP>:8100` |

## 步骤 2：可选 VLM 精标

引导用户编辑 `backend/.env` 或 `deploy/.env`：

```bash
VLM_BASE_URL=http://localhost:11434/v1
VLM_MODEL=llava
```

未配置时系统使用 YOLO + 颜色分析 + 用户 hint，识别后需 confirm。

## 步骤 3：Agent 对接

1. 将 `skills/` 加入 Agent 技能路径
2. `pip install -e cli`
3. `export WARDROBE_API_URL=...`

## 步骤 4：成员绑定

```bash
wardrobe bind --member-id 1 --channel feishu --external-user-id ou_xxxxxxxx
```

## 步骤 5：冒烟

```bash
wardrobe doctor
wardrobe stats
```

完成话术：「衣橱已初始化，可以发衣服照片或购物链接给我登记。」
