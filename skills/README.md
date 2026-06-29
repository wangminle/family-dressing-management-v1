# 家庭服装管理系统 Skills

Agent 通过以下 Skill 调用 `wardrobe` CLI 完成衣橱管理。与 [家庭图书管理系统](../../../20260508-家庭图书管理系统V2/home-bookshelf-management-v1/skills/) 同构。

| Skill | 目录 | 用途 |
|---|---|---|
| wardrobe-setup | [wardrobe-setup](./wardrobe-setup/SKILL.md) | 首次初始化、doctor、Agent 对接 |
| garment-intake | [garment-intake](./garment-intake/SKILL.md) | 拍照/链接/描述入库 |
| garment-query | [garment-query](./garment-query/SKILL.md) | 查询衣橱 |
| tag-manager | [tag-manager](./tag-manager/SKILL.md) | 修正标签、确认识别 |
| closet-report | [closet-report](./closet-report/SKILL.md) | 统计报表 |

## 环境要求

```bash
pip install -e cli
export WARDROBE_API_URL=http://127.0.0.1:8100   # 或家庭服务器地址
wardrobe doctor
```

## Channel 说明

飞书 / Telegram / WhatsApp 等 IM 入口由 **OpenClaw / Hermes** 等 Agent 平台统一接入，本项目不单独实现 Channel Adapter（与图书系统一致）。
