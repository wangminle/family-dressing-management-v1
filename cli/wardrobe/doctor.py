from __future__ import annotations

import os
import shutil
from dataclasses import dataclass, field
from typing import Any

from wardrobe.client import DEFAULT_API_URL, WardrobeClient


@dataclass
class DoctorReport:
    api_url: str
    api_reachable: bool = False
    api_http_status: int | None = None
    db_ok: bool = False
    yolo_enabled: bool = False
    yolo_available: bool = False
    yolo_model: str = "yolo26n.pt"
    vlm_configured: bool = False
    rembg_enabled: bool = False
    members_total: int = 0
    members_bound: int = 0
    members: list[dict[str, Any]] = field(default_factory=list)
    wardrobe_api_url_from_env: bool = False
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    hints: list[str] = field(default_factory=list)

    @property
    def ready(self) -> bool:
        return self.api_reachable and self.db_ok and not self.errors

    def to_payload(self) -> dict[str, Any]:
        message = "初始化检查通过，可以开始使用衣橱功能" if self.ready else "初始化检查未通过，请按 errors/warnings 处理"
        return {
            "ok": self.ready,
            "data": {
                "checks": {
                    "api_url": self.api_url,
                    "wardrobe_api_url_from_env": self.wardrobe_api_url_from_env,
                    "api_reachable": self.api_reachable,
                    "api_http_status": self.api_http_status,
                    "db_ok": self.db_ok,
                    "yolo_enabled": self.yolo_enabled,
                    "yolo_available": self.yolo_available,
                    "yolo_model": self.yolo_model,
                    "vlm_configured": self.vlm_configured,
                    "rembg_enabled": self.rembg_enabled,
                    "members_total": self.members_total,
                    "members_bound": self.members_bound,
                },
                "members": self.members,
                "errors": self.errors,
                "warnings": self.warnings,
                "hints": self.hints,
                "ready": self.ready,
                "message": message,
            },
        }


def _skills_dir_hint() -> str | None:
    env_dir = os.environ.get("WARDROBE_SKILLS_DIR")
    if env_dir and os.path.isdir(env_dir):
        return env_dir
    cwd = os.getcwd()
    for candidate in (os.path.join(cwd, "skills"), os.path.join(cwd, "..", "skills")):
        resolved = os.path.abspath(candidate)
        if os.path.isdir(resolved) and os.path.isfile(os.path.join(resolved, "README.md")):
            return resolved
    return None


def run_doctor(client: WardrobeClient | None = None) -> DoctorReport:
    api_url = (client.base_url if client else os.environ.get("WARDROBE_API_URL", DEFAULT_API_URL)).rstrip("/")
    report = DoctorReport(
        api_url=api_url,
        wardrobe_api_url_from_env=bool(os.environ.get("WARDROBE_API_URL")),
    )
    probe_client = client or WardrobeClient(base_url=api_url)

    health_payload, http_status = probe_client.health_probe()
    report.api_http_status = http_status

    if health_payload is None:
        report.errors.append(f"无法连接 API：{api_url}（请确认后端已启动且 WARDROBE_API_URL 正确）")
        report.hints.append("本机启动：cd backend && uvicorn app.main:app --reload --host 127.0.0.1 --port 8100")
        report.hints.append("Docker：cd deploy && docker compose up -d")
        return report

    report.api_reachable = True
    health_data = health_payload.get("data") if isinstance(health_payload, dict) else None
    if not isinstance(health_data, dict):
        report.errors.append("health 响应格式异常")
        return report

    report.db_ok = health_data.get("database") == "connected"
    if not report.db_ok:
        report.errors.append("数据库未连接（/health 返回 database=disconnected）")
        report.hints.append("检查 DATABASE_URL / data/ 目录权限，并运行 alembic upgrade head")

    report.yolo_enabled = bool(health_data.get("yolo_enabled"))
    report.yolo_available = bool(health_data.get("yolo_available"))
    report.yolo_model = str(health_data.get("yolo_model") or "yolo26n.pt")
    if report.yolo_enabled and not report.yolo_available:
        report.warnings.append("YOLO 已启用但 ultralytics 不可用，请 pip install ultralytics")

    report.vlm_configured = bool(health_data.get("vlm_configured"))
    if not report.vlm_configured:
        report.warnings.append("未配置 VLM（VLM_BASE_URL 为空），将使用 YOLO+颜色+hint 启发式识别")
        report.hints.append("可选：VLM_BASE_URL=http://localhost:11434/v1  VLM_MODEL=llava")

    report.rembg_enabled = bool(health_data.get("rembg_enabled"))

    try:
        members_payload = probe_client.members()
        items = (members_payload.get("data") or {}).get("items") or members_payload.get("data") or []
        if isinstance(items, list):
            report.members = items
            report.members_total = len(items)
            report.members_bound = sum(1 for m in items if m.get("channel_bindings"))
        if report.members_bound == 0:
            report.warnings.append("尚无成员绑定 IM 渠道")
            report.hints.append("绑定示例：wardrobe bind --member-id 1 --channel feishu --external-user-id ou_xxx")
    except RuntimeError as exc:
        report.warnings.append(f"无法读取成员列表：{exc}")

    if not report.wardrobe_api_url_from_env and api_url == DEFAULT_API_URL:
        report.hints.append("Agent/CLI 连远程服务器时：export WARDROBE_API_URL=http://<家庭服务器IP>:8100")

    skills_dir = _skills_dir_hint()
    if skills_dir:
        report.hints.append(f"Skills 目录：{skills_dir}（加入 Agent 可用技能列表）")
    else:
        report.hints.append("将项目 skills/ 目录加入 OpenClaw/Hermes 等 Agent 的技能路径")

    if shutil.which("wardrobe") is None:
        report.warnings.append("当前 shell 未找到 wardrobe 命令（可能未 pip install -e cli）")

    return report


def emit_doctor(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        import json

        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    data = payload.get("data") or {}
    checks = data.get("checks") or {}
    print(data.get("message", "初始化检查"))
    print(f"  API: {checks.get('api_url')} ({'可达' if checks.get('api_reachable') else '不可达'})")
    print(f"  数据库: {'正常' if checks.get('db_ok') else '异常'}")
    print(f"  YOLO: {checks.get('yolo_model')} ({'可用' if checks.get('yolo_available') else '不可用'})")
    print(f"  VLM: {'已配置' if checks.get('vlm_configured') else '未配置'}")
    print(f"  成员: {checks.get('members_total', 0)} 人，已绑定渠道 {checks.get('members_bound', 0)} 人")

    for label, items in (("错误", data.get("errors")), ("警告", data.get("warnings")), ("提示", data.get("hints"))):
        if not items:
            continue
        print(f"\n{label}:")
        for item in items:
            print(f"  - {item}")
