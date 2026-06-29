from __future__ import annotations

import re
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse

import httpx
from bs4 import BeautifulSoup

from app.config import settings
from app.services.storage import download_image


@dataclass
class UrlIntakeMeta:
    url: str
    title: str | None
    image_url: str | None
    price: str | None
    brand: str | None


def _extract_price(text: str | None) -> str | None:
    if not text:
        return None
    match = re.search(r"[\d,.]+", text.replace(",", ""))
    return match.group(0) if match else None


def fetch_url_metadata(url: str) -> UrlIntakeMeta:
    headers = {"User-Agent": settings.metadata_user_agent}
    try:
        with httpx.Client(timeout=20.0, follow_redirects=True, headers=headers) as client:
            resp = client.get(url)
            resp.raise_for_status()
            html = resp.text
            final_url = str(resp.url)
    except Exception as exc:
        raise ValueError(f"无法抓取链接: {exc}") from exc

    soup = BeautifulSoup(html, "html.parser")
    title = None
    if soup.title and soup.title.string:
        title = soup.title.string.strip()

    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        title = og_title["content"].strip()

    image_url = None
    og_image = soup.find("meta", property="og:image")
    if og_image and og_image.get("content"):
        image_url = og_image["content"].strip()
    if not image_url:
        for img in soup.find_all("img", src=True):
            src = img["src"].strip()
            if src.startswith("http"):
                image_url = src
                break
            if src.startswith("//"):
                image_url = "https:" + src
                break

    if image_url and not image_url.startswith("http"):
        image_url = urljoin(final_url, image_url)

    price = None
    og_price = soup.find("meta", property="product:price:amount")
    if og_price and og_price.get("content"):
        price = og_price["content"].strip()
    if not price:
        price = _extract_price(title)

    brand = None
    og_brand = soup.find("meta", property="product:brand")
    if og_brand and og_brand.get("content"):
        brand = og_brand["content"].strip()

    host = urlparse(final_url).netloc.lower()
    if not brand and "uniqlo" in host:
        brand = "优衣库"

    return UrlIntakeMeta(
        url=final_url,
        title=title,
        image_url=image_url,
        price=price,
        brand=brand,
    )


def download_url_image(meta: UrlIntakeMeta):
    if not meta.image_url:
        raise ValueError("链接页面未找到商品主图，请直接发送实物照片")
    path = download_image(meta.image_url, prefix="url")
    if not path:
        raise ValueError("商品主图下载失败，请直接发送实物照片")
    return path
