import flet as ft
import requests

# =====================================
# 気象庁データのURL
# =====================================

AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"

FORECAST_URL = (
    "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
)

PURPLE = "#3510A8"
BACKGROUND = "#B9CDD3"
SIDEBAR = "#7899A5"


# =====================================
# JSON取得
# =====================================

def get_json(url):
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    return response.json()


# =====================================
# 地域コードの例外対応
# =====================================

def get_forecast_code(area_code):

    forecast_code = area_code

    if area_code == "014030":
        forecast_code = "014100"

    elif area_code == "460040":
        forecast_code = "460100"

    return forecast_code


# =====================================
# 天気情報の取得
# =====================================

def get_forecast(area_code):

    forecast_code = get_forecast_code(area_code)

    url = FORECAST_URL.format(forecast_code)

    return get_json(url)


# =====================================
# 天気の文字表示
# =====================================

def weather_label(code):

    if not code:
        return "天気情報なし"

    first = str(code)[0]

    labels = {
        "1": "晴れ",
        "2": "晴れ時々くもり",
        "3": "くもり",
        "4": "雨",
        "5": "雪",
        "6": "みぞれ",
        "7": "あられ",
        "8": "雷雨",
    }

    return labels.get(first, "天気情報")


# =====================================
# 天気アイコン
# =====================================

def weather_icon(code):

    if not code:
        return "🌤️"

    first = str(code)[0]

    icons = {
        "1": "☀️",
        "2": "🌤️",
        "3": "☁️",
        "4": "🌧️",
        "5": "❄️",
        "6": "🌨️",
        "7": "🌨️",
        "8": "⛈️",
    }

    return icons.get(first, "🌤️")


# =====================================
# 地域データから対応するエリアを探す
# =====================================

def find_area(areas, target_code):

    return next(
        (
            area for area in areas
            if area.get("area", {}).get("code") == target_code
        ),
        areas[0] if areas else None,
    )


# =====================================
# メインアプリ
# =====================================

def main(page: ft.Page):

    page.title = "天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BACKGROUND
    page.padding = 0

    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY),
        title=ft.Text("天気予報"),
        bgcolor=PURPLE,
        color=ft.Colors.WHITE,
    )

    # 地域データ
    offices = {}

    # ---------------------------------
    # 地域名
    # ---------------------------------

    selected_label = ft.Text(
        "地域を選択してください",
        size=22,
        weight=ft.FontWeight.BOLD,
    )

    # ---------------------------------
    # 状態表示
    # ---------------------------------

    status_text = ft.Text(
        "気象庁からデータを取得します",
        color="#555555",
    )

    # ---------------------------------
    # 天気カード一覧
    # ---------------------------------

    forecast_cards = ft.ResponsiveRow(
        columns=12,
        spacing=15,
        run_spacing=15,
    )

    # =================================
    # 天気予報カード作成
    # =================================

    def create_card(date, code, minimum="", maximum=""):

        temperature_text = "気温情報なし"

        if minimum != "" and maximum != "":
            temperature_text = (
                f"最低 {minimum}℃ / 最高 {maximum}℃"
            )

        return ft.Container(
            col={
                "xs": 12,
                "sm": 6,
                "md": 3,
            },

            content=ft.Container(
                bgcolor=ft.Colors.WHITE,
                border_radius=12,
                padding=15,
                height=170,

                content=ft.Column(
                    horizontal_alignment=(
                        ft.CrossAxisAlignment.CENTER
                    ),

                    alignment=ft.MainAxisAlignment.CENTER,

                    spacing=8,

                    controls=[

                        ft.Text(
                            date,
                            weight=ft.FontWeight.BOLD,
                        ),

                        ft.Text(
                            weather_icon(code),
                            size=35,
                        ),

                        ft.Text(
                            weather_label(code),
                            weight=ft.FontWeight.BOLD,
                        ),

                        ft.Text(
                            temperature_text,
                            color="#668FA8",
                            size=12,
                        ),
                    ],
                ),
            ),
        )

    # =================================
    # 天気予報の読み込み
    # =================================

    def load_forecast(area_code, name):

        selected_label.value = name

        status_text.value = "天気予報を取得中..."

        forecast_cards.controls.clear()

        page.update()

        try:

            # 予報データ取得
            data = get_forecast(area_code)

            short = data[0]

            time_series = short["timeSeries"]

            # ---------------------------------
            # 今日・明日の予報
            # ---------------------------------

            weather_series = time_series[0]

            weather_area = find_area(
                weather_series["areas"],
                area_code,
            )

            if weather_area is None:
                raise ValueError("地域の天気データがありません")

            dates = weather_series["timeDefines"]

            weather_codes = weather_area.get(
                "weatherCodes", []
            )

            # ---------------------------------
            # 週間予報
            # ---------------------------------

            weekly_dates = []
            weekly_codes = []
            weekly_min = []
            weekly_max = []

            if len(data) > 1:

                weekly = data[1]

                weekly_series = weekly.get(
                    "timeSeries", []
                )

                # 週間天気
                if len(weekly_series) > 0:

                    weekly_weather = weekly_series[0]

                    weekly_area = find_area(
                        weekly_weather["areas"],
                        weather_area["area"]["code"],
                    )

                    if weekly_area:

                        weekly_dates = weekly_weather.get(
                            "timeDefines", []
                        )

                        weekly_codes = weekly_area.get(
                            "weatherCodes", []
                        )

                # 週間気温
                if len(weekly_series) > 1:

                    temp_series = weekly_series[1]

                    temp_area = find_area(
                        temp_series["areas"],
                        weather_area["area"]["code"],
                    )

                    if temp_area:

                        weekly_min = temp_area.get(
                            "tempsMin", []
                        )

                        weekly_max = temp_area.get(
                            "tempsMax", []
                        )

            # ---------------------------------
            # 週間データを優先
            # ---------------------------------

            if weekly_dates:

                dates = weekly_dates

                weather_codes = weekly_codes

                minimums = weekly_min

                maximums = weekly_max

            else:

                minimums = []

                maximums = []

            # ---------------------------------
            # カード表示
            # ---------------------------------

            for i, date in enumerate(dates[:7]):

                code_value = (
                    weather_codes[i]
                    if i < len(weather_codes)
                    else None
                )

                minimum = (
                    minimums[i]
                    if i < len(minimums)
                    else ""
                )

                maximum = (
                    maximums[i]
                    if i < len(maximums)
                    else ""
                )

                forecast_cards.controls.append(
                    create_card(
                        date[:10],
                        code_value,
                        minimum,
                        maximum,
                    )
                )

            # ---------------------------------
            # 発表日時
            # ---------------------------------

            report_time = short.get(
                "reportDatetime",
                "不明",
            )

            status_text.value = (
                f"発表日時：{report_time}"
            )

        except requests.RequestException as error:

            status_text.value = (
                f"通信エラー：{error}"
            )

        except (
            KeyError,
            IndexError,
            TypeError,
            ValueError,
        ) as error:

            status_text.value = (
                f"取得エラー：{error}"
            )

        except Exception as error:

            status_text.value = (
                f"予期しないエラー：{error}"
            )

        page.update()

    # =================================
    # 地域一覧の読み込み
    # =================================

    region_list = ft.ListView(
        expand=True,
        spacing=2,
    )

    try:

        area_data = get_json(AREA_URL)

        centers = area_data["centers"]

        offices = area_data["offices"]

        region_controls = []

        for center in centers.values():

            center_name = center["name"]

            # 地方名
            region_controls.append(
                ft.Container(
                    padding=10,

                    content=ft.Text(
                        center_name,
                        color=ft.Colors.WHITE,
                        weight=ft.FontWeight.BOLD,
                    ),
                )
            )

            # 地域ごとの一覧
            for office_code in center.get(
                "children", []
            ):

                office = offices.get(office_code)

                if office is None:
                    continue

                office_name = office["name"]

                region_controls.append(
                    ft.ListTile(

                        title=ft.Text(
                            office_name,
                            color=ft.Colors.WHITE,
                            size=14,
                        ),

                        subtitle=ft.Text(
                            office_code,
                            color="#E1E8EC",
                            size=11,
                        ),

                        on_click=(
                            lambda e,
                            c=office_code,
                            n=office_name:
                            load_forecast(c, n)
                        ),
                    )
                )

        region_list.controls = region_controls

    except Exception as error:

        region_list.controls = [
            ft.Text(
                f"地域一覧の取得に失敗しました：{error}",
                color=ft.Colors.WHITE,
            )
        ]

    # =================================
    # 左側：地域一覧
    # =================================

    left_panel = ft.Container(
        width=230,
        bgcolor=SIDEBAR,
        padding=10,
        content=region_list,
    )

    # =================================
    # 右側：天気予報
    # =================================

    right_panel = ft.Container(

        expand=True,

        padding=20,

        content=ft.Column(

            expand=True,

            scroll=ft.ScrollMode.AUTO,

            spacing=15,

            controls=[
                selected_label,
                status_text,
                forecast_cards,
            ],
        ),
    )

    # =================================
    # 画面全体
    # =================================

    page.add(

        ft.Row(

            expand=True,

            spacing=0,

            controls=[
                left_panel,
                right_panel,
            ],
        )
    )

    # =================================
    # 最初の地域を表示
    # =================================

    if offices:

        first_code = next(iter(offices))

        first_name = offices[first_code]["name"]

        load_forecast(
            first_code,
            first_name,
        )

    else:

        selected_label.value = "地域情報がありません"

        status_text.value = (
            "地域一覧を取得できませんでした"
        )

        page.update()


# =====================================
# アプリ起動
# =====================================

if __name__ == "__main__":
    ft.run(main)
