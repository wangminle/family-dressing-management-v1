import json
import os
from pathlib import Path
from typing import Any

import httpx

DEFAULT_API_URL = "http://127.0.0.1:8100"
DEFAULT_TIMEOUT = httpx.Timeout(5.0, read=30.0)
INTAKE_TIMEOUT = httpx.Timeout(5.0, read=120.0)


class WardrobeClient:
    def __init__(self, base_url: str | None = None, timeout: httpx.Timeout | float | None = None):
        self.base_url = (base_url or os.environ.get("WARDROBE_API_URL", DEFAULT_API_URL)).rstrip("/")
        self.timeout = timeout if timeout is not None else DEFAULT_TIMEOUT

    def _url(self, path: str) -> str:
        return f"{self.base_url}/api/v1{path}"

    def _request(self, method: str, path: str, *, timeout: httpx.Timeout | float | None = None, **kwargs) -> dict[str, Any]:
        request_timeout = timeout if timeout is not None else self.timeout
        with httpx.Client(timeout=request_timeout) as client:
            resp = client.request(method, self._url(path), **kwargs)
            try:
                payload = resp.json()
            except Exception as exc:
                raise RuntimeError(f"API 返回非 JSON（{resp.status_code}）: {resp.text[:200]}") from exc

            if resp.status_code >= 400:
                detail = payload.get("detail") if isinstance(payload, dict) else payload
                if isinstance(detail, list):
                    detail = detail[0].get("msg", str(detail)) if detail else str(detail)
                raise RuntimeError(f"[HTTP {resp.status_code}] {detail or resp.text}")

            if isinstance(payload, dict) and payload.get("ok") is False:
                raise RuntimeError(payload.get("error") or "API 请求失败")

            if isinstance(payload, dict):
                payload["_http_status"] = resp.status_code
            return payload

    def health_probe(self) -> tuple[dict[str, Any] | None, int | None]:
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.get(self._url("/health"))
                try:
                    payload = resp.json()
                except Exception:
                    return None, resp.status_code
                if isinstance(payload, dict):
                    payload["_http_status"] = resp.status_code
                return payload, resp.status_code
        except httpx.HTTPError:
            return None, None

    def health(self) -> dict[str, Any]:
        payload, status = self.health_probe()
        if payload is None:
            raise RuntimeError(f"无法连接 API：{self.base_url}")
        if status and status >= 400:
            detail = payload.get("detail") if isinstance(payload, dict) else payload
            raise RuntimeError(f"[HTTP {status}] {detail or 'health 检查失败'}")
        return payload

    def members(self) -> dict[str, Any]:
        return self._request("GET", "/members")

    def bind_member(self, *, member_id: int, channel: str, external_user_id: str) -> dict[str, Any]:
        return self._request(
            "POST",
            "/members/bind",
            json={"member_id": member_id, "channel": channel, "external_user_id": external_user_id},
        )

    def add(
        self,
        *,
        image: Path | None = None,
        url: str | None = None,
        name: str | None = None,
        member_id: int | None = None,
        member_name: str | None = None,
        category: str | None = None,
        sub_category: str | None = None,
        hint_season: str | None = None,
        hint_color: str | None = None,
        brand: str | None = None,
        notes: str | None = None,
        channel: str | None = None,
    ) -> dict[str, Any]:
        if image:
            with image.open("rb") as f:
                files = {"image": (image.name, f, "application/octet-stream")}
                data = {
                    k: str(v)
                    for k, v in {
                        "url": url,
                        "name": name,
                        "member_id": member_id,
                        "member_name": member_name,
                        "category": category,
                        "sub_category": sub_category,
                        "hint_season": hint_season,
                        "hint_color": hint_color,
                        "brand": brand,
                        "notes": notes,
                        "channel": channel,
                    }.items()
                    if v is not None
                }
                return self._request("POST", "/garments/intake", data=data, files=files, timeout=INTAKE_TIMEOUT)

        body = {
            k: v
            for k, v in {
                "url": url,
                "name": name,
                "member_id": member_id,
                "member_name": member_name,
                "category": category,
                "sub_category": sub_category,
                "hint_season": hint_season,
                "hint_color": hint_color,
                "brand": brand,
                "notes": notes,
                "channel": channel,
            }.items()
            if v is not None
        }
        return self._request("POST", "/garments/intake/json", json=body, timeout=INTAKE_TIMEOUT)

    def find(
        self,
        *,
        keyword: str | None = None,
        category: str | None = None,
        season: str | None = None,
        color: str | None = None,
        member_id: int | None = None,
        status: str | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> dict[str, Any]:
        params = {
            k: v
            for k, v in {
                "keyword": keyword,
                "category": category,
                "season": season,
                "color": color,
                "member_id": member_id,
                "status": status,
                "limit": limit,
                "offset": offset,
            }.items()
            if v is not None
        }
        return self._request("GET", "/garments", params=params)

    def show(self, garment_id: int) -> dict[str, Any]:
        return self._request("GET", f"/garments/{garment_id}")

    def patch(self, garment_id: int, body: dict[str, Any]) -> dict[str, Any]:
        return self._request("PATCH", f"/garments/{garment_id}", json=body)

    def confirm(self, garment_id: int) -> dict[str, Any]:
        return self._request("POST", f"/garments/{garment_id}/confirm")

    def delete(self, garment_id: int) -> dict[str, Any]:
        return self._request("DELETE", f"/garments/{garment_id}")

    def stats(self) -> dict[str, Any]:
        return self._request("GET", "/stats")

    def tag_vocab(self, dimension: str | None = None) -> dict[str, Any]:
        params = {"dimension": dimension} if dimension else None
        return self._request("GET", "/tags/vocab", params=params)

    def detect(self, image: Path) -> dict[str, Any]:
        with image.open("rb") as f:
            files = {"image": (image.name, f, "application/octet-stream")}
            return self._request("POST", "/recognize/detect", files=files, timeout=INTAKE_TIMEOUT)


def emit(payload: dict[str, Any], as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    data = payload.get("data", payload)
    if isinstance(data, dict) and "message" in data and "garment" in data:
        g = data["garment"]
        print(data["message"])
        print(f"  ID: {g.get('id')}  {g.get('name')}  颜色:{g.get('primary_color')}  品类:{g.get('category')}/{g.get('sub_category')}")
        if data.get("needs_confirmation"):
            print("  ⚠ 需确认：wardrobe confirm --id", g.get("id"))
        return

    if isinstance(data, dict) and "items" in data:
        items = data["items"]
        total = data.get("total", len(items))
        print(f"共 {total} 件，显示 {len(items)} 件：")
        for item in items:
            print(
                f"  [{item.get('id')}] {item.get('name')} — "
                f"{item.get('category') or '-'} / {item.get('sub_category') or '-'} "
                f"({item.get('primary_color') or '未知色'})"
            )
        return

    if isinstance(data, dict) and data.get("total_garments") is not None:
        print(f"衣橱共 {data['total_garments']} 件，待确认 {data.get('unconfirmed_count', 0)} 件")
        if data.get("by_category"):
            print("  品类:", ", ".join(f"{k}:{v}" for k, v in data["by_category"].items()))
        return

    print(json.dumps(payload, ensure_ascii=False, indent=2))
