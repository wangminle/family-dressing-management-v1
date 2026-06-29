from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer

from wardrobe.client import WardrobeClient, emit
from wardrobe.doctor import emit_doctor, run_doctor

app = typer.Typer(help="家庭服装管理系统 CLI", no_args_is_help=True)
client = WardrobeClient()


@app.command("add")
def add_garment(
    image: Optional[Path] = typer.Option(None, "--image", exists=True, dir_okay=False, help="服装照片"),
    url: Optional[str] = typer.Option(None, "--url", help="购物链接"),
    name: Optional[str] = typer.Option(None, "--name", help="名称"),
    member_id: Optional[int] = typer.Option(None, "--member-id", help="成员 ID"),
    member_name: Optional[str] = typer.Option(None, "--member", help="成员姓名"),
    category: Optional[str] = typer.Option(None, "--category", help="一级品类"),
    sub_category: Optional[str] = typer.Option(None, "--sub-category", help="款式/子类"),
    hint_season: Optional[str] = typer.Option(None, "--hint-season", help="季节 hint"),
    hint_color: Optional[str] = typer.Option(None, "--hint-color", help="颜色 hint"),
    brand: Optional[str] = typer.Option(None, "--brand", help="品牌"),
    notes: Optional[str] = typer.Option(None, "--notes", help="备注"),
    channel: Optional[str] = typer.Option(None, "--channel", help="来源渠道"),
    json_output: bool = typer.Option(True, "--json/--no-json", help="JSON 输出"),
):
    """入库：支持照片 / 购物链接 / 文字 hint"""
    result = client.add(
        image=image,
        url=url,
        name=name,
        member_id=member_id,
        member_name=member_name,
        category=category,
        sub_category=sub_category,
        hint_season=hint_season,
        hint_color=hint_color,
        brand=brand,
        notes=notes,
        channel=channel,
    )
    emit(result, json_output)


@app.command("find")
def find_garments(
    keyword: Optional[str] = typer.Option(None, "--keyword", help="关键词"),
    category: Optional[str] = typer.Option(None, "--category", help="品类"),
    season: Optional[str] = typer.Option(None, "--season", help="季节"),
    color: Optional[str] = typer.Option(None, "--color", help="颜色"),
    member_id: Optional[int] = typer.Option(None, "--member-id", help="成员 ID"),
    status: Optional[str] = typer.Option(None, "--status", help="状态"),
    json_output: bool = typer.Option(True, "--json/--no-json", help="JSON 输出"),
):
    """搜索衣橱"""
    result = client.find(
        keyword=keyword,
        category=category,
        season=season,
        color=color,
        member_id=member_id,
        status=status,
    )
    emit(result, json_output)


@app.command("show")
def show_garment(
    garment_id: int = typer.Option(..., "--id", help="服装 ID"),
    json_output: bool = typer.Option(True, "--json/--no-json", help="JSON 输出"),
):
    """查看详情"""
    result = client.show(garment_id)
    emit(result, json_output)


@app.command("tag")
def update_tags(
    garment_id: int = typer.Option(..., "--id", help="服装 ID"),
    name: Optional[str] = typer.Option(None, "--name"),
    category: Optional[str] = typer.Option(None, "--category"),
    sub_category: Optional[str] = typer.Option(None, "--sub-category"),
    primary_color: Optional[str] = typer.Option(None, "--color"),
    season: Optional[str] = typer.Option(None, "--season", help="可多次传入或逗号分隔"),
    member_id: Optional[int] = typer.Option(None, "--member-id"),
    json_output: bool = typer.Option(True, "--json/--no-json"),
):
    """修正标签"""
    body: dict = {}
    if name:
        body["name"] = name
    if category:
        body["category"] = category
    if sub_category:
        body["sub_category"] = sub_category
    if primary_color:
        body["primary_color"] = primary_color
    if member_id is not None:
        body["member_id"] = member_id
    if season:
        body["seasons"] = [s.strip() for s in season.split(",") if s.strip()]
    if not body:
        raise typer.BadParameter("至少提供一个要更新的字段")
    result = client.patch(garment_id, body)
    emit(result, json_output)


@app.command("confirm")
def confirm_garment(
    garment_id: int = typer.Option(..., "--id", help="服装 ID"),
    json_output: bool = typer.Option(True, "--json/--no-json"),
):
    """确认识别结果"""
    result = client.confirm(garment_id)
    emit(result, json_output)


@app.command("stats")
def show_stats(json_output: bool = typer.Option(True, "--json/--no-json")):
    """衣橱统计"""
    result = client.stats()
    emit(result, json_output)


@app.command("detect")
def detect_image(
    image: Path = typer.Option(..., "--image", exists=True, dir_okay=False, help="待检测图片"),
    json_output: bool = typer.Option(True, "--json/--no-json"),
):
    """YOLO 检测（调试）"""
    result = client.detect(image)
    emit(result, json_output)


@app.command("health")
def health(json_output: bool = typer.Option(True, "--json/--no-json")):
    """检查 API 状态"""
    result = client.health()
    emit(result, json_output)


@app.command("doctor")
def doctor(json_output: bool = typer.Option(True, "--json/--no-json")):
    """初始化诊断"""
    payload = run_doctor(client).to_payload()
    emit_doctor(payload, json_output)
    if not payload.get("ok"):
        raise typer.Exit(code=1)


@app.command("bind")
def bind_member(
    member_id: int = typer.Option(..., "--member-id"),
    channel: str = typer.Option(..., "--channel", help="feishu / telegram / whatsapp"),
    external_user_id: str = typer.Option(..., "--external-user-id"),
    json_output: bool = typer.Option(True, "--json/--no-json"),
):
    """绑定 IM 渠道到家庭成员"""
    result = client.bind_member(
        member_id=member_id,
        channel=channel,
        external_user_id=external_user_id,
    )
    emit(result, json_output)


if __name__ == "__main__":
    app()
