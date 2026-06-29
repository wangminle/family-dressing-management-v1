# Agent 对接指南

> 与家庭图书管理系统采用相同架构：IM Channel → Agent 平台 → Skills → CLI → API

## 1. 架构

```
飞书 / Telegram / WhatsApp
        ↓
OpenClaw / Hermes（统一 Channel Adapter）
        ↓
Agent 选 Skill → 执行 wardrobe CLI
        ↓
Home Wardrobe API :8100
        ↓
SQLite + 图片存储
```

**本项目不单独开发 Channel Adapter**（参见图书系统 ADJ-001 决策）。

## 2. 部署清单

| 步骤 | 命令 |
|---|---|
| 启动 API | `cd deploy && docker compose up -d` 或 `uvicorn ... --port 8100` |
| 安装 CLI | `pip install -e cli` |
| 环境变量 | `export WARDROBE_API_URL=http://<家庭服务器>:8100` |
| 加载 Skills | 将 `skills/` 目录加入 Agent 技能路径 |
| 初始化 | `wardrobe doctor` |
| 绑定成员 | `wardrobe bind --member-id 1 --channel feishu --external-user-id ou_xxx` |

## 3. Skills 清单

| Skill | 触发示例 |
|---|---|
| wardrobe-setup | 第一次使用、setup、连不上 |
| garment-intake | 发照片、发链接、登记衣服 |
| garment-query | 有哪些外套、查 ID |
| tag-manager | 改成冬装、确认识别 |
| closet-report | 有多少衣服、统计 |

## 4. Agent 配置示例

```yaml
# 伪代码 — 按实际 Agent 平台调整
skills_dirs:
  - /path/to/family-dressing-management-v1/skills
env:
  WARDROBE_API_URL: http://192.168.1.100:8100
tools:
  - shell  # 允许执行 wardrobe 命令
```

## 5. 成员映射

1. Agent 收到 IM 消息时，从 `sender.open_id` 等字段查 `members.channel_bindings`
2. 未绑定则引导跑 `wardrobe-setup` 完成 bind
3. CLI 入库时使用 `--member-id` 或 `--member 姓名`

## 6. 故障排查

| 现象 | 处理 |
|---|---|
| wardrobe 命令不存在 | `pip install -e cli` |
| API 连接失败 | 检查 WARDROBE_API_URL、防火墙 8100 |
| 识别需确认 | 正常；引导用户 confirm 或 tag-manager |
| YOLO 慢 | 首次下载 yolo26n.pt；可 ENABLE_YOLO=true 保持开启 |
