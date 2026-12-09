import asyncio
from datetime import datetime

import flet as ft
import httpx


BASE_URL = "https://www.jma.go.jp/bosai"
AREA_URL = f"{BASE_URL}/common/const/area.json"


async def get_json(url):
    async with httpx.AsyncClient(timeout=20, follow_redirects=True) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()


# 気象庁の天気コードと予報表示名
WEATHER = {
    "100": "晴", "101": "晴時々曇", "102": "晴一時雨",
    "103": "晴時々雨", "104": "晴一時雪", "105": "晴時々雪",
    "106": "晴一時雨か雪", "107": "晴時々雨か雪", "108": "晴一時雨か雷雨",
    "110": "晴後時々曇", "111": "晴後曇", "112": "晴後一時雨",
    "113": "晴後時々雨", "114": "晴後雨", "115": "晴後一時雪",
    "116": "晴後時々雪", "117": "晴後雪", "118": "晴後雨か雪",
    "119": "晴後雨か雷雨", "120": "晴朝夕一時雨", "121": "晴朝の内一時雨",
    "122": "晴夕方一時雨", "123": "晴山沿い雷雨", "124": "晴山沿い雪",
    "125": "晴午後は雷雨", "126": "晴昼頃から雨", "127": "晴夕方から雨",
    "128": "晴夜は雨", "130": "朝の内霧後晴", "131": "晴明け方霧",
    "132": "晴朝夕曇", "140": "晴時々雨で雷を伴う", "160": "晴一時雪か雨",
    "170": "晴時々雪か雨", "181": "晴後雪か雨", "200": "曇",
    "201": "曇時々晴", "202": "曇一時雨", "203": "曇時々雨",
    "204": "曇一時雪", "205": "曇時々雪", "206": "曇一時雨か雪",
    "207": "曇時々雨か雪", "208": "曇一時雨か雷雨", "209": "霧",
    "210": "曇後時々晴", "211": "曇後晴", "212": "曇後一時雨",
    "213": "曇後時々雨", "214": "曇後雨", "215": "曇後一時雪",
    "216": "曇後時々雪", "217": "曇後雪", "218": "曇後雨か雪",
    "219": "曇後雨か雷雨", "220": "曇朝夕一時雨", "221": "曇朝の内一時雨",
    "222": "曇夕方一時雨", "223": "曇日中時々晴", "224": "曇昼頃から雨",
    "225": "曇夕方から雨", "226": "曇夜は雨", "228": "曇昼頃から雪",
    "229": "曇夕方から雪", "230": "曇夜は雪", "231": "曇海上海岸は霧か霧雨",
    "240": "曇時々雨で雷を伴う", "250": "曇時々雪で雷を伴う", "260": "曇一時雪か雨",
    "270": "曇時々雪か雨", "281": "曇後雪か雨", "300": "雨",
    "301": "雨時々晴", "302": "雨時々止む", "303": "雨時々雪",
    "304": "雨か雪", "306": "大雨", "308": "雨で暴風を伴う",
    "309": "雨一時雪", "311": "雨後晴", "313": "雨後曇",
    "314": "雨後時々雪", "315": "雨後雪", "316": "雨か雪後晴",
    "317": "雨か雪後曇", "320": "朝の内雨後晴", "321": "朝の内雨後曇",
    "322": "雨朝晩一時雪", "323": "雨昼頃から晴", "324": "雨夕方から晴",
    "325": "雨夜は晴", "326": "雨夕方から雪", "327": "雨夜は雪",
    "328": "雨一時強く降る", "329": "雨一時みぞれ", "340": "雪か雨",
    "350": "雨で雷を伴う", "361": "雪か雨後晴", "371": "雪か雨後曇",
    "400": "雪", "401": "雪時々晴", "402": "雪時々止む",
    "403": "雪時々雨", "405": "大雪", "406": "風雪強い",
    "407": "暴風雪", "409": "雪一時雨", "411": "雪後晴",
    "413": "雪後曇", "414": "雪後雨", "420": "朝の内雪後晴",
    "421": "朝の内雪後曇", "422": "雪昼頃から雨", "423": "雪夕方から雨",
    "425": "雪一時強く降る", "426": "雪後みぞれ", "427": "雪一時みぞれ",
    "450": "雪で雷を伴う",
}


def index_series(reports):
    """要素 → 地域・地点コード → 日付の順に引けるようにする。"""
    data, names = {}, {}
    for report in reports:
        issued = report["reportDatetime"][:10]
        for series in report["timeSeries"]:
            for area in series["areas"]:
                code = area["area"]["code"]
                names[code] = area["area"]["name"]
                for field in ("weatherCodes", "weathers", "tempsMin", "tempsMax", "temps"):
                    key = field
                    if field == "weatherCodes" and "weathers" in area:
                        key = "shortWeather"
                    for timestamp, value in zip(series["timeDefines"], area.get(field, [])):
                        day = timestamp[:10]
                        if value == "" or day < reports[0]["reportDatetime"][:10]:
                            continue
                        if field == "temps":
                            hour = timestamp[11:13]
                            if hour == "09":
                                key = "shortMax"
                            elif hour == "00" and day > issued:
                                key = "shortMin"
                            else:
                                continue
                        data.setdefault(key, {}).setdefault(code, {})[day] = value
    return data, names


def day_card(day, code, low, high, forecast_text=""):
    label = WEATHER.get(code, "天気未発表")
    short_text = "".join(forecast_text.split())
    for original, compact in (("くもり", "曇"), ("曇り", "曇"), ("晴れ", "晴"), ("のち", "後")):
        short_text = short_text.replace(original, compact)
    if short_text and len(short_text) <= 9:
        label = short_text
    symbols = {"晴": "☀️", "曇": "☁️", "雨": "☔", "雪": "❄️", "雷": "⚡"}
    icons = "".join(symbols[c] for c in dict.fromkeys(label) if c in symbols)
    def temperature(value):
        return f"{value}℃" if value is not None else "―"

    return ft.Container(
        col={"xs": 12, "sm": 6, "md": 4, "lg": 3},
        bgcolor="#FFFFFF", border_radius=14, padding=12,
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=7,
            controls=[
                ft.Text(day, weight=ft.FontWeight.BOLD),
                ft.Text(icons or "🌡️", size=32),
                ft.Text(label, text_align=ft.TextAlign.CENTER),
                ft.Row(alignment=ft.MainAxisAlignment.CENTER, spacing=6, controls=[
                    ft.Text(temperature(low), color="#1966AD", weight=ft.FontWeight.BOLD),
                    ft.Text("/"),
                    ft.Text(temperature(high), color="#C13D31", weight=ft.FontWeight.BOLD),
                ]),
            ],
        ),
    )


def forecast_controls(reports, zones, weekly_links):
    data, names = index_series(reports)
    def values(key, code):
        return data.get(key, {}).get(code, {})

    sections = []
    for zone in zones:
        local = zone["class10"]
        if not values("shortWeather", local):
            continue
        station = next(iter(zone["amedas"]), None)
        matches = [item for item in weekly_links if item["srf"] == local
                   and values("weatherCodes", item["week"])]
        link = next((item for item in matches if item["week"] == local),
                    next(iter(matches), {}))
        week = link.get("week")
        # 週間の対象区域が府県単位の場合は、その区域名を明記する。
        days = {**values("weatherCodes", week), **values("shortWeather", local)}
        low = {**values("tempsMin", station), **values("shortMin", station)}
        high = {**values("tempsMax", station), **values("shortMax", station)}
        title = names[local]
        details = [f"気温：{names[station]}" if station in names else "気温：未発表",
                   "最低（青）／最高（赤）"]
        if week and week != local:
            details.append(f"週間天気：{names[week]}")
        sections.extend([
            ft.Text(title, size=20, weight=ft.FontWeight.BOLD),
            ft.Text("　".join(details), size=12),
            ft.ResponsiveRow(controls=[
                day_card(day, days[day], low.get(day), high.get(day),
                         values("weathers", local).get(day, ""))
                for day in sorted(days)[:7]
            ]),
        ])
    return sections


async def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#B8C6CD"
    page.scroll = ft.ScrollMode.AUTO
    menu = ft.Column(spacing=0, scroll=ft.ScrollMode.AUTO, height=320)
    result = ft.Column(spacing=12)
    heading = ft.Text("地方を開いて地域を選んでください", size=20)
    publication = ft.Text("")
    short_areas, week_areas = {}, {}
    latest_request = 0

    async def show_forecast(event):
        # 通信中に別の地域が選ばれたら、最後に選ばれた地域の結果を使う。
        nonlocal latest_request
        latest_request += 1
        request_number = latest_request
        code, name = event.control.data
        heading.value = name
        publication.value = "予報を取得中…"
        result.controls.clear()
        page.update()

        try:
            path_code = {"014030": "014100", "460040": "460100"}.get(code, code)
            reports = await get_json(f"{BASE_URL}/forecast/data/forecast/{path_code}.json")
            controls = forecast_controls(reports, short_areas.get(code, []), week_areas.get(code, []))
            first = reports[0]
            issued = datetime.fromisoformat(first["reportDatetime"])
            status = f"{first['publishingOffice']}　{issued:%Y/%m/%d %H:%M} 発表"
            if not controls:
                status = "表示できる予報がありません。"
        except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
            controls = []
            status = "予報を取得できませんでした。地域をもう一度選んでください。"

        if request_number == latest_request:
            publication.value = status
            result.controls = controls
            page.update()

    async def load_regions(event=None):
        nonlocal short_areas, week_areas
        menu.controls = [ft.Text("地域を読み込み中…")]
        page.update()
        try:
            regions, short_areas, week_areas = await asyncio.gather(
                get_json(AREA_URL),
                get_json(f"{BASE_URL}/forecast/const/forecast_area.json"),
                get_json(f"{BASE_URL}/forecast/const/week_area.json"),
            )
            groups = []
            for center in regions["centers"].values():
                items = []
                for code in center["children"]:
                    name = regions["offices"][code]["name"]
                    items.append(ft.ListTile(
                        title=ft.Text(name, color="#FFFFFF"), subtitle=ft.Text(code, color="#E4EDF1"),
                        data=(code, name), on_click=show_forecast,
                    ))
                groups.append(ft.ExpansionTile(title=ft.Text(center["name"], color="#FFFFFF"), controls=items))
            menu.controls = groups
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            menu.controls = [
                ft.Text("地域一覧を取得できませんでした。"),
                ft.TextButton("再読み込み", on_click=load_regions),
            ]
        page.update()

    page.add(
        ft.Container(bgcolor="#332385", padding=16, content=ft.Text(
            "☀　天気予報", size=26, color="#FFFFFF", weight=ft.FontWeight.BOLD)),
        ft.ResponsiveRow(
            vertical_alignment=ft.CrossAxisAlignment.START,
            controls=[
                ft.Container(
                    col={"xs": 12, "md": 4, "lg": 3},
                    bgcolor="#607E8E", padding=12, border_radius=12,
                    content=ft.Column(controls=[ft.Text("地域を選択", size=18, color="#FFFFFF"), menu]),
                ),
                ft.Column(col={"xs": 12, "md": 8, "lg": 9},
                          controls=[heading, publication, result]),
            ],
        ),
    )
    await load_regions()


if __name__ == "__main__":
    ft.run(main)
