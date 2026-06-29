#!/usr/bin/env python3
"""一期自动化验收脚本。"""
from __future__ import annotations

import sys
from io import BytesIO
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "cli"))

from PIL import Image, ImageDraw
from fastapi.testclient import TestClient

from app.main import app
from wardrobe.client import WardrobeClient
from wardrobe.doctor import run_doctor


class InProcessWardrobeClient(WardrobeClient):
    """让 CLI client 复用 FastAPI TestClient，避免验收时必须另启服务。"""

    def __init__(self, test_client: TestClient):
        super().__init__(base_url="http://testserver")
        self.test_client = test_client

    def _request(self, method: str, path: str, *, timeout: Any = None, **kwargs: Any) -> dict[str, Any]:
        resp = self.test_client.request(method, self._url(path), **kwargs)
        payload = resp.json()
        if resp.status_code >= 400:
            detail = payload.get("detail") if isinstance(payload, dict) else payload
            raise RuntimeError(f"[HTTP {resp.status_code}] {detail or resp.text}")
        if isinstance(payload, dict):
            payload["_http_status"] = resp.status_code
        return payload

    def health_probe(self) -> tuple[dict[str, Any] | None, int | None]:
        resp = self.test_client.get(self._url("/health"))
        try:
            payload = resp.json()
        except Exception:
            return None, resp.status_code
        if isinstance(payload, dict):
            payload["_http_status"] = resp.status_code
        return payload, resp.status_code


def make_test_image() -> bytes:
    img = Image.new("RGB", (400, 400), (200, 50, 50))
    draw = ImageDraw.Draw(img)
    draw.rectangle((100, 100, 300, 300), fill=(200, 50, 50))
    buf = BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def main() -> int:
    failures: list[str] = []
    checks_run = 0

    def check(name: str, ok: bool, detail: str = "") -> None:
        nonlocal checks_run
        checks_run += 1
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}" + (f" — {detail}" if detail else ""))
        if not ok:
            failures.append(name)

    with TestClient(app) as client:
        api = InProcessWardrobeClient(client)

        # A1 health
        r = client.get("/api/v1/health")
        check("A1 health", r.status_code == 200 and r.json()["data"]["database"] == "connected")

        # A2 doctor
        doctor = run_doctor(api)
        check("A2 doctor", doctor.ready, "; ".join(doctor.errors))

        # A3 members
        r = client.get("/api/v1/members")
        items = r.json()["data"].get("items") or []
        check("A3 members", len(items) >= 1, f"count={len(items)}")

        member = items[0] if items else None
        member_name = member["name"] if member else "默认用户"
        img_bytes = make_test_image()

        # A4 intake
        r = client.post(
            "/api/v1/garments/intake",
            data={"member_name": member_name, "sub_category": "T恤", "hint_season": "summer"},
            files={"image": ("test.jpg", img_bytes, "image/jpeg")},
        )
        garment_id = None
        if r.status_code == 201:
            garment_id = r.json()["data"]["garment"]["id"]
        check("A4 intake", r.status_code == 201, f"id={garment_id}")

        # A5 url intake JSON: 无法抓取时也应返回明确 400，不应 500 或崩溃。
        r = client.post(
            "/api/v1/garments/intake/json",
            json={"member_name": member_name, "url": "http://127.0.0.1:9/not-found"},
        )
        check("A5 url intake JSON", r.status_code in {201, 400}, f"status={r.status_code}")

        # A6 find
        r = client.get("/api/v1/garments", params={"category": "top"})
        check("A6 find", r.status_code == 200)

        if garment_id:
            # A7 tag
            r = client.patch(f"/api/v1/garments/{garment_id}", json={"seasons": ["winter"]})
            check("A7 tag", r.status_code == 200)

            # A8 confirm
            r = client.post(f"/api/v1/garments/{garment_id}/confirm")
            confirmed = r.json()["data"].get("recognition_confirmed") if r.status_code == 200 else None
            check("A8 confirm", r.status_code == 200 and confirmed is True)
        else:
            check("A7 tag", False, "skipped: no garment_id")
            check("A8 confirm", False, "skipped: no garment_id")

        # A9 stats
        r = client.get("/api/v1/stats")
        total = r.json()["data"].get("total_garments", 0)
        check("A9 stats", r.status_code == 200 and total >= 1, f"total={total}")

        # A10 detect
        r = client.post("/api/v1/recognize/detect", files={"image": ("t.jpg", img_bytes, "image/jpeg")})
        model = r.json()["data"].get("model") if r.status_code == 200 else None
        check("A10 yolo", r.status_code == 200 and model == "yolo26n.pt", str(model))

        if member:
            r = client.post(
                "/api/v1/members/bind",
                json={"member_id": member["id"], "channel": "test", "external_user_id": "u1"},
            )
            check("bind member", r.status_code == 200)
        else:
            check("bind member", False, "skipped: no member")

    print(f"\n合计：{checks_run - len(failures)}/{checks_run} 通过")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
