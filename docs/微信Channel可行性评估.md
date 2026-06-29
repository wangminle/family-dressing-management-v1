# 微信 Channel 可行性评估

> 日期：2026-06-26 · 状态：一期不实现，飞书/Telegram 优先

## 结论

| 方案 | 可行性 | 一期建议 |
|---|---|---|
| 企业微信应用 | 中 | 二期可考虑，需企业认证 |
| 个人微信 | 低 | 不推荐（协议风险、封号） |
| 微信服务号 | 中 | 需备案域名 + 消息格式限制 |
| 统一 Agent 平台转发 | **高** | **推荐**：由 OpenClaw/Hermes 接入，本项目只提供 Skills+CLI |

## 推荐路径

1. **一期**：飞书 / Telegram 经 Agent 平台验收（与图书系统一致）
2. **二期**：若需企业微信，在 Agent 平台侧增加 Channel Adapter，服装系统零改动
3. **不推荐**：在本仓库内直接集成 WeChaty 等个人微信方案

## 技术要点（若二期做企业微信）

- 回调 URL 需公网 HTTPS
- 图片消息需下载后传 `wardrobe add --image`
- 用户 ID 映射到 `wardrobe bind --channel wecom --external-user-id`

## 与 WhatsApp 对比

WhatsApp Business API / Telegram Bot API 文档完善，Agent 平台支持更好；微信个人号无官方 Bot API，维护成本高。
